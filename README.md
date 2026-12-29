# Find Naval Architect Jobs (Public Edition)

A clean, ocean-themed public job board for naval architects — **India first**, plus **Gulf**, **Europe**, **Far East (incl. Singapore)**, and **Global / Other**.

Curated by **Abdul Manaf M N** · [github.com/bububua-eng](https://github.com/bububua-eng)

## Live Site

**[https://bububua-eng.github.io/naval-architect-job-finder-public/](https://bububua-eng.github.io/naval-architect-job-finder-public/)**

## Features

- **Photorealistic Animated Ocean Hero:** Dawn/dusk ocean horizon with Day mode (glowing sun & crisp sunlit sea ripples) and Night mode (moon rising from below the horizon, snow-like stars drifting upward, silver-blue sea shimmer), plus a realistic red-hull bulk cargo carrier with 4 corrugated hatch covers and 3 deck cranes seated squarely in the waterline.
- **Smooth Transition into Wave Grid:** Long coastal-mist fade and subtle curved wave edge melting seamlessly into a crisp white (or midnight-black dark mode) floating control dock and 3-column Wave Grid.
- **India-First Region Tabs:** `India` (default), `Gulf`, `Europe`, `Far East`, and `Global / Other`.
- **Clean Public Sub-Categories:** `All`, `Newly added`, `Govt / PSU`, **`Unverified`** (listings whose links are bot-blocked or unconfirmed by automated checks — open directly to verify), `Classification Society` (IRClass, DNV, Lloyd's Register, Bureau Veritas properly grouped), `Consultancy`, `Company Sites`, `LinkedIn`, and `Other Boards`.
- **Strict Link Verification Everywhere Else:** Confirmed `404`/`410` dead listings are removed; all non-`Unverified` category tabs show only verified live HTTP-200 listings.
- **Smart Filters:** Metro-grouped city dropdown (*Kochi*, *Mumbai & Navi Mumbai*, *Goa*, *Chennai*, *Bengaluru*, etc.), Experience filter highlighting **2 yrs (focus)** plus Fresher / 3+ / Senior (5+), Field dropdown, Search, and Sort.
- **Clean Card Actions:** Only **Open & apply ↗** and **Copy details** — no accounts, no tracking, no Save/Applied clutter.
- **Automated Daily Updates & Link Checks:**
  - **7:45 AM IST daily** search & verification adds new openings across India, Gulf, Europe, and Far East.
  - **2:00 AM IST daily** GitHub Actions workflow (`verify-prune.yml`) prunes expired deadlines, removes confirmed dead (`404`/`410`) links, and routes bot-blocked links to **`Unverified`**.
  - Optional `ntfy` push notifications via `.github/workflows/notify.yml` (set repository secret `NTFY_TOPIC` to enable).

## Initial Link Audit (29 Dec 2026)

- Audited all 52 original listings from [job-listing-aggregator-for-naval-architects](https://github.com/bububua-eng/job-listing-aggregator-for-naval-architects).
- Removed **12 confirmed dead links** (HTTP `404`/`410`).
- Upgraded **CUSAT** to its official recruitment PDF (`recruit.cusat.ac.in/files/NOTIFICATION_494.pdf`).
- Moved **Indian Register of Shipping (IRClass)** from `Govt / PSU` to `Classification Society`.
- Kept **40 listings**: **`13`** verified direct/official, **`16`** live job boards, and **`11`** placed under **`Unverified`** (bot-blocked/timeout/5xx/DNS).

## Local Preview

```bash
cd site && python3 -m http.server 8000
```
