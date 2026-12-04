import csv
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from curl_cffi import requests as cf_requests
from markdownify import markdownify as md

API_BASE = "https://hackaday.io/v2"
API_KEY = os.environ["HACKADAY_API_KEY"]
USER_ID = os.environ["HACKADAY_USER_ID"]
REPO = os.environ["REPO"]

MAX_GIT_FILE_BYTES = 20 * 1024 * 1024  # файлы > 20 MB уходят в GitHub Releases

STATE_FILE = Path("state/manifest.json")
PROJECTS_DIR = Path("projects")

api_session = requests.Session()
api_session.headers.update({
    "X-API-Key": API_KEY,
    "Content-Type": "application/json",
})


def load_manifest() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"projects": {}}


def save_manifest(manifest: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def api_get(path: str, params: dict | None = None, allow_404: bool = False):
    url = f"{API_BASE}{path}"
    for attempt in range(5):
        resp = api_session.get(url, params=params, timeout=30)
        if allow_404 and resp.status_code == 404:
            return None
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        if not resp.ok:
            print(f"[ERROR] {resp.status_code} for {url}: {resp.text[:300]}")
        resp.raise_for_status()
        time.sleep(0.5)
        return resp.json()
    raise RuntimeError(f"Failed API request after retries: {url}")


def extract_list(data) -> list:
    if data is None:
        return []
    if isinstance(data, list):
        return data
    for key in ("data", "projects", "logs", "components", "tags", "items", "results"):
        if isinstance(data.get(key), list):
            return data[key]
    return []


def fetch_paginated(path: str, allow_404: bool = True) -> list:
    items = []
    page = 1
    while True:
        data = api_get(path, params={"page": page, "limit": 100}, allow_404=allow_404)
        batch = extract_list(data)
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return items


def fetch_html_fallback(url: str) -> str | None:
    try:
        r = cf_requests.get(url, impersonate="chrome", timeout=30)
        if r.status_code == 200 and "Just a moment..." not in r.text:
            time.sleep(1.0)
            return r.text
        print(f"[WARN] HTML blocked/status {r.status_code} for {url}")
    except Exception as exc:
        print(f"[WARN] HTML fetch failed for {url}: {exc}")
    return None


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", text or "").strip("-").lower()
    return s[:60] or "item"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def upload_to_release(tag: str, file_path: Path) -> str:
    check = subprocess.run(["gh", "release", "view", tag, "--repo", REPO], capture_output=True)
    if check.returncode != 0:
        subprocess.run(
            [
                "gh", "release", "create", tag,
                "--title", f"Assets for {tag}",
                "--notes", "Automated binary backup from Hackaday.io",
                "--repo", REPO,
            ],
            check=True,
        )
    subprocess.run(
        ["gh", "release", "upload", tag, str(file_path), "--clobber", "--repo", REPO],
        check=True,
    )
    return f"https://github.com/{REPO}/releases/download/{tag}/{file_path.name}"


def download_asset(url: str, target_dir: Path, project_id: int) -> dict | None:
    try:
        r = cf_requests.get(url, impersonate="chrome", timeout=60)
        if r.status_code != 200:
            print(f"[WARN] Asset HTTP {r.status_code}: {url}")
            return None

        content = r.content
        file_hash = sha256_bytes(content)
        url_hash = hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]

        raw_name = Path(urlparse(url).path).name or "file"
        safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", raw_name)

        # Если у имени нет расширения (на CDN так бывает), берём его из Content-Type
        if "." not in safe_name:
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip()
            ext = mimetypes.guess_extension(ctype) or ".bin"
            safe_name = f"{safe_name}{ext}"

        # Префикс из хэша URL защищает от перезаписи файлов с одинаковым именем (напр. image.png)
        filename = f"{url_hash}_{safe_name}"

        if len(content) <= MAX_GIT_FILE_BYTES:
            target_dir.mkdir(parents=True, exist_ok=True)
            out = target_dir / filename
            if not out.exists() or sha256_bytes(out.read_bytes()) != file_hash:
                out.write_bytes(content)
            return {
                "url": url,
                "storage": "git",
                "path": f"assets/{filename}",
                "sha256": file_hash,
                "size": len(content),
            }
        else:
            tmp = Path("/tmp") / filename
            tmp.write_bytes(content)
            release_url = upload_to_release(f"assets-project-{project_id}", tmp)
            tmp.unlink(missing_ok=True)
            return {
                "url": url,
                "storage": "github_release",
                "release_url": release_url,
                "sha256": file_hash,
                "size": len(content),
            }
    except Exception as exc:
        print(f"[WARN] Asset download failed {url}: {exc}")
        return None


def main() -> None:
    manifest = load_manifest()
    projects = fetch_paginated(f"/users/{USER_ID}/projects", allow_404=False)
    print(f"[INFO] Found {len(projects)} projects for user {USER_ID}")

    if projects:
        print(f"[DEBUG] Summary keys: {list(projects[0].keys())}")

    for p_summary in projects:
        pid = p_summary.get("id") or p_summary.get("project_id")
        if not pid:
            print(f"[WARN] Project without id skipped: {p_summary}")
            continue

        # Пропускаем приватные проекты, если API их вернул
        if p_summary.get("is_private") is True or p_summary.get("private") is True:
            print(f"[SKIP] Private project {pid}")
            continue

        project = api_get(f"/projects/{pid}")
        if isinstance(project, dict) and "data" in project and isinstance(project["data"], dict):
            project = project["data"]

        print(f"[DEBUG] Project {pid} keys: {list(project.keys())}")

        updated_marker = str(project.get("updated") or project.get("updated_at") or "")
        proj_name = project.get("name") or project.get("title") or f"project-{pid}"
        proj_slug = f"{pid}-{slugify(proj_name)}"
        proj_dir = PROJECTS_DIR / proj_slug

        if (
            updated_marker
            and manifest["projects"].get(str(pid), {}).get("updated") == updated_marker
            and proj_dir.exists()
        ):
            print(f"[SKIP] Project {pid} unchanged.")
            continue

        print(f"[SYNC] Backing up project {pid}: {proj_name}")
        raw_dir = proj_dir / "raw"
        raw_pages_dir = raw_dir / "pages"
        assets_dir = proj_dir / "assets"
        logs_dir = proj_dir / "logs"
        for d in (raw_dir, raw_pages_dir, assets_dir, logs_dir):
            d.mkdir(parents=True, exist_ok=True)

        # 1. Bronze layer: сырые данные из API
        logs = fetch_paginated(f"/projects/{pid}/logs")
        components = fetch_paginated(f"/projects/{pid}/components")
        tags = api_get(f"/projects/{pid}/tags", allow_404=True)

        (raw_dir / "project.json").write_text(json.dumps(project, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "components.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "tags.json").write_text(json.dumps(tags, indent=2, ensure_ascii=False), encoding="utf-8")

        # 2. Докачка HTML страниц и сбор ссылок на cdn.hackaday.io
        cdn_urls: set[str] = set()
        project_web_url = (project.get("url") or f"https://hackaday.io/project/{pid}").rstrip("/")

        for subpage in ("", "/details", "/files", "/instructions"):
            html = fetch_html_fallback(f"{project_web_url}{subpage}")
            if html:
                name = subpage.strip("/") or "overview"
                (raw_pages_dir / f"{name}.html").write_text(html, encoding="utf-8")
                soup = BeautifulSoup(html, "html.parser")
                for tag_name, attr in (("img", "src"), ("a", "href"), ("source", "src")):
                    for el in soup.find_all(tag_name):
                        link = el.get(attr, "")
                        if "cdn.hackaday.io/" in link:
                            cdn_urls.add(link.split("?")[0])

        # Собираем CDN-ссылки и из полей самого JSON (описание + логи)
        blobs = [project.get("description", ""), project.get("details", ""), project.get("image_url", "")]
        blobs.extend((l.get("body") or l.get("content") or "") for l in logs)
        for blob in blobs:
            if not isinstance(blob, str):
                continue
            for match in re.findall(r"https?://cdn\.hackaday\.io/[^\s\"'<>)]+", blob):
                cdn_urls.add(match.split("?")[0])

        # 3. Скачивание бинарных ассетов
        url_map: dict[str, str] = {}
        large_files: list[dict] = []
        for url in sorted(cdn_urls):
            meta = download_asset(url, assets_dir, int(pid))
            if meta:
                if meta["storage"] == "git":
                    url_map[url] = f"./{meta['path']}"
                else:
                    url_map[url] = meta["release_url"]
                    large_files.append(meta)

        if large_files:
            (proj_dir / "large_files.json").write_text(json.dumps(large_files, indent=2, ensure_ascii=False), encoding="utf-8")

        # 4. Gold layer: читаемый Markdown + CSV
        def localize_and_md(html_text: str, prefix: str = "") -> str:
            text = html_text or ""
            for remote, local in sorted(url_map.items(), key=lambda x: -len(x[0])):
                # Для логов в папке logs/ путь на уровень выше (../assets/...)
                target = local.replace("./assets/", f"{prefix}assets/") if local.startswith("./assets/") else local
                text = re.sub(re.escape(remote) + r"(\?[^\s\"'<>)]*)?", target, text)
            return md(text, heading_style="ATX")

        desc_html = project.get("description") or project.get("details") or ""
        readme = f"# {proj_name}\n\n"
        readme += f"- **Original URL**: {project_web_url}\n"
        readme += f"- **Summary**: {project.get('summary', '')}\n\n"
        readme += "## Details\n\n" + localize_and_md(desc_html, prefix="./")
        (proj_dir / "README.md").write_text(readme, encoding="utf-8")

        for idx, log in enumerate(logs, start=1):
            l_title = log.get("title") or f"log-{idx}"
            fname = f"{idx:03d}-{slugify(l_title)}.md"
            l_body = log.get("body") or log.get("content") or ""
            body_md = f"# {l_title}\n\n" + localize_and_md(l_body, prefix="../")
            (logs_dir / fname).write_text(body_md, encoding="utf-8")

        if components:
            with (proj_dir / "bom.csv").open("w", newline="", encoding="utf-8") as f:
                keys = sorted({k for c in components if isinstance(c, dict) for k in c.keys()})
                if keys:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(c for c in components if isinstance(c, dict))

        manifest["projects"][str(pid)] = {
            "updated": updated_marker,
            "slug": proj_slug,
            "assets_count": len(url_map),
        }
        save_manifest(manifest)

    save_manifest(manifest)
    print("[DONE] Backup finished successfully.")


if __name__ == "__main__":
    main()
