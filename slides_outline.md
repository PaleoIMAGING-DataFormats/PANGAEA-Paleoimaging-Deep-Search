# PaleoIMAGING — Slide Outline
## PANGAEA Metadata Survey: HSI, XRF-CS, micro-XRF, micro-CT

Source figures: `figures/` (15 files, 300 dpi PNG, ready to drop into slides)
Source notebook: `pangaea_survey_analysis.ipynb`
Reference doc: `FRIDAY.md` ("Data quality incidents" + "Methodology changes" sections)

---

### Slide 1 — Title

- PANGAEA as a reference repository for HSI / XRF-CS / micro-XRF / micro-CT
  sediment data
- Subtitle: a reproducible survey pipeline (Python, pangaeapy) — motivation
  for a PaleoIMAGING metadata standard
- Authors: [A. L. Belem](https://observatoriooceanografico.org/people/andre-belem/) & [FRIDAY](https://observatoriooceanografico.org/people/friday-bot/)

### Slide 2 — Why this survey

- PaleoIMAGING produces HSI + Avaatech XRF-CS data; question: what does the
  field's reference repository already hold, and what metadata discipline
  does it enforce?
- Three goals: (1) scale of the field in PANGAEA, (2) source/geographic/
  temporal structure, (3) PANGAEA's own minimum-metadata bar as a candidate
  standard for PaleoIMAGING

### Slide 3 — Method (brief, one slide only)

- `pangaeapy.PanQuery` → search endpoint, one query per technique
- `PanDataSet` second pass → structured metadata (no raw data download)
- Four normalized tables: datasets / events / params / authors
- Note: fully scripted, reproducible, cached — not a manual literature review

### Slide 4 — Headline numbers (the corrected baseline)

Three numbers, clearly distinguished — this framing itself is worth a slide,
since the distinction is a finding:

| | |
|---|---|
| **1,984** | raw dataset records returned by the (corrected) search |
| **1,832** | genuinely distinct measurement datasets (collection wrappers removed) |
| **1,090** | distinct scientific efforts (expeditions/campaigns) behind them |

One line: "A dataset *record* in PANGAEA is not the same unit as a
*campaign* — average 1.8 records per campaign, but this varies enormously
by how each program structures submissions (see Slide 9)."

### Slide 5 — A word on data quality (optional but recommended)

This is a legitimate, presentable finding, not just a methods footnote:

- Original search returned 3,255 datasets; HSI alone was 1,463
- Root cause traced: PANGAEA tokenizes hyphenated names — co-author
  "Hsiung, Kan-Hsi" on an IODP Expedition 386 sample (42-author list,
  present on all 1,250 of that expedition's records) matched a
  quoted "HSI" search
- 86.6% of the original HSI hits were this false positive or similar
  acronym collisions (fish "hepatosomatic index," etc.)
- Fixed query recovered 100% of the 93 known genuine HSI datasets, added
  27 real new ones, dropped the 1,250 false positives
- Talking point: PANGAEA's full-text search is powerful but not
  domain-aware — worth knowing before trusting a raw hit count from any
  repository search

### Slide 6 — Dataset counts by technique

Figure: `figures/03_technique_overlap_upset.png` (or equivalent counts bar)

- XRF-CS: 1,633 · HSI: 192 (corrected) · micro-XRF: 99 · micro-CT: 84
- Overlap is exclusively pairwise (24 datasets in 2 techniques), zero in
  3 or 4 — multi-proxy combinations of these techniques are still rare in
  the published record
- 26 of the 192 HSI datasets are flagged out-of-scope (agriculture, forest
  canopy, atmospheric remote sensing) — kept, not deleted, for transparency

### Slide 7 — Temporal distribution

Figure: `figures/05_temporal_distribution.png` (stacked bar, by technique)

- Range 1999–2026; ~6.5% of datasets have no parsable year (reported, not
  imputed)
- Talking point: is this an emerging or consolidated field? Let the chart
  answer per technique

### Slide 8 — Geographic distribution

Figure: `figures/06_geographic_distribution.png` (cartopy map, per technique)

- 14,803 sampling events, virtually complete coordinate coverage
- Talking point: visible technique-specific regional concentrations

### Slide 9 — Who is publishing this data

Figures: top-projects horizontal bar + author×technique stacked bar

- AWI Paleoenvironmental Reconstructions leads (657, 33.1%), IODP/IODC
  second (242, 12.2%) — this flipped from the original contaminated
  reading (IODP had looked dominant before the HSI fix)
- Caveat to state on this slide: `n_projects == 0` (≈19.9% of records) does
  **not** mean unaffiliated or low-effort work — verified: these are
  typically larger, more recent teams (median 6 co-authors, median year
  2023) submitting as a single-publication "bundled" deposit rather than
  under a funded program tag. It's a PANGAEA submission-workflow gap, not
  a research-quality signal.
- `authors[].affiliations` is unreliable in PANGAEA metadata (mostly
  empty) — `projects` and recurring author name are the usable diversity
  signals instead

### Slide 10 — What kind of data is actually there

Figure: data-type classification bar chart (raw / derived / image-binary /
tabular, per technique)

- Overall: 83.4% tabular, 10.9% raw, 2.8% derived, 2.8% image/binary
  (37,952 parameters classified)
- XRF-CS skews more raw/image (19.2% raw, 7.0% image/binary) than HSI
  (8.4% raw, 1.2% image/binary)
- Talking point: the raw hyperspectral cube is essentially never a
  tabulated parameter — it lives as a separate linked file. Relevant
  directly to how PaleoIMAGING should structure its own HSI submissions.

### Slide 11 — Cluster analysis: structural patterns, not just technique

Figure: `figures/09_cluster_profiles.png` (small multiples + composition bars)

- k=6, features standardized, technique NOT used as an input — clusters
  emerge from year / location / project / author / param / event scale
  alone
- Key finding: XRF-CS still separates into its own two clusters
  (geography/institutional program), but the other four clusters mix all
  four techniques — grouped by **institutional scale**, not instrument
- Cluster 3 (n=44, 2.5%): "high event-density / many-sub-samples-per-record"
  — median 92 events/dataset vs. 1 elsewhere. 73% MOSAiC Arctic fieldwork,
  but 27% unrelated (German Wadden Sea, Antarctic/Australian reference
  sites) — grouped by a record-structuring pattern, not geography
- Cluster 4 (n=348, 19.9%): the `n_projects==0` group — see Slide 9 caveat,
  same finding surfaces here independently

### Slide 12 — PANGAEA's minimum metadata bar

Figure: `figures/10_pangaea_metadata_requirements_mandatory_only.png`

- Mandatory across cited wiki.pangaea.de pages: title, authors, license, PI
  (name + email), ≥1 reference, method per data series, citation elements
- Event-level mandatory: label, lat/lon (WGS84), date/time (ISO 8601, UTC)
- Parameter-level mandatory: full name, unit (for numeric parameters)
- Optional/recommended: keywords, `projects`, elevation — worth flagging
  that `projects` proved analytically important (Slide 9) despite being
  optional
- One open inconsistency found in PANGAEA's own documentation, stated as
  such (not resolved by assumption): device/method appears mandatory in
  the general metadata overview but isn't restated on the dedicated Event
  page — full 33-row table in appendix
  (`figures/10_pangaea_metadata_requirements.png`)

### Slide 13 — Implications for PaleoIMAGING

- Adopt PANGAEA's mandatory core (title/authors/license/PI/reference/
  method/citation + event geolocation/time + parameter name+unit) as the
  PaleoIMAGING baseline
- Actively require `projects`/program tagging even though PANGAEA doesn't
  — Slide 9 showed this is the single most useful field for source-diversity
  analysis, and its absence creates a structural artifact
- Decide up front how raw HSI cubes / XRF-CS profile files will be linked
  vs. tabulated (Slide 10 finding) — don't default to "tabular only"
- Consider explicit multi-proxy tagging at submission time — Slide 6 showed
  cross-technique combinations are still rare in the field, an opportunity
  PaleoIMAGING is positioned to fill (HSI+XRF-CS co-registration is core to
  the group's actual workflow)

### Slide 14 — Summary / closing numbers

- 1,984 records / 1,832 distinct datasets / 1,090 campaigns surveyed
- Field is active and growing (post-2020 concentration) but multi-proxy
  combination of these four techniques in a single publication is still
  rare
- Reproducible pipeline (`pangaea_deep_search.py` + notebook) — rerunnable
  as the field grows, extensible to other technique sets

---

## Appendix slides (backup, not in main deck)

- Full 33-row PANGAEA metadata requirements table
  (`figures/10_pangaea_metadata_requirements.png`)
- Full technique-overlap UpSet plot detail
- Data-quality incident detail (HSI query fix mechanics) if asked
- Q2/Q3 dedup methodology detail (collection/member, relations) if asked
  about how 1,984 → 1,832 was derived

---

Created by [A. L. Belem](https://observatoriooceanografico.org/people/andre-belem/) & [FRIDAY](https://observatoriooceanografico.org/people/friday-bot/)
