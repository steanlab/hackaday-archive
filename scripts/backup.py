import csv
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from curl_cffi import requests as cf_requests
from markdownify import markdownify as md

API_V1_BASE = "https://api.hackaday.io/v1"
API_KEY = os.environ["HACKADAY_API_KEY"].strip()
USER_ID = str(os.environ["HACKADAY_USER_ID"]).strip()
ENV_USERNAME = os.environ.get("HACKADAY_USERNAME", "").strip()
MANUAL_PROJECT_IDS = os.environ.get("HACKADAY_PROJECT_IDS", "").strip()
FORCE_RESYNC = os.environ.get("FORCE_RESYNC", "false").lower() == "true"
REPO = os.environ["REPO"]

SCHEMA_VERSION = 2
MAX_GIT_FILE_BYTES = 20 * 1024 * 1024

STATE_FILE = Path("state/manifest.json")
USER_FILE = Path("state/user.json")
PROJECTS_DIR = Path("projects")
ARCHIVE_RAW_DIR = Path("archive_raw")

NOISE_SELECTORS = (
    "header", "footer", "nav", ".sidebar", "#sidebar",
    ".similar-projects", ".related-projects", ".followers", ".skulls",
    ".user-avatar", ".avatar", ".comment", ".comments", "#comments",
    ".project-owner", ".team-members", ".contributors", ".user-badge",
    ".likes-list", ".modal", ".popup", ".recommend", ".recommendations",
)

api_session = requests.Session()


def load_manifest() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"projects": {}}


def save_manifest(manifest: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def v1_get(path: str, params: dict | None = None):
    url = f"{API_V1_BASE}{path}"
    req_params = dict(params or {})
    req_params["api_key"] = API_KEY

    for attempt in range(3):
        try:
            resp = api_session.get(url, params=req_params, timeout=25)
            if resp.status_code == 429 or resp.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            if resp.status_code == 200:
                time.sleep(0.4)
                return resp.json()
            print(f"[INFO] v1 {path} -> HTTP {resp.status_code}")
            return None
        except Exception as exc:
            print(f"[WARN] v1 {path} exception: {exc}")
            time.sleep(1)
    return None


def v1_paginated(path: str, list_key: str) -> list:
    items = []
    page = 1
    while True:
        data = v1_get(path, params={"page": page, "per_page": 50})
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


def is_small_avatar_url(url: str) -> bool:
    if "avatar" in url.lower():
        return True
    m = re.search(r"/images/resize/(\d+)x(\d+)/", url)
    if m and max(int(m.group(1)), int(m.group(2))) <= 150:
        return True
    return False


def download_asset(url: str, target_dir: Path, project_id: int) -> dict | None:
    try:
        # Если URL указывает на сжатую версию /images/resize/WxH/file, пробуем сначала скачать оригинал
        candidate_urls = [url]
        orig_url = re.sub(r"/images/resize/\d+x\d+/", "/images/", url)
        if orig_url != url:
            candidate_urls.insert(0, orig_url)

        r = None
        used_url = url
        for cand in candidate_urls:
            resp = cf_requests.get(cand, impersonate="chrome", timeout=60)
            if resp.status_code == 200 and len(resp.content) > 0:
                r = resp
                used_url = cand
                break

        if r is None:
            print(f"[WARN] Asset HTTP failed: {url}")
            return None

        content = r.content
        file_hash = sha256_bytes(content)
        url_hash = hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]

        raw_name = Path(urlparse(used_url).path).name or "file"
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
                "downloaded_from": used_url,
                "storage": "git",
                "path": f"assets/{filename}",
                "name": safe_name,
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
                "downloaded_from": used_url,
                "storage": "github_release",
                "release_url": release_url,
                "name": safe_name,
                "sha256": file_hash,
                "size": len(content),
            }
    except Exception as exc:
        print(f"[WARN] Asset download failed {url}: {exc}")
        return None


def discover_project_urls(username: str, profile_url: str) -> tuple[dict[int, str], set[int], bool]:
    discovered: dict[int, str] = {}
    manual_set: set[int] = set()
    from_projects_tab = False

    if MANUAL_PROJECT_IDS:
        for part in re.split(r"[,\s]+", MANUAL_PROJECT_IDS):
            if part.isdigit():
                pid = int(part)
                discovered[pid] = f"https://hackaday.io/project/{pid}"
                manual_set.add(pid)

    candidate_pages = []
    if profile_url:
        base = profile_url.rstrip("/")
        candidate_pages.extend([f"{base}/projects", base])
    if username:
        base_u = f"https://hackaday.io/{username}"
        if base_u not in candidate_pages:
            candidate_pages.extend([f"{base_u}/projects", base_u])

    for page_url in dict.fromkeys(candidate_pages):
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
        if page_url.endswith("/projects") and found_on_page > 0:
            from_projects_tab = True
            break

    return discovered, manual_set, from_projects_tab


def is_owned_by_user(
    pid: int,
    project_json: dict | None,
    overview_html: str | None,
    username: str,
    manual_set: set[int],
    from_projects_tab: bool,
) -> bool:
    if pid in manual_set:
        return True
    if isinstance(project_json, dict) and project_json.get("owner_id") is not None:
        return str(project_json["owner_id"]) == USER_ID
    if overview_html:
        soup = BeautifulSoup(overview_html, "html.parser")
        owner_nodes = soup.select(".project-owner, .author, .team-members, .user-badge, .project-header, .sidebar")
        scope = " ".join(str(n) for n in owner_nodes) if owner_nodes else overview_html[:20000]
        if username and (f'/{username}"' in scope or f"/{username}'" in scope):
            return True
        if f"/hacker/{USER_ID}" in scope:
            return True
        if not from_projects_tab:
            return False
    return from_projects_tab


def clean_soup(html: str) -> BeautifulSoup:
    soup = BeautifulSoup(html, "html.parser")
    for sel in NOISE_SELECTORS:
        for el in soup.select(sel):
            el.decompose()
    return soup


def extract_cdn_from_fragment(html_fragment: str, allow_images: bool = True) -> set[str]:
    urls: set[str] = set()
    if not html_fragment:
        return urls
    soup = clean_soup(html_fragment)
    if allow_images:
        for img in soup.find_all("img"):
            cls = " ".join(img.get("class") or []).lower()
            if "avatar" in cls:
                continue
            src = (img.get("data-src") or img.get("src") or "").split("?")[0]
            if "cdn.hackaday.io/" in src and not is_small_avatar_url(src):
                urls.add(src)
    for a in soup.find_all("a", href=True):
        href = a["href"].split("?")[0]
        if "cdn.hackaday.io/files/" in href or (allow_images and "cdn.hackaday.io/images/" in href and not is_small_avatar_url(href)):
            urls.add(href)
    for src_el in soup.find_all("source", src=True):
        s = src_el["src"].split("?")[0]
        if "cdn.hackaday.io/" in s:
            urls.add(s)
    return urls


def parse_html_project(pid: int, pages: dict[str, str], base_url: str) -> dict:
    overview = pages.get("overview", "")
    raw_soup = BeautifulSoup(overview, "html.parser")

    title_el = raw_soup.select_one("h1") or raw_soup.select_one("meta[property='og:title']")
    title = (
        title_el.get("content") if title_el and title_el.name == "meta"
        else (title_el.get_text(strip=True) if title_el else f"project-{pid}")
    )
    summary_el = raw_soup.select_one("meta[property='og:description']") or raw_soup.select_one(".project-summary, .description")
    summary = (
        summary_el.get("content") if summary_el and summary_el.name == "meta"
        else (summary_el.get_text(strip=True) if summary_el else "")
    )
    og_img_el = raw_soup.select_one("meta[property='og:image']")
    cover_url = og_img_el.get("content", "").split("?")[0] if og_img_el else ""

    # Галерея на странице overview (до очистки)
    gallery_html = ""
    for gsel in (".project-gallery", ".gallery", "#gallery", ".image-slider", ".carousel", ".project-hero"):
        gnodes = raw_soup.select(gsel)
        if gnodes:
            gallery_html += "\n".join(str(g) for g in gnodes)

    details_html = ""
    if "details" in pages:
        dsoup = clean_soup(pages["details"])
        dnode = dsoup.select_one(".section-details, .project-details, #details, article, main")
        details_html = str(dnode) if dnode else ""
    if not details_html and overview:
        osoup = clean_soup(overview)
        dnode = osoup.select_one(".section-details, .project-details, #details")
        details_html = str(dnode) if dnode else ""

    instructions_html = ""
    if "instructions" in pages:
        isoup = clean_soup(pages["instructions"])
        inode = isoup.select_one(".section-instructions, .instructions-list, #instructions, article, main")
        instructions_html = str(inode) if inode else ""

    parsed_logs = []
    if "logs" in pages:
        lsoup = clean_soup(pages["logs"])
        entries = lsoup.select(".log-entry, .project-log, article.post, li.log-item")
        for idx, entry in enumerate(entries, start=1):
            h = entry.select_one("h2, h3, .log-title")
            t = h.get_text(strip=True) if h else f"log-{idx}"
            body_el = entry.select_one(".log-body, .post-content, .content") or entry
            parsed_logs.append({"title": t, "body": str(body_el)})

    parsed_components = []
    if "components" in pages:
        csoup = clean_soup(pages["components"])
        for row in csoup.select(".component-item, table tr"):
            cols = [c.get_text(" ", strip=True) for c in row.select("td, .component-name, .component-qty, .component-desc")]
            if cols:
                parsed_components.append({"component": " | ".join(cols)})

    files_page_html = ""
    if "files" in pages:
        fsoup = clean_soup(pages["files"])
        fnode = fsoup.select_one(".section-files, .files-list, #files, article, main") or fsoup
        files_page_html = str(fnode)

    return {
        "id": pid,
        "name": title,
        "summary": summary,
        "cover_url": cover_url,
        "gallery_html": gallery_html,
        "description": details_html,
        "instructions_html": instructions_html,
        "files_html": files_page_html,
        "url": base_url,
        "logs_from_html": parsed_logs,
        "components_from_html": parsed_components,
    }


def generate_root_index(manifest: dict, username: str) -> None:
    lines = [
        f"# Hackaday.io Archive (`{username}`)",
        "",
        f"Автоматический архив публичных проектов профиля [hackaday.io/{username}](https://hackaday.io/{username}).",
        f"Последняя синхронизация: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}`.",
        "",
        "---",
        "",
        "## Проекты",
        "",
    ]
    for pid, info in manifest.get("projects", {}).items():
        slug = info.get("slug", str(pid))
        title = info.get("name", slug)
        summary = info.get("summary", "")
        cover = info.get("cover_path", "")
        logs_cnt = info.get("logs_count", 0)
        assets_cnt = info.get("assets_count", 0)

        lines.append(f"### [{title}](projects/{slug}/README.md)")
        if cover:
            lines.append(f"![{title}](projects/{slug}/{cover.lstrip('./')})")
            lines.append("")
        if summary:
            lines.append(f"> {summary}")
            lines.append("")
        lines.append(f"- **ID**: `{pid}` | **Медиа/файлов**: {assets_cnt} | **Логов**: {logs_cnt} | [Оригинал на Hackaday.io](https://hackaday.io/project/{pid})")
        lines.append("")

    Path("index.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    manifest = load_manifest()

    user_info = v1_get(f"/users/{USER_ID}")
    if isinstance(user_info, dict):
        USER_FILE.parent.mkdir(parents=True, exist_ok=True)
        USER_FILE.write_text(json.dumps(user_info, indent=2, ensure_ascii=False), encoding="utf-8")
    elif USER_FILE.exists():
        user_info = json.loads(USER_FILE.read_text(encoding="utf-8"))
    else:
        user_info = {}

    username = ENV_USERNAME or user_info.get("username", "")
    profile_url = user_info.get("url") or (f"https://hackaday.io/{username}" if username else "")
    print(f"[INFO] User: username={username!r}, id={USER_ID}, profile_url={profile_url!r}")

    discovered, manual_set, from_projects_tab = discover_project_urls(username, profile_url)
    print(f"[INFO] Candidate project IDs ({len(discovered)}): {list(discovered.keys())}")

    if not discovered:
        raise RuntimeError("Не найдено ни одного проекта.")

    for pid, proj_web_url in discovered.items():
        project_json = v1_get(f"/projects/{pid}")
        overview_html = fetch_html(proj_web_url)

        if not project_json and not overview_html:
            print(f"[WARN] Could not fetch project {pid}, skipping.")
            continue

        # Проверяем владельца ДО скачивания остальных вкладок (экономим время и запросы)
        if not is_owned_by_user(pid, project_json, overview_html, username, manual_set, from_projects_tab):
            print(f"[SKIP] Project {pid} is not owned by {username} ({USER_ID}).")
            continue

        proj_data_tmp = project_json if isinstance(project_json, dict) else {}
        if proj_data_tmp.get("is_private") is True or proj_data_tmp.get("private") is True:
            print(f"[SKIP] Private project {pid}")
            continue

        updated_marker = str(proj_data_tmp.get("updated") or "")
        prev_entry = manifest["projects"].get(str(pid), {})
        proj_slug_prev = prev_entry.get("slug")
        if (
            not FORCE_RESYNC
            and prev_entry.get("schema_version") == SCHEMA_VERSION
            and updated_marker
            and prev_entry.get("updated") == updated_marker
            and proj_slug_prev
            and (PROJECTS_DIR / proj_slug_prev).exists()
        ):
            print(f"[SKIP] Project {pid} unchanged.")
            continue

        # Докачиваем остальные вкладки только для своих проектов
        pages: dict[str, str] = {}
        if overview_html:
            pages["overview"] = overview_html
        for subpage in ("/details", "/logs", "/components", "/instructions", "/files"):
            html = fetch_html(f"{proj_web_url}{subpage}")
            if html:
                pages[subpage.strip("/")] = html

        html_parsed = parse_html_project(pid, pages, proj_web_url)
        proj_data = project_json if isinstance(project_json, dict) else html_parsed
        proj_name = proj_data.get("name") or html_parsed["name"] or f"project-{pid}"
        proj_slug = f"{pid}-{slugify(proj_name)}"
        proj_dir = PROJECTS_DIR / proj_slug

        print(f"[SYNC] Backing up project {pid}: {proj_name}")

        # Вычищаем старые assets и старую raw внутри projects/, чтобы убрать мусор из v1
        assets_dir = proj_dir / "assets"
        if assets_dir.exists():
            shutil.rmtree(assets_dir)
        old_raw = proj_dir / "raw"
        if old_raw.exists():
            shutil.rmtree(old_raw)

        raw_dir = ARCHIVE_RAW_DIR / str(pid)
        raw_pages_dir = raw_dir / "pages"
        logs_dir = proj_dir / "logs"
        for d in (raw_dir, raw_pages_dir, assets_dir, logs_dir):
            d.mkdir(parents=True, exist_ok=True)

        for name, html in pages.items():
            (raw_pages_dir / f"{name}.html").write_text(html, encoding="utf-8")

        logs = v1_paginated(f"/projects/{pid}/logs", "logs") if project_json else []
        if not logs:
            logs = html_parsed["logs_from_html"]

        components = v1_paginated(f"/projects/{pid}/components", "components") if project_json else []
        if not components:
            components = html_parsed["components_from_html"]

        tags = v1_get(f"/projects/{pid}/tags") if project_json else None

        if project_json:
            (raw_dir / "project.json").write_text(json.dumps(project_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "components.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
        if tags is not None:
            (raw_dir / "tags.json").write_text(json.dumps(tags, indent=2, ensure_ascii=False), encoding="utf-8")

        # Строгий сбор CDN-ссылок ТОЛЬКО из контента проекта (без сайдбара/чужих аватарок)
        cdn_urls: set[str] = set()
        cover_url = html_parsed.get("cover_url") or (proj_data.get("image_url") or "").split("?")[0]
        if "cdn.hackaday.io/" in cover_url and not is_small_avatar_url(cover_url):
            cdn_urls.add(cover_url)

        cdn_urls.update(extract_cdn_from_fragment(html_parsed["gallery_html"], allow_images=True))
        cdn_urls.update(extract_cdn_from_fragment(proj_data.get("description") or "", allow_images=True))
        cdn_urls.update(extract_cdn_from_fragment(html_parsed["description"], allow_images=True))
        cdn_urls.update(extract_cdn_from_fragment(html_parsed["instructions_html"], allow_images=True))
        cdn_urls.update(extract_cdn_from_fragment(html_parsed["files_html"], allow_images=False))
        for l in logs:
            if isinstance(l, dict):
                cdn_urls.update(extract_cdn_from_fragment(l.get("body") or "", allow_images=True))

        print(f"[INFO] Project {pid} clean CDN assets found: {len(cdn_urls)}")

        url_map: dict[str, str] = {}
        downloaded_meta: list[dict] = []
        large_files: list[dict] = []
        for url in sorted(cdn_urls):
            meta = download_asset(url, assets_dir, pid)
            if meta:
                downloaded_meta.append(meta)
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
        cover_local = url_map.get(cover_url, "")

        readme_lines = [
            f"[← Все проекты](../../index.md)",
            "",
            f"# {proj_name}",
            "",
        ]
        if cover_local:
            readme_lines.extend([f"![{proj_name}]({cover_local})", ""])
        readme_lines.extend([
            f"- **Original URL**: {proj_web_url}",
            f"- **Summary**: {summary_text}",
            "",
        ])

        nav_links = []
        if html_parsed["instructions_html"]:
            nav_links.append("[Инструкции по сборке](instructions.md)")
        if components:
            nav_links.append("[Компоненты (BOM)](bom.md)")
        if downloaded_meta:
            nav_links.append("[Файлы и медиа](files.md)")
        if nav_links:
            readme_lines.extend(["**Разделы**: " + " | ".join(nav_links), ""])

        readme_lines.extend(["## Details", "", localize_and_md(desc_html, prefix="./")])

        if logs:
            readme_lines.extend(["", "## Project Logs", ""])
            for idx, log in enumerate(logs, start=1):
                if not isinstance(log, dict):
                    continue
                l_title = log.get("title") or f"log-{idx}"
                fname = f"{idx:03d}-{slugify(l_title)}.md"
                readme_lines.append(f"- [{l_title}](logs/{fname})")
                body_md = f"[← К проекту](../README.md)\n\n# {l_title}\n\n" + localize_and_md(log.get("body") or "", prefix="../")
                (logs_dir / fname).write_text(body_md, encoding="utf-8")

        (proj_dir / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")

        if html_parsed["instructions_html"]:
            instr_md = f"[← К проекту](README.md)\n\n# {proj_name} — Build Instructions\n\n" + localize_and_md(html_parsed["instructions_html"], prefix="./")
            (proj_dir / "instructions.md").write_text(instr_md, encoding="utf-8")

        if downloaded_meta:
            files_lines = [f"[← К проекту](README.md)", "", f"# Файлы и медиа — {proj_name}", "", "| Файл | Размер | Хранилище |", "|---|---|---|"]
            for m in downloaded_meta:
                link = m["path"] if m["storage"] == "git" else m["release_url"]
                size_kb = round(m["size"] / 1024, 1)
                files_lines.append(f"| [{m['name']}]({link}) | {size_kb} KB | `{m['storage']}` |")
            (proj_dir / "files.md").write_text("\n".join(files_lines), encoding="utf-8")

        if components:
            dict_rows = [c for c in components if isinstance(c, dict)]
            keys = sorted({k for c in dict_rows for k in c.keys()})
            if keys:
                with (proj_dir / "bom.csv").open("w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(dict_rows)
                bom_lines = [f"[← К проекту](README.md)", "", f"# BOM — {proj_name}", "", "| " + " | ".join(keys) + " |", "|" + "|".join(["---"] * len(keys)) + "|"]
                for row in dict_rows:
                    vals = [str(row.get(k, "")).replace("|", "\\|").replace("\n", " ") for k in keys]
                    bom_lines.append("| " + " | ".join(vals) + " |")
                (proj_dir / "bom.md").write_text("\n".join(bom_lines), encoding="utf-8")

        manifest["projects"][str(pid)] = {
            "schema_version": SCHEMA_VERSION,
            "name": proj_name,
            "summary": summary_text,
            "cover_path": cover_local,
            "updated": updated_marker,
            "slug": proj_slug,
            "assets_count": len(url_map),
            "logs_count": len(logs),
        }
        save_manifest(manifest)

    generate_root_index(manifest, username)
    save_manifest(manifest)
    print(f"[DONE] Backup finished. Total projects in manifest: {len(manifest['projects'])}")


if __name__ == "__main__":
    main()
