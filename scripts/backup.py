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

API_V1_BASE = "https://api.hackaday.io/v1"
API_KEY = os.environ["HACKADAY_API_KEY"].strip()
USER_ID = str(os.environ["HACKADAY_USER_ID"]).strip()
MANUAL_PROJECT_IDS = os.environ.get("HACKADAY_PROJECT_IDS", "").strip()
REPO = os.environ["REPO"]

MAX_GIT_FILE_BYTES = 20 * 1024 * 1024  # файлы > 20 MB уходят в GitHub Releases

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


def v1_get(path: str, params: dict | None = None, allow_fail: bool = True):
    """Запрос к api.hackaday.io/v1 с передачей api_key в query-параметрах."""
    url = f"{API_V1_BASE}{path}"
    req_params = dict(params or {})
    req_params["api_key"] = API_KEY

    for attempt in range(4):
        resp = api_session.get(url, params=req_params, timeout=30)
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        if resp.status_code == 200:
            time.sleep(0.4)
            return resp.json()
        if allow_fail:
            print(f"[INFO] v1 {path} -> HTTP {resp.status_code}")
            return None
        resp.raise_for_status()
    return None


def v1_paginated(path: str, list_key: str) -> list:
    items = []
    page = 1
    while True:
        data = v1_get(path, params={"page": page, "per_page": 50}, allow_fail=True)
        if not data:
            break
        batch = data if isinstance(data, list) else data.get(list_key) or data.get("data") or []
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 50:
            break
        page += 1
    return items


def fetch_html(url: str) -> str | None:
    try:
        r = cf_requests.get(url, impersonate="chrome", timeout=30)
        title = ""
        if "<title>" in r.text:
            title = r.text.split("<title>")[1].split("</title>")[0].strip()
        if r.status_code == 200 and "Just a moment..." not in r.text and "Log In | Hackaday.io" not in title:
            time.sleep(0.8)
            return r.text
        print(f"[WARN] HTML {url} -> HTTP {r.status_code}, title={title!r}")
    except Exception as exc:
        print(f"[WARN] HTML failed {url}: {exc}")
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


def discover_project_urls(user_info: dict) -> tuple[dict[int, str], set[int]]:
    """Находит словарь {project_id: project_url} на публичной странице пользователя."""
    discovered: dict[int, str] = {}
    manual_set: set[int] = set()

    if MANUAL_PROJECT_IDS:
        for part in re.split(r"[,\s]+", MANUAL_PROJECT_IDS):
            if part.isdigit():
                pid = int(part)
                discovered[pid] = f"https://hackaday.io/project/{pid}"
                manual_set.add(pid)

    profile_url = (user_info.get("url") or "").rstrip("/")
    username = user_info.get("username") or ""
    candidate_pages = []
    if profile_url:
        candidate_pages.extend([f"{profile_url}/projects", profile_url])
    if username and f"https://hackaday.io/{username}" != profile_url:
        candidate_pages.extend([f"https://hackaday.io/{username}/projects", f"https://hackaday.io/{username}"])

    for page_url in candidate_pages:
        html = fetch_html(page_url)
        if not html:
            continue
        soup = BeautifulSoup(html, "html.parser")
        found_on_page = 0
        for a in soup.find_all("a", href=True):
            href = a["href"].split("?")[0].split("#")[0]
            m = re.match(r"^(?:https?://hackaday\.io)?(/project/(\d+)(?:-[^/]+)?)/?$", href)
            if m:
                pid = int(m.group(2))
                full_url = f"https://hackaday.io{m.group(1)}"
                if pid not in discovered or len(full_url) > len(discovered[pid]):
                    discovered[pid] = full_url
                    found_on_page += 1
        print(f"[INFO] Scanned {page_url} -> found {found_on_page} project link(s)")
        # Если на /<username>/projects уже нашли проекты, достаточно (на основном профиле могут быть и "Followed")
        if page_url.endswith("/projects") and found_on_page > 0:
            break

    return discovered, manual_set


def is_owned_by_user(pid: int, project_json: dict | None, overview_html: str | None, username: str, manual_set: set[int]) -> bool:
    if pid in manual_set:
        return True
    if isinstance(project_json, dict) and project_json.get("owner_id") is not None:
        return str(project_json["owner_id"]) == USER_ID
    if overview_html:
        soup = BeautifulSoup(overview_html, "html.parser")
        # Проверяем, указан ли пользователь как автор/участник проекта в шапке
        owner_block = soup.select_one(".project-owner, .author, .team-members, .user-badge")
        text_scope = str(owner_block) if owner_block else overview_html[:15000]
        if username and f'/{username}"' in text_scope or f"/{username}'" in text_scope:
            return True
        if f"/hacker/{USER_ID}" in text_scope:
            return True
    return True  # если ни одно правило не противоречит (напр., список уже взят со вкладки /projects)


def parse_html_project(pid: int, pages: dict[str, str], base_url: str) -> dict:
    """Извлекает структуру проекта из HTML, если v1 JSON API для /projects/:id недоступен."""
    overview = pages.get("overview", "")
    soup = BeautifulSoup(overview, "html.parser")

    title_el = soup.select_one("h1") or soup.select_one("meta[property='og:title']")
    title = (
        title_el.get("content") if title_el and title_el.name == "meta"
        else (title_el.get_text(strip=True) if title_el else f"project-{pid}")
    )
    summary_el = soup.select_one("meta[property='og:description']") or soup.select_one(".project-summary, .description")
    summary = (
        summary_el.get("content") if summary_el and summary_el.name == "meta"
        else (summary_el.get_text(strip=True) if summary_el else "")
    )

    details_html = ""
    if "details" in pages:
        dsoup = BeautifulSoup(pages["details"], "html.parser")
        dnode = dsoup.select_one(".section-details, .project-details, #details, article, main")
        details_html = str(dnode) if dnode else ""
    if not details_html and overview:
        dnode = soup.select_one(".section-details, .project-details, #details")
        details_html = str(dnode) if dnode else ""

    instructions_html = ""
    if "instructions" in pages:
        isoup = BeautifulSoup(pages["instructions"], "html.parser")
        inode = isoup.select_one(".section-instructions, .instructions-list, #instructions, article, main")
        instructions_html = str(inode) if inode else ""

    # Логи из страницы /logs
    parsed_logs = []
    if "logs" in pages:
        lsoup = BeautifulSoup(pages["logs"], "html.parser")
        entries = lsoup.select(".log-entry, .project-log, article.post, li.log-item")
        for idx, entry in enumerate(entries, start=1):
            h = entry.select_one("h2, h3, .log-title")
            t = h.get_text(strip=True) if h else f"log-{idx}"
            body_el = entry.select_one(".log-body, .post-content, .content") or entry
            parsed_logs.append({"title": t, "body": str(body_el)})

    # Компоненты из страницы /components
    parsed_components = []
    if "components" in pages:
        csoup = BeautifulSoup(pages["components"], "html.parser")
        for row in csoup.select(".component-item, table tr"):
            cols = [c.get_text(" ", strip=True) for c in row.select("td, .component-name, .component-qty, .component-desc")]
            if cols:
                parsed_components.append({"raw": " | ".join(cols)})

    return {
        "id": pid,
        "name": title,
        "summary": summary,
        "description": details_html,
        "instructions_html": instructions_html,
        "url": base_url,
        "logs_from_html": parsed_logs,
        "components_from_html": parsed_components,
    }


def main() -> None:
    manifest = load_manifest()

    # 1. Получаем профиль через рабочий v1/users/:id
    user_info = v1_get(f"/users/{USER_ID}", allow_fail=False)
    USER_FILE.parent.mkdir(parents=True, exist_ok=True)
    USER_FILE.write_text(json.dumps(user_info, indent=2, ensure_ascii=False), encoding="utf-8")

    username = user_info.get("username", "")
    expected_count = user_info.get("projects")
    print(f"[INFO] User: {username} (id={USER_ID}), profile_url={user_info.get('url')}, expected_projects={expected_count}")

    discovered, manual_set = discover_project_urls(user_info)
    print(f"[INFO] Candidate project IDs ({len(discovered)}): {list(discovered.keys())}")

    if not discovered:
        raise RuntimeError(
            "Не найдено ни одного проекта на странице профиля. Проверьте логи [WARN] "
            "или задайте переменную HACKADAY_PROJECT_IDS в GitHub Variables."
        )

    for pid, proj_web_url in discovered.items():
        # Пробуем забрать JSON проекта через v1 API (если v1 допускает /projects/:id)
        project_json = v1_get(f"/projects/{pid}", allow_fail=True)

        # Всегда забираем HTML-вкладки (для files, instructions, деталей и как страховка для API)
        pages: dict[str, str] = {}
        for subpage in ("", "/details", "/logs", "/components", "/instructions", "/files"):
            html = fetch_html(f"{proj_web_url}{subpage}")
            if html:
                key = subpage.strip("/") or "overview"
                pages[key] = html

        if not project_json and not pages:
            print(f"[WARN] Could not fetch either API JSON or HTML for project {pid}, skipping.")
            continue

        if not is_owned_by_user(pid, project_json, pages.get("overview"), username, manual_set):
            print(f"[SKIP] Project {pid} does not belong to {username} ({USER_ID}).")
            continue

        html_parsed = parse_html_project(pid, pages, proj_web_url)
        proj_data = project_json if isinstance(project_json, dict) else html_parsed

        if proj_data.get("is_private") is True or proj_data.get("private") is True:
            print(f"[SKIP] Private project {pid}")
            continue

        proj_name = proj_data.get("name") or html_parsed["name"] or f"project-{pid}"
        updated_marker = str(proj_data.get("updated") or "")
        proj_slug = f"{pid}-{slugify(proj_name)}"
        proj_dir = PROJECTS_DIR / proj_slug

        # Инкрементальность (если есть updated_marker из API и проект уже выкачан)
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

        # Сохраняем сырые HTML-страницы (Bronze)
        for name, html in pages.items():
            (raw_pages_dir / f"{name}.html").write_text(html, encoding="utf-8")

        # Получаем логи, компоненты, теги через v1 (если доступно), иначе из HTML
        logs = v1_paginated(f"/projects/{pid}/logs", "logs") if project_json else []
        if not logs:
            logs = html_parsed["logs_from_html"]

        components = v1_paginated(f"/projects/{pid}/components", "components") if project_json else []
        if not components:
            components = html_parsed["components_from_html"]

        tags = v1_get(f"/projects/{pid}/tags", allow_fail=True) if project_json else None

        if project_json:
            (raw_dir / "project.json").write_text(json.dumps(project_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "components.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
        if tags is not None:
            (raw_dir / "tags.json").write_text(json.dumps(tags, indent=2, ensure_ascii=False), encoding="utf-8")

        # Собираем все ссылки на cdn.hackaday.io (картинки + файлы)
        cdn_urls: set[str] = set()
        for html in pages.values():
            soup = BeautifulSoup(html, "html.parser")
            for tag_name, attr in (("img", "src"), ("a", "href"), ("source", "src")):
                for el in soup.find_all(tag_name):
                    link = el.get(attr, "")
                    if "cdn.hackaday.io/" in link:
                        cdn_urls.add(link.split("?")[0])

        blobs = [proj_data.get("description", ""), html_parsed["description"], html_parsed["instructions_html"]]
        blobs.extend((l.get("body") or "") for l in logs if isinstance(l, dict))
        for blob in blobs:
            if isinstance(blob, str):
                for match in re.findall(r"https?://cdn\.hackaday\.io/[^\s\"'<>)]+", blob):
                    cdn_urls.add(match.split("?")[0])

        # Скачиваем все медиа и файлы
        url_map: dict[str, str] = {}
        large_files: list[dict] = []
        for url in sorted(cdn_urls):
            meta = download_asset(url, assets_dir, pid)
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

        desc_html = proj_data.get("description") or html_parsed["description"] or ""
        summary_text = proj_data.get("summary") or html_parsed["summary"] or ""

        readme = f"# {proj_name}\n\n"
        readme += f"- **Original URL**: {proj_web_url}\n"
        readme += f"- **Summary**: {summary_text}\n\n"
        readme += "## Details\n\n" + localize_and_md(desc_html, prefix="./")
        (proj_dir / "README.md").write_text(readme, encoding="utf-8")

        if html_parsed["instructions_html"]:
            instr_md = f"# {proj_name} — Build Instructions\n\n" + localize_and_md(html_parsed["instructions_html"], prefix="./")
            (proj_dir / "instructions.md").write_text(instr_md, encoding="utf-8")

        for idx, log in enumerate(logs, start=1):
            if not isinstance(log, dict):
                continue
            l_title = log.get("title") or f"log-{idx}"
            fname = f"{idx:03d}-{slugify(l_title)}.md"
            body_md = f"# {l_title}\n\n" + localize_and_md(log.get("body") or "", prefix="../")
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
    print(f"[DONE] Backup finished. Synced projects in manifest: {len(manifest['projects'])} (expected: {expected_count})")


if __name__ == "__main__":
    main()
