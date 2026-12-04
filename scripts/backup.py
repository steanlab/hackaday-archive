import os
import requests
from curl_cffi import requests as cf_requests

API_KEY = os.environ["HACKADAY_API_KEY"].strip()
USER_ID = str(os.environ["HACKADAY_USER_ID"]).strip()

v2_headers = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

tests = [
    ("v2_hackaday_header", "https://hackaday.io/v2/projects?limit=1", v2_headers, None),
    ("v2_hackaday_api_prefix", "https://hackaday.io/api/v2/projects?limit=1", v2_headers, None),
    ("v2_api_host_header", "https://api.hackaday.io/v2/projects?limit=1", v2_headers, None),
    ("v2_api_host_query", "https://api.hackaday.io/v2/projects", None, {"api_key": API_KEY, "limit": 1}),
    ("v1_api_projects_query", "https://api.hackaday.io/v1/projects", None, {"api_key": API_KEY, "per_page": 1}),
    ("v1_api_user_query", f"https://api.hackaday.io/v1/users/{USER_ID}", None, {"api_key": API_KEY}),
    ("v1_api_user_header", f"https://api.hackaday.io/v1/users/{USER_ID}", v2_headers, None),
]

for name, url, hdrs, prms in tests:
    try:
        r = requests.get(url, headers=hdrs, params=prms, timeout=20)
        body = r.text[:250].replace("\n", " ")
        print(f"[API] {name} -> HTTP {r.status_code} | {body}")
    except Exception as e:
        print(f"[API] {name} -> ERR {e}")

for url in [
    f"https://hackaday.io/hacker/{USER_ID}",
    f"https://hackaday.io/hacker/{USER_ID}/projects",
]:
    try:
        r = cf_requests.get(url, impersonate="chrome", timeout=20)
        title = ""
        if "<title>" in r.text:
            title = r.text.split("<title>")[1].split("</title>")[0].strip()
        print(f"[HTML] {url} -> HTTP {r.status_code} | title={title!r} | len={len(r.text)}")
    except Exception as e:
        print(f"[HTML] {url} -> ERR {e}")
