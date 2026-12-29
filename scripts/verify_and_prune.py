"""Daily link checker and expired-listing pruner for site/jobs.json.

- Removes jobs whose last_date (YYYY-MM-DD) has passed in IST.
- Removes jobs returning confirmed dead HTTP codes (404, 410).
- Places bot-protected, timed-out, 401/403/429/5xx, or unreachable links into "unverified"
  so they stay visible under the Unverified tab without strict link rejection.
- Marks live official domains as "verified" and live third-party boards as "board".
"""
import concurrent.futures
import datetime as dt
import json
import os
import ssl
import urllib.error
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
JOBS_PATH = os.path.join(ROOT, "site", "jobs.json")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

AGGREGATORS = (
    "linkedin.com", "naukri.com", "foundit.in", "indeed.com",
    "freejobalert.com", "freshershome.com", "mysarkarinaukri.com",
    "getmereferred.com", "freehire.me", "energynews.pro",
    "facultyplus.com", "ssbcrack",
)

PROTECTED = ("linkedin.com", "naukri.com", "foundit.in", "indeed.com", "mysarkarinaukri.com")


def is_official(url: str) -> bool:
    u = url.lower()
    return not any(a in u for a in AGGREGATORS)


def is_protected(url: str) -> bool:
    u = url.lower()
    return any(p in u for p in PROTECTED)


def check_url(url: str, ctx):
    if is_protected(url):
        return ("unverified", "bot-protected")
    try:
        req = urllib.request.Request(url, headers=HEADERS, method="GET")
        with urllib.request.urlopen(req, timeout=14, context=ctx) as resp:
            if resp.status in (404, 410):
                return ("dead", f"HTTP {resp.status}")
            if resp.status >= 400:
                return ("unverified", f"HTTP {resp.status}")
            return ("verified" if is_official(url) else "board", "")
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return ("dead", f"HTTP {e.code}")
        if e.code == 405:
            try:
                req = urllib.request.Request(url, headers=HEADERS, method="HEAD")
                with urllib.request.urlopen(req, timeout=14, context=ctx) as resp:
                    return ("verified" if is_official(url) else "board", "")
            except urllib.error.HTTPError as e2:
                return ("dead", f"HTTP {e2.code}") if e2.code in (404, 410) else ("unverified", f"HTTP {e2.code}")
            except Exception as err2:
                return ("unverified", type(err2).__name__)
        return ("unverified", f"HTTP {e.code}")
    except Exception as err:
        return ("unverified", type(err).__name__)


def main():
    today = dt.datetime.now(IST).date().isoformat()
    data = json.load(open(JOBS_PATH, encoding="utf-8"))
    jobs = data.get("jobs", [])

    live = []
    expired_removed = 0
    for j in jobs:
        if j.get("last_date") and j["last_date"] < today:
            expired_removed += 1
        else:
            live.append(j)

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda j: check_url(j.get("url", ""), ctx), live))

    kept = []
    dead_removed = 0
    changed = expired_removed > 0
    for j, (st, reason) in zip(live, results):
        if st == "dead":
            print(f"REMOVED DEAD: {j.get('company')} — {j.get('role')} ({reason})")
            dead_removed += 1
            changed = True
            continue
        if j.get("link_status") != st:
            j["link_status"] = st
            changed = True
        if st == "unverified" and reason:
            j["verify_reason"] = reason
        else:
            j.pop("verify_reason", None)
        j["last_checked"] = today
        kept.append(j)

    if changed:
        data["jobs"] = kept
        data["updated"] = dt.datetime.now(IST).strftime("%-d %b %Y")
        data["audit_summary"] = {
            "checked_on": today,
            "kept_count": len(kept),
            "removed_expired": expired_removed,
            "removed_dead": dead_removed,
            "unverified_count": sum(1 for j in kept if j.get("link_status") == "unverified"),
        }
        with open(JOBS_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"done: kept={len(kept)}, expired_removed={expired_removed}, dead_removed={dead_removed}, unverified={sum(1 for j in kept if j.get('link_status')=='unverified')}, changed={changed}")


if __name__ == "__main__":
    main()
