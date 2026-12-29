# Daily job search (Find Naval Architect Jobs — Public)

Goal: find open marine-field jobs for naval architecture graduates — **India first**, plus **Gulf**, **Europe**, and **Far East** (incl. Singapore) — focusing mainly on **2–3 years experience** while also capturing fresher, 3+, and senior openings. Verify every link before adding.

## Steps

1. Read `site/jobs.json` to see existing listings and URLs.
2. Search the web for open roles not already listed:
   - **India (priority):** Cochin Shipyard, Mazagon Dock, GRSE, Goa Shipyard, Hindustan Shipyard, Indian Navy, DRDO, IIT/CUSAT/IMU, L&T Shipbuilding, IRClass, DNV, ABS, Lloyd's Register, Bureau Veritas, Vedam, Buoyancy, Navalt, ExxonMobil Bengaluru, Cyient, Conceptia, Admaren, LinkedIn India, Naukri (snippets only).
   - **Gulf:** UAE / Abu Dhabi / Dubai / Saudi / Qatar / Oman naval architect, marine surveyor, technical superintendent, offshore installation.
   - **Europe:** UK, Netherlands, Norway, Germany, Greece, France naval architect, hydrodynamics, class surveyor, ship design.
   - **Far East:** Singapore, Japan, South Korea, Malaysia naval architect, marine surveyor, offshore structural.
3. Quality & link checks:
   - **Always prefer direct official company / PSU / class society URLs** over third-party aggregators.
   - Drop dead (HTTP 404/410) or expired listings (`last_date` passed).
   - Classify **IRClass**, DNV, ABS, LR, BV, ClassNK, RINA strictly as **`Classification Society`** (never `Govt / PSU`).
   - Tag experience buckets: `fresher` (0–1 yr), `2yr` (focus: 2–3 yrs), `3plus` (3+ yrs), `senior` (5+ yrs), or `any`.
4. Merge via `python3 scripts/merge_jobs.py /tmp/new-jobs.json --summary /tmp/new-jobs.md`.
5. Run `python3 scripts/verify_and_prune.py` to prune any dead/expired entries.
6. If `site/jobs.json` changed, commit and push to `main` so GitHub Pages redeploys automatically.
