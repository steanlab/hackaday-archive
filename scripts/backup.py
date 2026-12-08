import csv
import hashlib
import json
import mimetypes
import os
import random
import re
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup
from curl_cffi import requests as cf_requests
from markdownify import markdownify as md

API_V1_BASE = "https://api.hackaday.io/v1"
API_KEY = os.environ["HACKADAY_API_KEY"].strip()
USER_ID = str(os.environ["HACKADAY_USER_ID"]).strip()
ENV_USERNAME = os.environ.get("HACKADAY_USERNAME", "").strip()
MANUAL_PROJECT_IDS = os.environ.get("HACKADAY_PROJECT_IDS", "").strip()
REPO = os.environ["REPO"]

SCHEMA_VERSION = 13
MAX_GIT_FILE_BYTES = 20 * 1024 * 1024

STATE_FILE = Path("state/manifest.json")
USER_FILE = Path("state/user.json")
PROJECTS_DIR = Path("projects")
ARCHIVE_RAW_DIR = Path("archive_raw")

NOISE_SELECTORS = (
    "header", "footer", "nav", "script", "style", "noscript", "form", "button",
    ".footer", "#footer", ".footer-wrapper", "[class*='footer']", "[id*='footer']",
    "[class*='modal']", "[id*='modal']", ".popup", ".recommend", ".recommendations",
    ".sidebar", "#sidebar", ".left-column", ".project-sidebar",
    ".similar-projects", ".related-projects", ".followers", ".skulls",
    ".user-avatar", ".avatar", ".comment", ".comments", "#comments",
    ".project-owner", ".team-members", ".contributors", ".user-badge",
    ".likes-list", ".share-box", ".join-project", ".follow-project", ".login-box",
    "#j-discussions-title", ".section-discussions", ".discussions",
    ".section-similar-projects", ".headline-menu", ".project-menu",
    ".post-date", ".log-date", ".time-ago", ".time-card", ".bull",
)

PROSE_UI_LINK_TEXTS = {
    "read more »", "read more", "view all details", "collapse", "close",
    "back to overview", "« back to project details", "view gallery",
    "log in/sign up to comment", "become a member", "going up?",
    "yes, delete it", "cancel", "do not sell or share my personal information",
}

REL_TIME_RE = re.compile(
    r"^[•\s]*(?:\d+\s+(?:second|minute|hour|day|week|month|year)s?\s+ago"
    r"|\d+\s*(?:秒|分钟|小时|天|周|个月|年)前"
    r"|\d+\s*(?:秒|分|時間|日|週間|か月|年)前)?$",
    re.IGNORECASE,
)

api_session = requests.Session()
cf_session = cf_requests.Session()


def reset_cf_session() -> None:
    global cf_session
    try:
        cf_session.close()
    except Exception:
        pass
    cf_session = cf_requests.Session()


def load_manifest() -> dict:
    if STATE_FILE.exists():
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        data.setdefault("projects", {})
        data.setdefault("assets_cache", {})
        return data
    return {"projects": {}, "assets_cache": {}}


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
            return None
        except Exception:
            time.sleep(1)
    return None


def fetch_html_status(url: str) -> tuple[str | None, int]:
    """Возвращает (html, status_code). При 403/429 делает вежливый backoff и меняет TLS-профиль."""
    profiles = ("chrome", "chrome120", "safari15_5")
    for attempt in range(3):
        prof = profiles[attempt % len(profiles)]
        try:
            r = cf_session.get(
                url,
                impersonate=prof,
                headers={"Accept-Language": "en-US,en;q=0.9"},
                timeout=30,
            )
            title = ""
            if "<title>" in r.text:
                title = r.text.split("<title>")[1].split("</title>")[0].strip()
            if r.status_code == 200 and "Just a moment..." not in r.text and "Log In | Hackaday.io" not in title:
                time.sleep(random.uniform(1.8, 2.8))
                return r.text, 200
            if r.status_code == 404:
                time.sleep(random.uniform(1.0, 1.6))
                return None, 404
            wait = 15 * (attempt + 1)
            print(f"[WARN] HTML {url} -> HTTP {r.status_code}, title={title!r} (backoff {wait}s)")
            time.sleep(wait)
            reset_cf_session()
        except Exception as exc:
            print(f"[WARN] HTML failed {url}: {exc}")
            time.sleep(5)
    return None, 403


def fetch_html(url: str) -> str | None:
    html, _ = fetch_html_status(url)
    return html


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
    low = url.lower()
    if "avatar" in low or "/img/" in low or "analytics.supplyframe.com" in low:
        return True
    m = re.search(r"/images/resize/(\d+)x(\d+)/", low)
    if m and max(int(m.group(1)), int(m.group(2))) <= 150:
        return True
    return False


def normalize_cdn_url(url: str) -> str:
    if not url:
        return ""
    url = url.strip()
    if url.startswith("//"):
        url = "https:" + url
    return url.split("?")[0].strip()


def canonical_cdn_url(url: str) -> str:
    u = normalize_cdn_url(url)
    return re.sub(r"/images/resize/\d+x\d+/", "/images/", u)


def download_asset(url: str, proj_dir: Path, project_id: int, assets_cache: dict, preferred_name: str | None = None) -> dict | None:
    url = normalize_cdn_url(url)
    cache_key = f"{project_id}:{url}"
    cached = assets_cache.get(cache_key)

    if cached:
        if cached.get("storage") == "github_release":
            if preferred_name and cached.get("name") != preferred_name:
                cached["name"] = preferred_name
            return cached
        if cached.get("storage") == "git" and (proj_dir / cached["path"]).exists():
            if preferred_name and cached.get("name") != preferred_name:
                cached["name"] = preferred_name
            return cached

    try:
        req_url = url.replace(" ", "%20")
        candidate_urls = [req_url]
        orig_url = re.sub(r"/images/resize/\d+x\d+/", "/images/", req_url)
        if orig_url != req_url:
            candidate_urls.insert(0, orig_url)

        r = None
        used_url = req_url
        for cand in candidate_urls:
            resp = cf_requests.get(
                cand,
                impersonate="chrome",
                headers={"Accept-Language": "en-US,en;q=0.9"},
                timeout=60,
            )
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

        raw_name = preferred_name or Path(urlparse(used_url).path).name or "file"
        safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", raw_name)
        if "." not in safe_name:
            ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip()
            ext = mimetypes.guess_extension(ctype) or ".bin"
            safe_name = f"{safe_name}{ext}"

        filename = f"{url_hash}_{safe_name}"
        assets_dir = proj_dir / "assets"

        if len(content) <= MAX_GIT_FILE_BYTES:
            assets_dir.mkdir(parents=True, exist_ok=True)
            out = assets_dir / filename
            if not out.exists() or sha256_bytes(out.read_bytes()) != file_hash:
                out.write_bytes(content)
            meta = {
                "url": url,
                "downloaded_from": used_url,
                "storage": "git",
                "path": f"assets/{filename}",
                "name": preferred_name or safe_name,
                "sha256": file_hash,
                "size": len(content),
            }
        else:
            tmp = Path("/tmp") / filename
            tmp.write_bytes(content)
            release_url = upload_to_release(f"assets-project-{project_id}", tmp)
            tmp.unlink(missing_ok=True)
            meta = {
                "url": url,
                "downloaded_from": used_url,
                "storage": "github_release",
                "release_url": release_url,
                "name": preferred_name or safe_name,
                "sha256": file_hash,
                "size": len(content),
            }

        assets_cache[cache_key] = meta
        return meta
    except Exception as exc:
        print(f"[WARN] Asset download failed {url}: {exc}")
        return None


def discover_project_urls(username: str, profile_url: str) -> tuple[dict[int, str], set[int]]:
    discovered: dict[int, str] = {}
    manual_set: set[int] = set()

    if MANUAL_PROJECT_IDS:
        for part in re.split(r"[,\s]+", MANUAL_PROJECT_IDS):
            if part.isdigit():
                pid = int(part)
                discovered[pid] = f"https://hackaday.io/project/{pid}"
                manual_set.add(pid)

    candidate_pages = [f"https://hackaday.io/projects/hacker/{USER_ID}"]
    if profile_url:
        candidate_pages.append(profile_url.rstrip("/"))
    if username:
        candidate_pages.append(f"https://hackaday.io/{username}")

    for page_url in dict.fromkeys(candidate_pages):
        html = fetch_html(page_url)
        if not html:
            continue
        soup = BeautifulSoup(html, "html.parser")
        for sel in ("header", "footer", "nav", ".footer", "#footer"):
            for el in soup.select(sel):
                el.decompose()

        found_on_page = 0
        for a in soup.find_all("a", href=True):
            href = a["href"].split("?")[0].split("#")[0]
            m = re.match(r"^(?:https?://hackaday\.io)?(/project/(\d+)(?:-[^/]+)?)/?$", href)
            if m:
                pid = int(m.group(2))
                if pid == 37 and pid not in manual_set:
                    continue
                full_url = f"https://hackaday.io{m.group(1)}"
                if pid not in discovered or len(full_url) > len(discovered[pid]):
                    discovered[pid] = full_url
                    found_on_page += 1
        print(f"[INFO] Scanned {page_url} -> found {found_on_page} project link(s)")
        if "/projects/hacker/" in page_url and found_on_page > 0:
            break

    return discovered, manual_set


def is_owned_by_user(
    pid: int,
    project_json: dict | None,
    overview_html: str | None,
    username: str,
    manual_set: set[int],
) -> bool:
    if pid in manual_set:
        return True
    if pid == 37:
        return False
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
    return False


def clean_soup(html: str, strip_prose_ui: bool = True) -> BeautifulSoup:
    soup = BeautifulSoup(html, "html.parser")
    for sel in NOISE_SELECTORS:
        for el in soup.select(sel):
            el.decompose()

    for img in soup.find_all("img"):
        real_src = ""
        for attr in ("data-src", "data-original", "data-lazy", "data-cfsrc", "data-full", "data-large", "src"):
            cand = (img.get(attr) or "").strip()
            if cand and not cand.startswith("data:") and "/img/placeholder" not in cand:
                real_src = cand
                break
        if not real_src and img.get("srcset"):
            first_src = img["srcset"].split(",")[0].strip().split(" ")[0].strip()
            if first_src and not first_src.startswith("data:"):
                real_src = first_src
        if real_src:
            img["src"] = real_src

    for img in soup.find_all("img"):
        src = (img.get("src") or "").strip()
        if not src or src.startswith("data:") or is_small_avatar_url(src):
            img.decompose()

    for el in soup.find_all(["span", "time", "small", "p", "div"]):
        if not el.find(True) and REL_TIME_RE.match(el.get_text(" ", strip=True)):
            el.decompose()

    for h in soup.find_all(["h1", "h2", "h3"]):
        htxt = h.get_text(" ", strip=True).lower()
        if any(bad in htxt for bad in (
            "similar projects", "become a hackaday.io member", "report project as inappropriate",
            "just one more thing", "does this project spark your interest", "enjoy this project",
        )):
            parent = h.find_parent(["section", "div"])
            if parent and parent.name != "body" and len(parent.get_text()) < 6000:
                parent.decompose()

    if strip_prose_ui:
        for a in soup.find_all("a"):
            href = (a.get("href") or "").strip().lower()
            txt = a.get_text(" ", strip=True).lower()
            if href.startswith("javascript:") or txt in PROSE_UI_LINK_TEXTS or re.match(r"^view all \d+ ", txt):
                a.decompose()
            elif any(f_txt == txt for f_txt in ("about us", "contact hackaday.io", "give feedback", "terms of use", "privacy policy", "hackaday api")):
                a.decompose()

    for tag, attr in (("a", "href"), ("img", "src")):
        for el in soup.find_all(tag):
            val = (el.get(attr) or "").strip()
            if val.startswith("//"):
                el[attr] = f"https:{val}"
            elif val.startswith("/"):
                el[attr] = f"https://hackaday.io{val}"
    return soup


def replace_iframes_with_links(html_text: str) -> str:
    if not html_text or "<iframe" not in html_text.lower():
        return html_text
    soup = BeautifulSoup(html_text, "html.parser")
    for iframe in soup.find_all("iframe"):
        src = (iframe.get("src") or iframe.get("data-src") or "").strip()
        if not src:
            iframe.decompose()
            continue
        if src.startswith("//"):
            src = "https:" + src

        target_url = src
        label = f"🎬 Embedded video ({src})"

        vm = re.search(r"player\.vimeo\.com/video/(\d+)", src)
        if vm:
            vid = vm.group(1)
            qs = parse_qs(urlparse(src).query)
            h_param = qs.get("h", [None])[0]
            target_url = f"https://vimeo.com/{vid}/{h_param}" if h_param else f"https://vimeo.com/{vid}"
            label = f"🎬 Watch video on Vimeo ({target_url})"
        else:
            ym = re.search(r"(?:youtube\.com|youtube-nocookie\.com)/embed/([a-zA-Z0-9_-]+)", src)
            if ym:
                target_url = f"https://www.youtube.com/watch?v={ym.group(1)}"
                label = f"🎬 Watch video on YouTube ({target_url})"

        p = soup.new_tag("p")
        a = soup.new_tag("a", href=target_url)
        a.string = label
        p.append(a)
        iframe.replace_with(p)

    return str(soup)


def extract_sidebar_meta(overview_html: str) -> tuple[list[dict], list[str], dict[str, str]]:
    links: list[dict] = []
    tags: list[str] = []
    tab_urls: dict[str, str] = {}
    if not overview_html:
        return links, tags, tab_urls

    soup = BeautifulSoup(overview_html, "html.parser")

    for a in soup.find_all("a", href=True):
        href = a["href"].split("?")[0].split("#")[0]
        m = re.match(r"^(?:https?://hackaday\.io)?(/project/\d+(?:-[^/]+)?/(details|files|components|logs|instructions|gallery))/?$", href)
        if m:
            tab_urls[m.group(2)] = f"https://hackaday.io{m.group(1)}"

    seen_tags = set()
    for a in soup.find_all("a", href=True):
        if "/projects?tag=" in a["href"]:
            t = a.get_text(" ", strip=True)
            if t and t not in seen_tags:
                seen_tags.add(t)
                tags.append(t)

    slice_html = ""
    team_m = re.search(r">\s*Team\b[\s\S]{0,120}?\(\d+\)", overview_html, re.IGNORECASE)
    tag_m = re.search(r"/projects\?tag=", overview_html, re.IGNORECASE)
    if team_m and tag_m and tag_m.start() > team_m.start():
        slice_html = overview_html[team_m.start():tag_m.start()]
    elif tag_m:
        slice_html = overview_html[max(0, tag_m.start() - 15000):tag_m.start()]
    elif team_m:
        slice_html = overview_html[team_m.start():team_m.start() + 12000]

    ignore_hosts = (
        "hackaday.io", "supplyframe.com", "dev.hackaday.io", "tindie.com",
        "twitter.com", "x.com", "facebook.com", "instagram.com", "linkedin.com",
    )
    seen_hrefs = set()
    if slice_html:
        slice_soup = BeautifulSoup(slice_html, "html.parser")
        for a in slice_soup.find_all("a", href=True):
            href = a["href"].strip()
            txt = a.get_text(" ", strip=True)
            if not href.startswith("http") or not txt:
                continue
            host = urlparse(href).netloc.lower()
            if any(h in host for h in ignore_hosts):
                continue
            if "hackaday.com/about" in href:
                continue
            if href not in seen_hrefs:
                seen_hrefs.add(href)
                links.append({"title": txt, "url": href})

    return links, tags, tab_urls


def extract_cdn_from_fragment(html_fragment: str) -> set[str]:
    urls: set[str] = set()
    if not html_fragment:
        return urls
    soup = BeautifulSoup(html_fragment, "html.parser")
    for img in soup.find_all("img"):
        cls = " ".join(img.get("class") or []).lower()
        if "avatar" in cls:
            continue
        for attr in ("data-src", "data-original", "data-lazy", "data-cfsrc", "data-full", "data-large", "src"):
            src = normalize_cdn_url(img.get(attr, ""))
            if "cdn.hackaday.io/" in src and not is_small_avatar_url(src):
                urls.add(canonical_cdn_url(src))
    for a in soup.find_all("a", href=True):
        href = normalize_cdn_url(a["href"])
        if "cdn.hackaday.io/files/" in href:
            urls.add(href)
        elif "cdn.hackaday.io/images/" in href and not is_small_avatar_url(href):
            urls.add(canonical_cdn_url(href))
    for el in soup.find_all(style=True):
        for bg in re.findall(r"url\(['\"]?(https?://cdn\.hackaday\.io/[^)'\"]+)", el["style"]):
            u = normalize_cdn_url(bg)
            if not is_small_avatar_url(u):
                urls.add(canonical_cdn_url(u))
    for src_el in soup.find_all("source", src=True):
        s = normalize_cdn_url(src_el["src"])
        if "cdn.hackaday.io/" in s:
            urls.add(s)
    return urls


def extract_gallery_images(gallery_html: str, overview_html: str) -> list[str]:
    urls: set[str] = set()

    def add_u(u: str) -> None:
        u = normalize_cdn_url(u)
        if "cdn.hackaday.io/images/" in u and not is_small_avatar_url(u):
            urls.add(canonical_cdn_url(u))

    if gallery_html:
        gsoup = clean_soup(gallery_html)
        for u in extract_cdn_from_fragment(str(gsoup)):
            add_u(u)
        for m in re.findall(r"https?:\\/\\/cdn\.hackaday\.io\\/images\\/[^\"'<>]+|https?://cdn\.hackaday\.io/images/[^\"'<>]+", gallery_html):
            add_u(m.replace("\\/", "/").split()[0] if " " not in m else m.replace("\\/", "/"))

    if overview_html:
        osoup = BeautifulSoup(overview_html, "html.parser")
        og = osoup.select_one("meta[property='og:image']")
        if og and og.get("content"):
            add_u(og["content"])
        for gsel in (".project-gallery", ".gallery", "#gallery", ".image-slider", ".carousel", ".project-hero", ".slider"):
            for g in osoup.select(gsel):
                for u in extract_cdn_from_fragment(str(g)):
                    add_u(u)

    return sorted(urls)


def find_cdn_in_element_tree(node) -> str | None:
    for el in [node] + list(node.find_all(True)):
        for val in el.attrs.values():
            candidates = val if isinstance(val, list) else [val]
            for v in candidates:
                if not isinstance(v, str):
                    continue
                v_clean = v.strip()
                if v_clean.startswith(("http://cdn.hackaday.io/", "https://cdn.hackaday.io/", "//cdn.hackaday.io/")):
                    u = normalize_cdn_url(v_clean)
                    if not is_small_avatar_url(u):
                        return canonical_cdn_url(u) if "/images/" in u else u
                m = re.search(r"https?://cdn\.hackaday\.io/[^\"'<>)]+", v_clean)
                if m:
                    u = normalize_cdn_url(m.group(0))
                    if not is_small_avatar_url(u):
                        return canonical_cdn_url(u) if "/images/" in u else u
    return None


def parse_files_page(files_html: str) -> list[dict]:
    if not files_html:
        return []
    soup = clean_soup(files_html, strip_prose_ui=False)
    container = soup.select_one(".section-files, .files-list, #files, .content-left, #content") or soup.body or soup

    parsed_files: list[dict] = []
    seen_keys: set[str] = set()

    blocks = []
    for a in container.find_all("a"):
        txt = a.get_text(" ", strip=True).lower()
        href = a.get("href", "")
        if txt in ("download", "preview") or "cdn.hackaday.io/" in href:
            card = a.find_parent(["li", "tr", "article"]) or a.find_parent("div")
            if card and len(card.get_text()) > 3000:
                card = a.parent
            if card and card not in blocks:
                blocks.append(card)

    for block in blocks:
        file_url = find_cdn_in_element_tree(block)
        raw_lines = [ln.strip() for ln in block.get_text("\n", strip=True).splitlines() if ln.strip()]
        skip_words = {"download", "preview", "files", "view all"}
        clean_lines = [ln for ln in raw_lines if ln.lower() not in skip_words]
        if not clean_lines:
            continue

        title_el = block.select_one("h3, h4, .file-name, .title, strong, b")
        filename = title_el.get_text(" ", strip=True) if title_el else ""
        if not filename or filename.lower() in skip_words:
            filename = clean_lines[0]

        desc_parts = []
        meta_line = ""
        for ln in clean_lines:
            if ln == filename:
                continue
            if re.search(r"\b(kB|MB|bytes|KB)\b.*\d{2}/\d{2}/\d{4}", ln, re.IGNORECASE):
                meta_line = ln
            else:
                desc_parts.append(ln)

        dedup_key = file_url or f"name:{filename}"
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        parsed_files.append({
            "name": filename,
            "description": " ".join(desc_parts).strip(),
            "meta": meta_line,
            "url": file_url or "",
        })

    return parsed_files


def fetch_project_logs(pid: int, proj_web_url: str, pages: dict[str, str], raw_dir: Path) -> list[dict]:
    logs_html = pages.get("logs", "")
    if not logs_html:
        return []

    prev_logs_by_url: dict[str, dict] = {}
    prev_logs_file = raw_dir / "logs.json"
    if prev_logs_file.exists():
        try:
            for item in json.loads(prev_logs_file.read_text(encoding="utf-8")):
                if isinstance(item, dict) and item.get("url"):
                    prev_logs_by_url[item["url"]] = item
        except Exception:
            pass

    all_logs_pages = [logs_html]
    seen_page_nums = {"1"}
    soup_p1 = clean_soup(logs_html, strip_prose_ui=False)
    for a in soup_p1.find_all("a", href=True):
        m_p = re.search(rf"/project/{pid}(?:-[^/]+)?/logs(?:/page/|\?page=)(\d+)", a["href"])
        if m_p and m_p.group(1) not in seen_page_nums and int(m_p.group(1)) <= 20:
            seen_page_nums.add(m_p.group(1))
            extra_html = fetch_html(a["href"])
            if extra_html:
                all_logs_pages.append(extra_html)

    log_links: list[str] = []
    seen_ids: set[str] = set()
    for p_html in all_logs_pages:
        soup = clean_soup(p_html)
        for a in soup.find_all("a", href=True):
            href = a["href"].split("?")[0].split("#")[0]
            m = re.search(rf"https?://hackaday\.io/project/{pid}(?:-[^/]+)?/log/(\d+)(?:-[^/]+)?", href)
            if m:
                lid = m.group(1)
                if lid not in seen_ids:
                    seen_ids.add(lid)
                    log_links.append(href)

    parsed_logs: list[dict] = []
    if log_links:
        print(f"[INFO] Project {pid}: found {len(log_links)} individual log link(s)")
        for idx, l_url in enumerate(log_links, start=1):
            l_html, status = fetch_html_status(l_url)
            if not l_html:
                # При 403 не теряем уже сохранённый лог!
                if status != 404 and l_url in prev_logs_by_url:
                    print(f"[INFO] Project {pid}: using cached log {l_url} due to HTTP {status}")
                    parsed_logs.append(prev_logs_by_url[l_url])
                continue
            lsoup = clean_soup(l_html)
            h1 = lsoup.select_one("h1, h2, .log-title")
            title = h1.get_text(" ", strip=True) if h1 else f"Log {idx}"
            body_el = (
                lsoup.select_one(".post-content, .log-body, .section-log, .entry-content, .content-left, #content")
                or lsoup.body
            )
            parsed_logs.append({
                "title": title,
                "url": l_url,
                "body": str(body_el) if body_el else "",
            })
        return parsed_logs

    lsoup = clean_soup(logs_html)
    entries = lsoup.select(".log-entry, .project-log, article.post, li.log-item, .section-logs li")
    for idx, entry in enumerate(entries, start=1):
        txt = entry.get_text(" ", strip=True)
        if len(txt) < 20 or "no logs" in txt.lower():
            continue
        h = entry.select_one("h2, h3, .log-title")
        t = h.get_text(" ", strip=True) if h else f"Log {idx}"
        body_el = entry.select_one(".log-body, .post-content, .content") or entry
        parsed_logs.append({"title": t, "url": f"{proj_web_url}/logs", "body": str(body_el)})

    return parsed_logs


def extract_main_section_html(page_html: str, preferred_selectors: tuple[str, ...]) -> str:
    if not page_html:
        return ""
    soup = clean_soup(page_html)
    for sel in preferred_selectors:
        node = soup.select_one(sel)
        if node and len(node.get_text(strip=True)) > 40:
            return str(node)
    body = soup.body or soup
    return str(body)


def parse_components_html(comp_html: str) -> list[dict]:
    if not comp_html:
        return []
    soup = clean_soup(comp_html)
    container = soup.select_one(".section-components, .components-list, #components, .content-left, #content") or soup.body or soup
    rows = []
    for row in container.select("li, tr, .component-item"):
        txt = row.get_text(" | ", strip=True)
        if not txt or len(txt) < 3:
            continue
        if txt.lower().startswith(("description", "details", "files", "components", "logs", "instructions", "© 20")):
            continue
        rows.append({"component": txt})
    return rows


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
    cover_url = canonical_cdn_url(og_img_el.get("content", "")) if og_img_el else ""

    sidebar_links, tags, _ = extract_sidebar_meta(overview)

    details_html = extract_main_section_html(
        pages.get("details", ""),
        (".section-details", ".project-details", "#details", ".content-left", "#content", ".container-main"),
    )
    if not details_html and overview:
        osoup = clean_soup(overview)
        dnode = osoup.select_one(".section-details, .project-details, #details")
        details_html = str(dnode) if dnode else ""

    instructions_html = extract_main_section_html(
        pages.get("instructions", ""),
        (".section-instructions", ".instructions-list", "#instructions", ".content-left", "#content", "ol"),
    )

    gallery_urls = extract_gallery_images(pages.get("gallery", ""), overview)
    parsed_files = parse_files_page(pages.get("files", ""))
    parsed_components = parse_components_html(pages.get("components", ""))

    return {
        "id": pid,
        "name": title,
        "summary": summary,
        "cover_url": cover_url,
        "gallery_urls": gallery_urls,
        "sidebar_links": sidebar_links,
        "tags": tags,
        "description": details_html,
        "instructions_html": instructions_html,
        "parsed_files": parsed_files,
        "url": base_url,
        "components_from_html": parsed_components,
    }


def generate_root_index(manifest: dict, username: str) -> None:
    lines = [
        f"# Hackaday.io Archive (`{username}`)",
        "",
        f"Автоматический архив публичных проектов профиля [hackaday.io/{username}](https://hackaday.io/{username}).",
        "Синхронизируется автоматически раз в сутки через GitHub Actions.",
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
        files_cnt = info.get("files_count", 0)

        lines.append(f"### [{title}](projects/{slug}/README.md)")
        if cover:
            lines.append(f"![{title}](projects/{slug}/{cover.lstrip('./')})")
            lines.append("")
        if summary:
            lines.append(f"> {summary}")
            lines.append("")
        lines.append(
            f"- **ID**: `{pid}` | **Файлов**: {files_cnt} | **Медиа/ассетов**: {assets_cnt} | **Логов**: {logs_cnt} "
            f"| [Оригинал на Hackaday.io](https://hackaday.io/project/{pid})"
        )
        lines.append("")

    Path("index.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    manifest = load_manifest()
    assets_cache = manifest.setdefault("assets_cache", {})

    if "37" in manifest.get("projects", {}):
        slug_37 = manifest["projects"].pop("37").get("slug", "")
        if slug_37 and (PROJECTS_DIR / slug_37).exists():
            shutil.rmtree(PROJECTS_DIR / slug_37)
        if (ARCHIVE_RAW_DIR / "37").exists():
            shutil.rmtree(ARCHIVE_RAW_DIR / "37")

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

    discovered, manual_set = discover_project_urls(username, profile_url)
    print(f"[INFO] Candidate project IDs ({len(discovered)}): {list(discovered.keys())}")

    if not discovered:
        raise RuntimeError("Не найдено ни одного проекта.")

    for pid, proj_web_url in discovered.items():
        project_json = v1_get(f"/projects/{pid}")
        overview_html, ov_status = fetch_html_status(proj_web_url)

        if not overview_html:
            # Если overview не открылся (напр. 403), НЕ стираем и НЕ пропускаем проект в manifest — берем кэш!
            cached_ov = ARCHIVE_RAW_DIR / str(pid) / "pages" / "overview.html"
            if ov_status != 404 and cached_ov.exists():
                print(f"[INFO] Project {pid}: overview HTTP {ov_status}, keeping cached raw overview.")
                overview_html = cached_ov.read_text(encoding="utf-8")
            elif not project_json:
                print(f"[WARN] Could not fetch project {pid} (HTTP {ov_status}), keeping existing backup untouched.")
                continue

        if not is_owned_by_user(pid, project_json, overview_html, username, manual_set):
            print(f"[SKIP] Project {pid} is not owned by {username} ({USER_ID}).")
            continue

        proj_data_tmp = project_json if isinstance(project_json, dict) else {}
        if proj_data_tmp.get("is_private") is True or proj_data_tmp.get("private") is True:
            print(f"[SKIP] Private project {pid}")
            continue

        raw_dir = ARCHIVE_RAW_DIR / str(pid)
        raw_pages_dir = raw_dir / "pages"

        pages: dict[str, str] = {}
        if overview_html:
            pages["overview"] = overview_html
            _, _, tab_urls = extract_sidebar_meta(overview_html)
        else:
            tab_urls = {}

        for tab in ("details", "logs", "components", "instructions", "files", "gallery"):
            candidates = []
            if tab in tab_urls:
                candidates.append(tab_urls[tab])
            candidates.append(f"https://hackaday.io/project/{pid}/{tab}")
            candidates.append(f"{proj_web_url}/{tab}")

            got_tab = False
            last_status = 404
            for cand_url in dict.fromkeys(candidates):
                html, status = fetch_html_status(cand_url)
                last_status = status
                if html:
                    pages[tab] = html
                    got_tab = True
                    break
                # При 403 не долбим второй URL подряд (сразу идём в кэш, если есть)
                if status != 404:
                    break

            if not got_tab and last_status != 404:
                cached_tab = raw_pages_dir / f"{tab}.html"
                if cached_tab.exists():
                    print(f"[INFO] Project {pid} tab '{tab}' HTTP {last_status}, using cached raw page.")
                    pages[tab] = cached_tab.read_text(encoding="utf-8")

        html_parsed = parse_html_project(pid, pages, proj_web_url)
        proj_data = project_json if isinstance(project_json, dict) else html_parsed
        proj_name = proj_data.get("name") or html_parsed["name"] or f"project-{pid}"
        proj_slug = f"{pid}-{slugify(proj_name)}"
        proj_dir = PROJECTS_DIR / proj_slug

        prev_slug = manifest.get("projects", {}).get(str(pid), {}).get("slug")
        if prev_slug and prev_slug != proj_slug and (PROJECTS_DIR / prev_slug).exists():
            shutil.rmtree(PROJECTS_DIR / prev_slug)

        print(f"[SYNC] Checking project {pid}: {proj_name}")

        assets_dir = proj_dir / "assets"
        logs_dir = proj_dir / "logs"
        old_raw = proj_dir / "raw"
        if old_raw.exists():
            shutil.rmtree(old_raw)

        for d in (raw_dir, raw_pages_dir, assets_dir, logs_dir):
            d.mkdir(parents=True, exist_ok=True)

        for name, html in pages.items():
            (raw_pages_dir / f"{name}.html").write_text(html, encoding="utf-8")

        logs = fetch_project_logs(pid, proj_web_url, pages, raw_dir)
        # Если логи перегенерируются успешно — пересоздаём папку logs_dir чисто
        if logs_dir.exists():
            shutil.rmtree(logs_dir)
            logs_dir.mkdir(parents=True, exist_ok=True)

        components = html_parsed["components_from_html"]
        tags = html_parsed["tags"]
        parsed_files = html_parsed["parsed_files"]

        if project_json:
            (raw_dir / "project.json").write_text(json.dumps(project_json, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "logs.json").write_text(json.dumps(logs, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "components.json").write_text(json.dumps(components, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "files.json").write_text(json.dumps(parsed_files, indent=2, ensure_ascii=False), encoding="utf-8")
        (raw_dir / "meta.json").write_text(
            json.dumps({"links": html_parsed["sidebar_links"], "tags": tags}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        preferred_names: dict[str, str] = {}
        cdn_urls: set[str] = set()

        cover_url = html_parsed.get("cover_url") or canonical_cdn_url(proj_data.get("image_url") or "")
        if "cdn.hackaday.io/" in cover_url and not is_small_avatar_url(cover_url):
            cdn_urls.add(cover_url)

        for g_url in html_parsed["gallery_urls"]:
            cdn_urls.add(g_url)

        for fitem in parsed_files:
            if fitem.get("url"):
                cdn_urls.add(fitem["url"])
                if fitem.get("name"):
                    preferred_names[fitem["url"]] = fitem["name"]

        cdn_urls.update(extract_cdn_from_fragment(html_parsed["description"]))
        cdn_urls.update(extract_cdn_from_fragment(html_parsed["instructions_html"]))
        for l in logs:
            if isinstance(l, dict):
                cdn_urls.update(extract_cdn_from_fragment(l.get("body") or ""))

        print(
            f"[INFO] Project {pid}: files={len(parsed_files)}, gallery={len(html_parsed['gallery_urls'])}, "
            f"components={len(components)}, logs={len(logs)}, links={len(html_parsed['sidebar_links'])}, "
            f"total_cdn_assets={len(cdn_urls)}"
        )

        url_map: dict[str, str] = {}
        downloaded_meta: dict[str, dict] = {}
        large_files: list[dict] = []
        active_asset_paths: set[str] = set()

        for url in sorted(cdn_urls):
            meta = download_asset(url, proj_dir, pid, assets_cache, preferred_name=preferred_names.get(url))
            if meta:
                downloaded_meta[url] = meta
                if meta["storage"] == "git":
                    url_map[url] = f"./{meta['path']}"
                    active_asset_paths.add(Path(meta["path"]).name)
                else:
                    url_map[url] = meta["release_url"]
                    large_files.append(meta)

        if assets_dir.exists():
            for existing_f in assets_dir.iterdir():
                if existing_f.is_file() and existing_f.name not in active_asset_paths:
                    existing_f.unlink()

        large_json_path = proj_dir / "large_files.json"
        if large_files:
            large_json_path.write_text(json.dumps(large_files, indent=2, ensure_ascii=False), encoding="utf-8")
        else:
            large_json_path.unlink(missing_ok=True)

        def localize_and_md(html_text: str, prefix: str = "") -> str:
            text = replace_iframes_with_links(html_text or "")
            for remote, local in sorted(url_map.items(), key=lambda x: -len(x[0])):
                target = local.replace("./assets/", f"{prefix}assets/") if local.startswith("./assets/") else local
                text = re.sub(re.escape(remote) + r"(\?[^\s\"'<>)]*)?", target, text)
                remote_orig = re.sub(r"/images/resize/\d+x\d+/", "/images/", remote)
                if remote_orig == remote:
                    fname_part = re.escape(Path(urlparse(remote).path).name)
                    text = re.sub(rf"https?://cdn\.hackaday\.io/images/resize/\d+x\d+/{fname_part}(\?[^\s\"'<>)]*)?", target, text)
            out_md = md(text, heading_style="ATX")
            out_md = re.split(r"\n©\s*20\d{2}\s+Hackaday", out_md)[0].strip()
            return out_md

        desc_html = html_parsed["description"] or proj_data.get("description") or ""
        summary_text = html_parsed["summary"] or proj_data.get("summary") or ""
        cover_local = url_map.get(cover_url, "")

        readme_lines = [
            "[← Все проекты](../../index.md)",
            "",
            f"# {proj_name}",
            "",
        ]
        if cover_local:
            readme_lines.extend([f"![{proj_name}]({cover_local})", ""])
        readme_lines.extend([
            f"- **Original URL**: {proj_web_url}",
            f"- **Summary**: {summary_text}",
        ])
        if html_parsed["tags"]:
            readme_lines.append("- **Tags**: " + ", ".join(f"`{t}`" for t in html_parsed["tags"]))
        readme_lines.append("")

        if html_parsed["sidebar_links"]:
            readme_lines.extend(["## Links", ""])
            for lk in html_parsed["sidebar_links"]:
                readme_lines.append(f"- [{lk['title']}]({lk['url']})")
            readme_lines.append("")

        nav_links = []
        if html_parsed["instructions_html"]:
            nav_links.append("[Инструкции по сборке](instructions.md)")
        if components:
            nav_links.append("[Компоненты (BOM)](bom.md)")
        if downloaded_meta or parsed_files:
            nav_links.append("[Файлы и медиа](files.md)")
        if nav_links:
            readme_lines.extend(["**Разделы**: " + " | ".join(nav_links), ""])

        readme_lines.extend(["## Details", "", localize_and_md(desc_html, prefix="./")])

        if html_parsed["gallery_urls"]:
            readme_lines.extend(["", "## Gallery", ""])
            for g_url in html_parsed["gallery_urls"]:
                g_local = url_map.get(g_url)
                if g_local:
                    readme_lines.append(f"![]({g_local})")
            readme_lines.append("")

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

        instr_path = proj_dir / "instructions.md"
        if html_parsed["instructions_html"]:
            instr_md = f"[← К проекту](README.md)\n\n# {proj_name} — Build Instructions\n\n" + localize_and_md(html_parsed["instructions_html"], prefix="./")
            instr_path.write_text(instr_md, encoding="utf-8")
        else:
            instr_path.unlink(missing_ok=True)

        files_md_path = proj_dir / "files.md"
        if downloaded_meta or parsed_files:
            files_lines = [
                "[← К проекту](README.md)",
                "",
                f"# Файлы и медиа — {proj_name}",
                "",
            ]
            if parsed_files:
                files_lines.extend([
                    "## Файлы проекта (раздел Files)",
                    "",
                    "| Файл | Описание | Метаданные | Размер |",
                    "|---|---|---|---|",
                ])
                for fitem in parsed_files:
                    m = downloaded_meta.get(fitem["url"]) if fitem.get("url") else None
                    link = (m["path"] if m["storage"] == "git" else m["release_url"]) if m else fitem.get("url", "")
                    size_str = f"{round(m['size'] / 1024, 1)} KB" if m else "—"
                    desc_cell = fitem["description"].replace("|", "\\|").replace("\n", " ") or "—"
                    meta_cell = fitem["meta"].replace("|", "\\|") or "—"
                    name_cell = f"[{fitem['name']}]({link})" if link else fitem["name"]
                    files_lines.append(f"| {name_cell} | {desc_cell} | {meta_cell} | {size_str} |")
                files_lines.append("")

            file_urls_set = {f["url"] for f in parsed_files if f.get("url")}
            other_media = [m for u, m in downloaded_meta.items() if u not in file_urls_set]
            if other_media:
                files_lines.extend([
                    "## Изображения из описания, галереи и логов",
                    "",
                    "| Файл | Размер | Хранилище |",
                    "|---|---|---|",
                ])
                for m in other_media:
                    link = m["path"] if m["storage"] == "git" else m["release_url"]
                    size_kb = round(m["size"] / 1024, 1)
                    files_lines.append(f"| [{m['name']}]({link}) | {size_kb} KB | `{m['storage']}` |")

            files_md_path.write_text("\n".join(files_lines), encoding="utf-8")
        else:
            files_md_path.unlink(missing_ok=True)

        bom_csv_path = proj_dir / "bom.csv"
        bom_md_path = proj_dir / "bom.md"
        if components:
            dict_rows = [c for c in components if isinstance(c, dict)]
            keys = sorted({k for c in dict_rows for k in c.keys()})
            if keys:
                with bom_csv_path.open("w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(dict_rows)
                bom_lines = ["[← К проекту](README.md)", "", f"# BOM — {proj_name}", "", "| " + " | ".join(keys) + " |", "|" + "|".join(["---"] * len(keys)) + "|"]
                for row in dict_rows:
                    vals = [str(row.get(k, "")).replace("|", "\\|").replace("\n", " ") for k in keys]
                    bom_lines.append("| " + " | ".join(vals) + " |")
                bom_md_path.write_text("\n".join(bom_lines), encoding="utf-8")
        else:
            bom_csv_path.unlink(missing_ok=True)
            bom_md_path.unlink(missing_ok=True)

        manifest["projects"][str(pid)] = {
            "schema_version": SCHEMA_VERSION,
            "name": proj_name,
            "summary": summary_text,
            "cover_path": cover_local,
            "updated": str(proj_data_tmp.get("updated") or ""),
            "slug": proj_slug,
            "files_count": len(parsed_files),
            "assets_count": len(url_map),
            "logs_count": len(logs),
        }
        save_manifest(manifest)

    generate_root_index(manifest, username)
    save_manifest(manifest)
    print(f"[DONE] Backup finished. Total projects in manifest: {len(manifest['projects'])}")


if __name__ == "__main__":
    main()
