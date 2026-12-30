---
dataset: Tees Valley Council Spending Over £500 — Searchable Database
domain: local government finance / transparency
source: Darlington, Hartlepool, Middlesbrough, Redcar & Cleveland and Stockton-on-Tees Borough Councils (published transparency releases)
source_url: each council's published "spending over £500" transparency pages
release: coverage to FY2026-27 (see per-council spans below)
licence: CC BY 4.0 (derived from Open Government Licence v3.0 source)
acquired: 2026 (compiled from the normalised holdings in Data/Local Authorities)
held: full normalised payment lines per council, as published
used_by: tees-valley-spend-transparency (this repo); Azure-hosted combined view (planned)
re_download_route: rebuild via build.sh from Data/Local Authorities normalised CSVs
sensitivity: none — public transparency data
---

# Contents

One SQLite database per council per four-year electoral term — `<council>-<startYear>-<endYear>.db` (e.g. `rcbc-2019-2023.db`). Terms run on the all-out election cycle: 2007–2011, 2011–2015, 2015–2019, 2019–2023, 2023–2027 (the current term, next all-out May 2027). Each database has a `payments` table and an FTS5 search index. 15 databases, all under 100MB.

| Council | Lines | Total (as published, gross) | Coverage | Term databases |
| --- | --- | --- | --- | --- |
| Redcar & Cleveland | 254,292 | £2.38bn (+ −£28m credit notes, separate stream) | 2016–2026 | 2015–2019, 2019–2023, 2023–2027 |
| Darlington | 178,039 | £1.27bn | 2017–2026 | 2015–2019, 2019–2023, 2023–2027 |
| Hartlepool | 104,977 | £0.70bn | 2022–2026 | 2019–2023, 2023–2027 |
| Stockton-on-Tees | 664,780 | £1.25bn | 2020–2026 | 2019–2023, 2023–2027 |
| Middlesbrough | 712,317 | £3.59bn | 2010–2026 | 2007–2011, 2011–2015, 2015–2019, 2019–2023, 2023–2027 |

## Caveats (as published)

- Figures are gross and unaudited — the councils' own published transparency figures, not statement-of-accounts totals.
- Reporting threshold is £500 for all five councils.
- Coverage differs by council. A council's earliest term database holds only the years it has published (e.g. Darlington's 2015–2019 holds 2017–2019; Middlesbrough's 2007–2011 holds 2010–2011) — the file is named for the electoral term, not the span of data in it.
- Redcar & Cleveland credit notes (−£28m) are held as a separate `stream` value, excluded from spend.
- **Hartlepool elects by thirds, not all-out.** Its term databases use the same all-out-cycle boundaries for consistency across the set; they are a period grouping, not a change of administration.
- Darlington includes a small number of forward/back-dated payment rows (e.g. one dated July 2027) present in the council's own source; kept as published, filed under the financial year of their source file.
- The current 2023–2027 term fills until the May 2027 all-out election. Stockton's 2023–2027 database (~86MB) will approach GitHub's 100MB file limit as FY2026-27 completes; it will be split or moved then.

## Rebuild

`bash build.sh` regenerates every database from the normalised holdings in `Data/Local Authorities`. Python 3 standard library only — no dependencies.
