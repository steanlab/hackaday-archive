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

API_KEY = os.environ["HACKADAY_API_KEY"]
USER_ID = str(os.environ["HACKADAY_USER_ID"]).strip()
MANUAL_PROJECT_IDS = os.environ.get("HACKADAY_PROJECT_IDS", "").strip()
REPO = os.environ["REPO"]

MAX_GIT_FILE_BYTES = 20 * 1024 * 1024

STATE_FILE = Path("state/manifest.json")
USER_FILE = Path("state/user.json")
PROJECTS_DIR = Path("projects")

api_session = requests.Session()


def load_manifest() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"projects": {}}


def save_manifest(manifest: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def probe_endpoint(name: str, url: str, headers: dict | None = None, params: dict | None = None) -> tuple[int, bool, object]:
    """Безопасно проверяет эндпоинт, не засвечивая ключи в логах."""
    try:
        r = api_session.get(url, headers=headers, params=params, timeout=20)
        ctype = r.headers.get("Content-Type", "")
        is_json = "application/json" in ctype or r.text.lstrip().startswith(("{", "["))
        payload = r.json() if is_json and r.text.strip() else r.text[:120].replace("\n", " ")
        keys_info = list(payload.keys()) if isinstance(payload, dict) else (f"list[{len(payload)}]" if isinstance(payload, list) else str(payload)[:80])
        print(f"[PROBE] {name}: HTTP {r.status_code} | json={is_json} | {keys_info}")
        return r.status_code, is_json, payload
    except Exception as exc:
        print(f"[PROBE] {name}: ERROR {exc}")
        return 0, False, None


def detect_working_api() -> dict:
    """Определяет, какой базовый URL и версия API реально работают."""
    v2_headers = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

    candidates = [
        ("v2_main_projects", "https://hackaday.io/v2/projects", v2_headers, {"limit": 1}),
        ("v2_main_user", f"https://hackaday.io/v2/users/{USER_ID}", v2_headers, None),
        ("v2_api_projects", "https://api.hackaday.io/v2/projects", v2_headers, {"limit": 1}),
        ("v2_api_user", f"https://api.hackaday.io/v2/users/{USER_ID}", v2_headers, None),
        ("v1_api_user", f"https://api.hackaday.io/v1/users/{USER_ID}", None, {"api_key": API_KEY}),
        ("v1_api_user_projects", f"https://api.hackaday.io/v1/users/{USER_ID}/projects", None, {"api_key": API_KEY}),
    ]

    results = {}
    for name, url, hdrs, prms in candidates:
        status, is_json, payload = probe_endpoint(name, url, hdrs, prms)
        results[name] = (status, is_json, payload)
        time.sleep(0.3)

    # Выбираем рабочий базовый API для проектов
    if results["v2_main_projects"][0] == 200 and results["v2_main_projects"][1]:
        proj_base, proj_mode = "https://hackaday.io/v2", "v2"
    elif results["v2_api_projects"][0] == 200 and results["v2_api_projects"][1]:
        proj_base, proj_mode = "https://api.hackaday.io/v2", "v2"
    elif results["v1_api_user_projects"][0] == 200 and results["v1_api_user_projects"][1]:
        proj_base, proj_mode = "https://api.hackaday.io/v1", "v1"
    else:
        proj_base, proj_mode = None, None

    return {"proj_base": proj_base, "proj_mode": proj_mode, "probes": results}


def api_get(base_url: str, mode: str, path: str, params: dict | None = None, allow_404: bool = False):
    url = f"{base_url}{path}"
    req_params = dict(params or {})
    headers = {"Content-Type": "application/json"}
    if mode == "v2":
        headers["X-API-Key"] = API_KEY
    else:
        req_params["api_key"] = API_KEY

    for attempt in range(5):
        resp = api_session.get(url, headers=headers, params=req_params, timeout=30)
        if allow_404 and resp.status_code == 404:
            return None
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        if not resp.ok:
            print(f"[ERROR] {resp.status_code} for {url}: {resp.text[:200]}")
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


def fetch_paginated(base_url: str, mode: str, path: str, allow_404: bool = True) -> list:
    items = []
    page = 1
    limit = 50 if mode == "v1" else 100
    while True:
        params = {"page": page, "per_page": limit} if mode == "v1" else {"page": page, "limit": limit}
        data = api_get(base_url, mode, path, params=params, allow_404=allow_404)
        batch = extract_list(data)
        if not batch:
            break
        items.extend(batch)
        if len(batch) < limit:
            break
        page += 1
    return items


def fetch_html_fallback(url: str) -> str | None:
    try:
        r = cf_requests.get(url, impersonate="chrome", timeout=30)
        if r.status_code == 200 and "Just a moment..." not in r.text and "Log In | Hackaday.io" not in r.text[:2000]:
            time.sleep(1.0)
            return r.text
        print(f"[WARN] HTML status {r.status_code} (or login/challenge wall) for {url}")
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

        if "." not in safe_name:
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip()
            ext = mimetypes.guess_extension(ctype) or ".bin"
            safe_name = f"{safe_name}{ext}"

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


def extract_owner_id(project: dict) -> str | None:
    for key in ("owner_id", "user_id", "author_id", "creator_id"):
        if project.get(key) is not None:
            return str(project[key])
    for nested_key in ("owner", "user", "author"):
        nested = project.get(nested_key)
        if isinstance(nested, dict) and nested.get("id") is not None:
            return str(nested["id"])
    return None


def main() -> None:
    manifest = load_manifest()
    diag = detect_working_api()
    proj_base = diag["proj_base"]
    proj_mode = diag["proj_mode"]
    probes = diag["probes"]

    print(f"[INFO] Selected API: base={proj_base}, mode={proj_mode}")
    if not proj_base:
        raise RuntimeError("Ни один из эндпоинтов Hackaday API не ответил 200 JSON. Смотрите строки [PROBE] выше.")

    # Собираем информацию о пользователе из того probe, который сработал
    user_info = {}
    for key in ("v2_main_user", "v2_api_user", "v1_api_user"):
        st, is_j, payload = probes[key]
        if st == 200 and is_j and isinstance(payload, dict):
            user_info = payload.get("data") if isinstance(payload.get("data"), dict) else payload
            break

    if user_info:
        USER_FILE.parent.mkdir(parents=True, exist_ok=True)
        USER_FILE.write_text(json.dumps(user_info, indent=2, ensure_ascii=False), encoding="utf-8")

    # Собираем ID проектов из всех доступных источников
    project_ids: list[int] = []
    seen: set[int] = set()
    manual_set: set[int] = set()

    def add_pid(val) -> None:
        try:
            pid = int(val)
            if pid > 0 and pid not in seen:
                seen.add(pid)
                project_ids.append(pid)
        except (TypeError, ValueError):
            pass

    if MANUAL_PROJECT_IDS:
        for part in re.split(r"[,\s]+", MANUAL_PROJECT_IDS):
            if part.isdigit():
                add_pid(part)
                manual_set.add(int(part))

    # Если сработал v1 /users/:id/projects — забираем все страницы оттуда
    if probes["v1_api_user_projects"][0] == 200 and probes["v1_api_user_projects"][1]:
        v1_projects = fetch_paginated("https://api.hackaday.io/v1", "v1", f"/users/{USER_ID}/projects", allow_404=False)
        for p in v1_projects:
            if isinstance(p, dict):
                add_pid(p.get("id"))

    # Если сработал HTML профиля
    if not project_ids:
        profile_urls = []
        if user_info.get("url"):
            u = str(user_info["url"]).rstrip("/")
            profile_urls.extend([f"{u}/projects", u])
        if user_info.get("username"):
            profile_urls.append(f"https://hackaday.io/{user_info['username']}/projects")
        profile_urls.extend([
            f"https://hackaday.io/hacker/{USER_ID}/projects",
            f"https://hackaday.io/hacker/{USER_ID}",
        ])
        for p_url in dict.fromkeys(profile_urls):
            html = fetch_html_fallback(p_url)
            if not html:
                continue
            matches = re.findall(r"/project/(\d+)(?:-[a-zA-Z0-9_-]+)?", html)
            if matches:
                print(f"[INFO] Discovered {len(set(matches))} project link(s) on {p_url}")
                for m in matches:
                    add_pid(m)
                if p_url.endswith("/projects"):
                    break

    print(f"[INFO] Project IDs to process ({len(project_ids)}): {project_ids}")
    if not project_ids:
        raise RuntimeError(
            "API работает, но список ID проектов пуст. Проверьте логи [PROBE]/[WARN] или добавьте "
            "переменную HACKADAY_PROJECT_IDS в Settings -> Variables -> Actions (ID проектов через запятую)."
        )

    for pid in project_ids:
        project_raw = api_get(proj_base, proj_mode, f"/projects/{pid}", allow_404=True)
        if not project_raw:
            print(f"[WARN] Project {pid} returned 404, skipping.")
            continue

        project = project_raw.get("data") if isinstance(project_raw, dict) and isinstance(project_raw.get("data"), dict) else project_raw
        owner_id = extract_owner_id(project)
        if owner_id is not None and owner_id != USER_ID and pid not in manual_set:
            print(f"[SKIP] Project {pid} belongs to another user ({owner_id} != {USER_ID}).")
            continue

        if project.get("is_private") is True or project.get("private") is True:
            print(f"[SKIP] Private project {pid}")
            continue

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

        logs = fetch_paginated(proj_base, proj_mode, f"/projects/{pid}/logs")
        components = fetch_paginated(proj_base, proj_mode, f"/projects/{pid}/components")
        tags = api_get(proj_base, proj_mode, f"/projects/{pid}/tags", allow_404=True)

        (raw_dir / "project.json").write_text(json.dumps(project, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "components.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "tags.json").write_text(json.dumps(tags, indent=2, ensure_ascii=False), encoding="utf-8")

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

        blobs = [project.get("description", ""), project.get("details", ""), project.get("image_url", "")]
        blobs.extend((l.get("body") or l.get("content") or "") for l in logs if isinstance(l, dict))
        for blob in blobs:
            if not isinstance(blob, str):
                continue
            for match in re.findall(r"https?://cdn\.hackaday\.io/[^\s\"'<>)]+", blob):
                cdn_urls.add(match.split("?")[0])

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

        def localize_and_md(html_text: str, prefix: str = "") -> str:
            text = html_text or ""
            for remote, local in sorted(url_map.items(), key=lambda x: -len(x[0])):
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
            if not isinstance(log, dict):
                continue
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
