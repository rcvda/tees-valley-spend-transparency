# Tees Valley Council Spending Over £500 — Searchable Database

A searchable, citable open dataset of local-authority "spending over £500" transparency payments for the five Tees Valley boroughs — Darlington, Hartlepool, Middlesbrough, Redcar & Cleveland and Stockton-on-Tees — served as SQLite and browsed in the browser with [Datasette Lite](https://lite.datasette.io), no server required.

Published by **Redcar & Cleveland Voluntary Development Agency (RCVDA)**.

## Use it

Open the landing page (GitHub Pages) and pick a council. Each database has a `payments` table and full-text search over supplier, service, directorate and category. Redcar & Cleveland, Darlington and Hartlepool are single databases covering their full span; Stockton and Middlesbrough are split — closed administrations as one database each, the current 2023–2027 administration per financial year — to keep each file fast to load.

## What the data is

One row per published payment line, as released by each council under the Open Government Licence. Figures are gross and unaudited — the councils' own transparency figures, not statement-of-accounts totals. The reporting threshold is £500 for all five. See `DATA-MANIFEST.md` for per-council coverage and caveats.

## Rebuild

`bash build.sh` regenerates every database from RCVDA's normalised holdings. Python 3 standard library only — no dependencies.

## Licensing

This repository mixes code and data, each under its own licence:

- **Code** (`build_sqlite.py`, `partition.py`, `build.sh`, the page) — **MIT** (`LICENSE`).
- **Data** (`data/*.db`) — **CC BY 4.0** (`data/LICENSE`).

The data licence is derived from the source, not chosen: the councils publish this transparency data under the **Open Government Licence v3.0**, which is attribution-only and compatible with CC BY 4.0. A more restrictive NonCommercial or ShareAlike term would impose conditions the underlying public records do not carry.

## Citation

Neal, Peter (2026). *Tees Valley Council Spending Over £500 — Searchable Database.* Published by Redcar & Cleveland Voluntary Development Agency (RCVDA). DOI: _pending Zenodo release._

Contains public sector information licensed under the Open Government Licence v3.0.
