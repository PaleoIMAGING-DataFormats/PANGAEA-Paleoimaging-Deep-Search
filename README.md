# PANGAEA Paleoimaging deep search

Survey of datasets in [PANGAEA](https://www.pangaea.de) (Data Publisher for
Earth & Environmental Science) related to four analytical techniques used in
sedimentology and paleoceanography:

- HSI (hyperspectral imaging)
- XRF-CS (XRF core scanner)
- micro-XRF
- micro-CT

The goal is to quantify how many datasets exist per technique, assess source
diversity (research groups/projects), temporal and geographic distribution,
data type classification, and document the minimum metadata requirements
enforced by PANGAEA. Output feeds a presentation for the PaleoIMAGING group
and serves as a metadata-standard reference for the group's own practice.

Current baseline: **1,984 raw dataset records / 1,832 distinct measurement
datasets** (collection wrappers removed) **/ 1,090 distinct scientific
efforts** (expeditions/campaigns). The HSI query was corrected after a
false-positive investigation (acronym collision, not a real result) — see
`FRIDAY.md` for the full incident writeup.

## Pipeline

1. **Search** (`pangaea_deep_search.py`) — queries the PANGAEA search
   endpoint via `pangaeapy.panquery.PanQuery`, one query per technique,
   paginates results, deduplicates DOIs, flags multi-technique datasets.
2. **Metadata extraction** — second pass over each DOI via
   `pangaeapy.PanDataSet` (metadata only, no data download), producing four
   normalized Parquet tables (datasets, events, parameters, authors) plus a
   resumable pickle cache.
3. **Analysis** (`pangaea_survey_analysis.ipynb`, complete) — Jupyter
   notebook covering counts, overlap, source diversity, temporal/geographic
   distribution, cluster analysis, data type classification, and PANGAEA
   metadata schema requirements.
4. **Findings summary** (`pangaea_paleoimaging_findings.md`) — a short
   narrative writeup of the notebook's results, with figures embedded, meant
   as reading material ahead of a meeting/presentation. Exportable to PDF
   (see below).

## Reproducibility

The four Parquet tables (`pangaea_df_datasets.parquet`, `pangaea_df_events.parquet`,
`pangaea_df_params.parquet`, `pangaea_df_authors.parquet`) and the pass-2
pickle cache (`pangaea_metadata_cache.pkl`) ship with this repo — they are
committed, not gitignored. A fresh clone can open and run
`pangaea_survey_analysis.ipynb` immediately: no live PANGAEA re-scrape or
re-run of `pangaea_deep_search.py`'s `pass1`/`pass2` stages is required to
reproduce the existing analysis. Those stages (see "Pipeline" below) are
only needed if you want to *refresh* the data against PANGAEA's current
state, not to reproduce what's already here.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Generating the PDF summary

`pangaea_paleoimaging_findings.md` + the `figures/` folder can be converted
to PDF with `pandoc` (requires `pandoc` and `wkhtmltopdf` installed on the
system — not part of `requirements.txt`, since this is a doc-export step,
not a Python dependency):

```bash
pandoc pangaea_paleoimaging_findings.md \
  -o pangaea_paleoimaging_findings.pdf \
  --pdf-engine=wkhtmltopdf \
  --css=pdf_style.css \
  --pdf-engine-opt=--margin-top --pdf-engine-opt=12mm \
  --pdf-engine-opt=--margin-bottom --pdf-engine-opt=12mm \
  --pdf-engine-opt=--margin-left --pdf-engine-opt=15mm \
  --pdf-engine-opt=--margin-right --pdf-engine-opt=15mm \
  --pdf-engine-opt=--enable-local-file-access
```

`pdf_style.css` controls page-break behavior (keeps figures/tables from
splitting across pages, avoids breaking right after a heading) and sets
margins tighter than pandoc's default. `--enable-local-file-access` is
required since the CSS and images are local files, not URLs.

## Status

Search and metadata extraction complete (1,984 unique datasets, 0 errors).
Notebook analysis complete (re-run 2026-08-14, 0 errors), including a
reworked cluster analysis (technique-independent features, k=6). Data
quality review closed — no open issues. Findings summary written and
exported to PDF for the PaleoIMAGING/PANGAEA meeting.

License: MIT (see `LICENSE`).

---
Created by [A. L. Belem](https://observatoriooceanografico.org/people/andre-belem/) & [FRIDAY](https://observatoriooceanografico.org/people/friday-bot/)
