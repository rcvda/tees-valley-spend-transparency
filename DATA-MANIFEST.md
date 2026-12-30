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

Every council is split by political administration: each closed four-year term is one database, and the current 2023–2027 term is split per financial year until the May 2027 all-out election closes it. Each database has a `payments` table and an FTS5 search index. 29 databases, all under 100MB.

| Council | Lines | Total (as published, gross) | Coverage | Databases |
| --- | --- | --- | --- | --- |
| Redcar & Cleveland | 254,292 | £2.38bn (+ −£28m credit notes, separate stream) | 2016–2026 | 2 closed terms + 4 current-term years |
| Darlington | 178,039 | £1.27bn | 2017–2026 | 2 closed terms + 4 current-term years |
| Hartlepool | 104,977 | £0.70bn | 2022–2026 | 1 closed term + 4 current-term years |
| Stockton-on-Tees | 664,780 | £1.25bn | 2020–2026 | 1 closed term + 4 current-term years |
| Middlesbrough | 712,317 | £3.59bn | 2010–2026 | 4 closed terms + 3 current-term years |

## Caveats (as published)

- Figures are gross and unaudited — the councils' own published transparency figures, not statement-of-accounts totals.
- Reporting threshold is £500 for all five councils.
- Coverage differs by council (compare like-for-like years, not lifetime totals).
- Redcar & Cleveland credit notes (−£28m) are held as a separate `stream` value, excluded from spend.
- **Hartlepool elects by thirds, not all-out.** Its four-year groupings are a consistent *period* grouping to match the other councils, not a change of administration; the boundaries are the all-out-cycle years (2019, 2023, 2027) used across the set.
- Darlington includes a small number of forward/back-dated payment rows (e.g. one dated July 2027) present in the council's own source; kept as published, filed under the financial year of their source file.
- Administration boundaries use the all-out election years 2007 / 2011 / 2015 / 2019 / 2023, next all-out May 2027.

## Rebuild

`bash build.sh` regenerates every database from the normalised holdings in `Data/Local Authorities`. Python 3 standard library only — no dependencies.
