"""Merge newly found jobs into site/jobs.json with normalized regions, metros, categories & link status.

Usage:
    python3 scripts/merge_jobs.py NEW_JOBS.json [--summary new-jobs.md]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
JOBS = os.path.join(ROOT, "site", "jobs.json")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SOURCES = {"Govt / PSU", "LinkedIn", "Naukri", "Company site", "Other boards"}
BOARD_URL = "https://bububua-eng.github.io/naval-architect-job-finder-public/"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s or "").lower()).strip()


def make_id(job):
    base = re.sub(r"[^a-z0-9]+", "-", f"{job['company']} {job['role']}".lower())[:60].strip("-")
    digest = hashlib.md5((job["url"] + job["role"]).encode()).hexdigest()[:5]
    return f"{base}-{digest}"


def detect_region(loc):
    s = (loc or "").lower()
    if any(k in s for k in ["abu dhabi", "dubai", "uae", "emirates", "saudi", "qatar", "doha", "oman", "muscat", "bahrain", "kuwait", "sharjah", "dammam", "jeddah", "gulf"]):
        return "Gulf"
    if any(k in s for k in ["singapore", "japan", "tokyo", "osaka", "korea", "busan", "ulsan", "china", "shanghai", "hong kong", "taiwan", "malaysia", "vietnam", "indonesia", "far east"]):
        return "Far East"
    if any(k in s for k in ["uk", "united kingdom", "london", "glasgow", "aberdeen", "netherlands", "rotterdam", "delft", "norway", "oslo", "bergen", "germany", "hamburg", "france", "paris", "italy", "finland", "sweden", "denmark", "greece", "spain", "europe", "poland"]):
        return "Europe"
    if any(k in s for k in ["india", "kochi", "ernakulam", "kerala", "mumbai", "navi mumbai", "maharashtra", "goa", "panaji", "vasco", "chennai", "tamil nadu", "bengaluru", "bangalore", "karnataka", "visakhapatnam", "vizag", "andhra", "kolkata", "west bengal", "kharagpur", "new delhi", "delhi", "gurugram", "pune", "bhilai", "raipur", "hyderabad", "gujarat", "kandla", "cochin"]):
        return "India"
    return "Global / Other"


def detect_city_group(loc):
    s = (loc or "").lower()
    for keys, label in [
        (("abu dhabi",), "Abu Dhabi"), (("dubai",), "Dubai"), (("singapore",), "Singapore"),
        (("kochi", "ernakulam", "cochin"), "Kochi"), (("mumbai",), "Mumbai & Navi Mumbai"),
        (("goa", "panaji", "vasco"), "Goa"), (("chennai",), "Chennai"),
        (("bengaluru", "bangalore"), "Bengaluru"), (("visakhapatnam", "vizag"), "Visakhapatnam"),
        (("kolkata",), "Kolkata"), (("kharagpur",), "Kharagpur"), (("delhi",), "New Delhi"),
        (("bhilai", "raipur"), "Bhilai / Raipur"), (("all india",), "All India"),
        (("rotterdam",), "Rotterdam"), (("london",), "London"), (("hamburg",), "Hamburg"),
        (("oslo",), "Oslo"), (("glasgow",), "Glasgow"), (("aberdeen",), "Aberdeen"),
    ]:
        if any(k in s for k in keys):
            return label
    if not s.strip() or "not stated" in s:
        return "Unspecified"
    return str(loc).split(",")[0].strip()


def detect_type_bucket(j):
    co = (j.get("company") or "").lower()
    ct = (j.get("company_type") or "").lower()
    src = (j.get("source") or "").lower()
    if "classification" in ct or any(k in co for k in ["irclass", "indian register of shipping", "dnv", "lloyd's register", "bureau veritas", "american bureau", "classnk", "rina"]):
        return "Classification Society"
    if j.get("category") == "govt" or src == "govt / psu":
        return "Govt / PSU"
    if "consult" in ct or "consult" in co:
        return "Consultancy"
    if "linkedin" in src or "linkedin.com" in (j.get("url") or "").lower():
        return "LinkedIn"
    if "company" in src:
        return "Company Sites"
    return "Other Boards"


def detect_exp_bucket(exp):
    s = (exp or "").lower()
    if not s or any(k in s for k in ("not stated", "not specified", "not confirmed")):
        return "any"
    if any(k in s for k in ("fresher", "trainee", "apprentice", "0–1", "0-1", "junior")) and not re.search(r"\b[3-9]\b", s):
        return "2yr" if re.search(r"\b2\b", s) else "fresher"
    nums = [int(x) for x in re.findall(r"\d+", s)]
    if not nums:
        return "any"
    lo, hi = min(nums), max(nums)
    if lo >= 5:
        return "senior"
    if lo <= 2 <= hi or lo == 2:
        return "2yr"
    if lo >= 3 or hi >= 4:
        return "3plus"
    if hi <= 1:
        return "fresher"
    return "2yr"


def clean(job, today):
    out = {k: job[k] for k in job if job[k] not in (None, "")}
    for key in ("role", "company", "url"):
        if not str(out.get(key, "")).strip():
            raise ValueError(f"missing {key}")
    if not str(out["url"]).startswith("https://"):
        raise ValueError("url must start with https://")

    tb = out.get("type_bucket") or detect_type_bucket(out)
    out["type_bucket"] = tb
    out["category"] = "govt" if tb == "Govt / PSU" else "private"
    if tb == "Govt / PSU":
        out["source"] = "Govt / PSU"
    elif out.get("source") not in SOURCES:
        out["source"] = "Other boards"

    out["region"] = out.get("region") or detect_region(out.get("location", ""))
    out["city_group"] = out.get("city_group") or detect_city_group(out.get("location", ""))
    out["exp_bucket"] = out.get("exp_bucket") or detect_exp_bucket(out.get("exp_asked", ""))
    out["link_status"] = out.get("link_status") or "board"
    out["last_checked"] = today

    for key in ("posted_date", "last_date"):
        if key in out and not DATE.match(str(out[key])):
            del out[key]
    out["alternates"] = [u for u in out.get("alternates", []) if str(u).startswith("https://")]
    if not out["alternates"]:
        out.pop("alternates", None)
    out["verified"] = bool(out.get("verified", False))
    out["added"] = today
    out["id"] = make_id(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("new_jobs")
    ap.add_argument("--summary")
    args = ap.parse_args()

    today = dt.datetime.now(IST).date().isoformat()
    data = json.load(open(JOBS, encoding="utf-8"))
    jobs = data["jobs"]
    incoming = json.load(open(args.new_jobs, encoding="utf-8"))
    if isinstance(incoming, dict):
        incoming = incoming.get("jobs", [])

    before = len(jobs)
    jobs = [j for j in jobs if not (j.get("last_date") and j["last_date"] < today)]
    removed = before - len(jobs)

    urls = {j["url"] for j in jobs}
    pairs = {(norm(j["company"]), norm(j["role"])) for j in jobs}
    added = []
    for raw in incoming:
        try:
            job = clean(raw, today)
        except ValueError as err:
            print(f"skipped ({err}): {raw.get('role')} / {raw.get('company')}", file=sys.stderr)
            continue
        pair = (norm(job["company"]), norm(job["role"]))
        if job["url"] in urls or pair in pairs:
            continue
        if job.get("last_date") and job["last_date"] < today:
            continue
        urls.add(job["url"])
        pairs.add(pair)
        added.append(job)

    data["jobs"] = added + jobs
    data["updated"] = dt.datetime.now(IST).strftime("%-d %b %Y")
    with open(JOBS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    if args.summary:
        lines = [f"{len(added)} new marine job(s) found on {today}.", ""]
        for j in added:
            bits = [j.get("region"), j.get("city_group"), j.get("exp_asked"), f"last date {j['last_date']}" if j.get("last_date") else ""]
            lines.append(f"- **{j['role']}** at {j['company']} ({', '.join(b for b in bits if b)}) — [open]({j['url']})")
        lines += ["", f"Job board: {BOARD_URL}"]
        open(args.summary, "w", encoding="utf-8").write("\n".join(lines) + "\n")

    print(f"added {len(added)}, removed {removed} expired, total {len(data['jobs'])}")


if __name__ == "__main__":
    main()
