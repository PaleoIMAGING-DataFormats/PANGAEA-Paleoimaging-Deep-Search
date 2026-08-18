# FRIDAY.md — pangaea_deep_search

Persistent project context. Read before any work session.

FRIDAY is the umbrella name for the AI/ML/DL toolchain used across this
project's work — Claude, Copilot, ChatGPT, Continue, local Ollama, and other
platforms. This file is platform-agnostic: any assistant working on this
project should treat it as ground truth for context and conventions.

## Project

Survey of datasets in PANGAEA (Data Publisher for Earth & Environmental
Science, www.pangaea.de) related to four analytical techniques used in
sedimentology/paleoceanography:

- HSI (hyperspectral imaging)
- XRF-CS (XRF core scanner)
- micro-XRF
- micro-CT

Final goal: presentation for the PaleoIMAGING group, covering how many
datasets exist per technique, source diversity, temporal and geographic
distribution, data type classification, and the minimum metadata
requirements enforced by PANGAEA (reference for the metadata standard the
PaleoIMAGING group should adopt).

## Scope corrections

### 2026-08-18 — Project reframed from LAM+ to PaleoIMAGING context

**Trigger**: user clarified they are participating in this survey as a
PaleoIMAGING group member, not on behalf of LAM+. Every "LAM+" mention in
the project's own framing was an incorrect assumption baked in earlier,
never a decision made explicitly with the user.

**Fix**: removed every "LAM+" mention from the project's own documents —
`FRIDAY.md`, `README.md`, `pangaea_paleoimaging_findings.md`,
`slides_outline.md`, and the notebook's markdown cells
(`pangaea_survey_analysis.ipynb`) — 17 occurrences across the 5 files.
Not a blanket find-and-replace: each sentence was reread and reworded to
fit its own context with PaleoIMAGING as the group/framing instead (e.g.
"reference for the standard we should adopt at LAM+" → "reference for the
metadata standard the PaleoIMAGING group should adopt"; "Implications for
LAM+" → "Implications for PaleoIMAGING").

**Not touched**: any computed statistic, baseline number, or analysis
result — this was a framing/scope correction only, not new analysis.
Notebook re-executed end to end via `jupyter nbconvert --execute` after
the edits, 0 errors.

## Current baseline (as of 2026-08-14)

**1,984** raw dataset records → **1,832** distinct measurement datasets
(collection wrappers removed) → **1,090** distinct scientific efforts
(expeditions/campaigns). Cluster analysis: **k=6**, technique-independent
features. **26** HSI records flagged (not excluded) as outside
sedimentology/paleoceanography scope. Data quality review closed, no open
items. See "Data quality incidents" and "Methodology changes" below for
full detail.

## Current state

- `pangaea_deep_search.py`: searches datasets via `pangaeapy.panquery.PanQuery`
  (endpoint `www.pangaea.de/advanced/search.php`), one query per technique
  with OR synonyms, paginates results, saves CSV with DOI, score, type
  (member/collection), and matched techniques per DOI (multi-proxy).
- `pangaea_survey_analysis.ipynb`: **complete, re-executed start to finish
  with 0 errors against the corrected ~1,984-dataset baseline (2026-08-13,
  after the HSI query fix — see "Data quality incidents" below).** All
  markdown narrative cells (interpretation text, Section 11 final summary)
  were rewritten by hand to match the fresh code-cell outputs — `nbconvert
  --execute` only re-runs code cells, it does not touch markdown, so this
  step is not optional after any baseline change. Covers all 7 notebook
  objectives across 11 sections. See "Notebook results (corrected)" below.
- `requirements.txt`: pangaeapy, pandas (`>=2.0,<3.0` — pinned, see "Known
  issues" below), requests, matplotlib, seaborn, tqdm, pyarrow, cartopy,
  upsetplot, scikit-learn, scipy, jupyter.
- `.venv` configured (Ubuntu, `python3 -m venv`).
- `.gitignore` in place (ignores `.venv`, `__pycache__`, result CSVs, etc.).
- `figures/`: every figure the notebook renders inline is also saved here as
  a 300 dpi PNG (plus the Section 10 metadata table as CSV + PNG, in both
  a full 33-row reference/appendix version and a mandatory-fields-only
  headline-slide version — same source data, filtered, no re-research),
  regenerated on each full notebook run — safe to delete and rebuild,
  never hand-edited, and (unlike the raw CSV outputs) versioned, not
  gitignored.

### Pass 1 results — CORRECTED (real run, 2026-08-13, post HSI-query fix)

| Technique | totalcount |
|---|---|
| HSI | 192 |
| XRF-CS | 1,633 |
| micro-XRF | 99 |
| micro-CT | 84 |
| Raw sum | 2,008 |
| Unique after dedup | **1,984** (24 appear in ≥2 techniques) |
| type=collection | 193 |

No technique hit the `max_records=2000` pagination cap — totalcount is exact,
not truncated. See "Data quality incidents" below for why HSI dropped from
1,463 to 192 — this is the corrected number, not a regression.

<details>
<summary>Superseded pass-1 table (pre-fix, contaminated — kept for history only, do not cite)</summary>

| Technique | totalcount |
|---|---|
| HSI | 1,463 |
| XRF-CS | 1,633 |
| micro-XRF | 99 |
| micro-CT | 84 |
| Raw sum | 3,279 |
| Unique after dedup | 3,255 (24 appear in ≥2 techniques) |
| type=collection | 200 (6%) |

</details>

### Pass 2 results (metadata extraction via PanDataSet, confirmed, real run)

Used `PanDataSet(doi, include_data=False)` — metadata XML only, no full data
matrix download. Checkpointed pickle cache, retryable. Numbers below are
post-fix (corrected 1,984-dataset baseline, regenerated 2026-08-13); the
cache itself still holds the 1,298 superseded HSI DOIs too (additive, never
pruned) but `consolidate` now filters output to only DOIs in the current
pass-1 CSV (fixed the same day — see "Data quality incidents").

| File | Rows | Content |
|---|---|---|
| `pangaea_df_datasets.parquet` | 1,984 | 1 row/DOI |
| `pangaea_df_events.parquet` | 8,377 | exploded events |
| `pangaea_df_params.parquet` | 19,890 | exploded parameters |
| `pangaea_df_authors.parquet` | 10,013 | exploded authors (with ORCID) |
| `pangaea_metadata_cache.pkl` | 3,282 entries (1,984 current + 1,298 superseded), 12+ MB | raw cache, resumable, additive |

Sanity checks on `df_datasets` (corrected baseline) — status: 1,984/1,984
`ok`, no `error`/`deleted`/`no_metadata`. `year` NaN re-checked and
confirmed: **208/1,984 (10.5%)** — left as-is, not imputed (also reported
directly by the notebook, Section 5, `n_missing_year`, which computes this
from `df_datasets` fresh on every run rather than hardcoding it). Full
re-check of the remaining sanity checks (n_events==0, n_params==0,
n_projects>0 etc.) still pending against this corrected baseline — do not
reuse the old percentages below, they were computed on the contaminated
set.

<details>
<summary>Superseded pass-2 sanity checks (pre-fix, contaminated — kept for history only, do not cite)</summary>

- 200 collections / 3,055 members — matches pass 1.
- `title`: 0 NaN (every DOI resolved basic metadata, even restricted/
  moratorium datasets — only the data table is blocked, not the metadata).
- `year`: 212 NaN (~6.5%) — left as-is, not imputed.
- `n_events==0`: 164 datasets (mostly collections; ~36 members also lack
  georeferenced events).
- `n_params==0`: 820 (includes the 200 collections + members whose data is
  only a supplementary file/link, no table).
- `n_projects>0`: 2,803/3,255 (86%) — confirms `projects` is a much more
  useful "source/group" proxy than `authors.affiliations`.
- Year range: 1999–2026, plausible.
- No status other than `ok` — no DOI fell into `error`, `deleted`, or
  `no_metadata`.

</details>

### Key findings during extraction (do not re-derive, already established)

- `authors[].affiliations`: mostly empty even when populated in the XML — the
  library only extracts numeric affiliation IDs, doesn't resolve institution
  names, and in practice comes back empty for the large majority of authors.
  **Do not use this field for source-diversity analysis.**
- `projects` (list of `PanProject(label, name, URI)`) is the reliable proxy
  for research group / funding program diversity — populated in 86% of
  datasets.
- `params` for HSI datasets typically contain only 2-3 tabular parameters
  (e.g. Depth, Age, a derived spectral index like RABD) — the raw
  hyperspectral cube is generally NOT in the tabular params, it's a separate
  supplementary file/link. **Raw vs. derived vs. image vs. tabular
  classification requires a heuristic over param name/type/unit — there is
  no ready-made "data type" field in PANGAEA.** Heuristic to be defined
  explicitly (as commented code) when this analysis step is implemented, not
  invented silently.
- `PanDataSet` has no `.error` attribute like `PanQuery` — failures
  (moratorium, deleted, network) must be caught with try/except per DOI.

## Data quality incidents

### 2026-08-13 — HSI query false positives (Kan-Hsi/Tien-Hsi acronym collision)

**Trigger**: user review of the 3,255-dataset baseline flagged the 45.8%
IODP/IODC share as suspiciously high and asked for a splitting/duplication
audit, run as four questions (Q1–Q4): **Q1** — is PANGAEA splitting IODP/
ODP expeditions into many per-site/per-hole records? Yes, and tracing that
splitting ratio (an implausible ~83 datasets/site) back to its source is
what surfaced this entry's root-cause finding, below. **Q2** — how much do
PANGAEA's "collection" wrapper records double-count their own listed
members within the corpus? **Q3** — do `supplement_to`/`relations` links
between datasets hide further duplication beyond the collection/member
structure? **Q4**, a sanity check — collapsing IODP/ODP/DSDP expedition
numbers and non-IODP campaign tokens, how many distinct real-world
scientific efforts (as opposed to database rows) does the corpus actually
represent? (Full Q2/Q3/Q4 numbers, re-run against the corrected baseline
this fix produced, are below.)

**Root cause**: `QUERIES["HSI"]` was `'"hyperspectral imaging" OR "HSI"'`.
The bare `"HSI"` term is matched by PANGAEA's search backend as a token, not
a whole-word/whole-field match. It collided with:
- **Hyphenated author names, tokenized on `-`**: co-author "Hsiung, Kan-Hsi"
  → tokens `Kan` + `Hsi`, matched by `"HSI"` case-insensitively. This one
  name, present in the 42-author list of every IODP Expedition 386 (Japan
  Trench Paleoseismology) dataset, caused **1,250 false-positive matches**
  — boilerplate per-hole/per-measurement-type records (shear strength,
  X-ray CT, MAD, foraminifera counts, etc.) with zero actual HSI content.
  Same mechanism, different name ("Fang, Tien-Hsi"): **7 more**.
- **Unrelated domain acronyms reusing "HSI"**: hepatosomatic index (fish
  biology), hydrologic service index — **~5 datasets**.
- **Substring collision**: "Hudson Strait Ice Stream (HSIS)" — **1 dataset**.
- Total: **~1,267 of 1,463 HSI-tagged datasets (86.6%) were false
  positives**, none of it visible in the truncated search-result HTML users
  would actually see (author list shown as "Strasser, M; Ikehara, K;
  Everest, JD et al.").

**Fix**: replaced the bare `"HSI"` OR-term with an explicit list of
"hyperspectral \<noun\>" phrases, tuned against the 93 previously-confirmed
genuine HSI datasets in the corpus (100% recall retained, 0 known false
positives survive):
```
"hyperspectral data" OR "hyperspectral image" OR "hyperspectral imaging"
OR "hyperspectral sensor" OR "hyperspectral core" OR "hyperspectral camera"
```
A naive first attempt — just `'"hyperspectral"'` as a single bare word —
was tested and rejected: it killed the acronym-collision false positives
too, but introduced a *different* large low-relevance tail (1,435 newly
matched datasets, 94% scoring under 20 vs. 30-140+ for genuine hits),
apparently a stemming/compound-tokenization artifact of the backend for
single-term queries with no OR alternatives. The explicit phrase list
avoids that failure mode.

**Old vs. corrected count**:

| | HSI (old) | HSI (corrected) | Whole survey (old) | Whole survey (corrected) |
|---|---|---|---|---|
| Total | 1,463 | **192** | 3,255 | **1,984** |
| IODP/ODP/DSDP-linked | ~1,609 (mostly Exp. 386 false positives) | 55 (all genuine, Expedition 389 "Hawaiian Drowned Reefs") | — | — |
| Collections | — | 24/192 (12.5%, above corpus-wide 6%) | 200 (6%) | 193 |

The corrected HSI/IODP subset's site-splitting ratio also normalizes:
55 datasets / 15 sites = 3.7/site, vs. the ~83/site the false-positive
Expedition 386 cluster alone was producing — confirming the extreme
splitting ratio in the original Q1 finding was mostly a false-positive
artifact, not a real PANGAEA data-structuring pattern. (The general
IODP/ODP splitting-by-hole phenomenon documented in Q1 is still real for
XRF-CS/micro-XRF/micro-CT, which this fix did not touch — don't conflate
"the HSI number was wrong" with "IODP splitting isn't real.")

**Residual caveat, not fixed, flagged for a future decision**: of the 27
brand-new datasets the corrected query picked up (recall gains the old,
overly-narrow bare-"HSI" term had been missing), several are outside the
survey's sedimentology/paleoceanography scope — airborne/UAV hyperspectral
surveys (Kilimanjaro forest, an agricultural test site in Germany), Great
Barrier Reef atmospheric composition, sea-ice radiometer casts. This is not
the acronym bug — "hyperspectral imaging" is a genuinely cross-domain term
(remote sensing, agriculture, ecology) in a way "XRF core scanner" or
"Avaatech" never are, so no query-string edit alone fully solves it.
Deliberately not further hand-tuned (risk of overfitting to a handful of
eyeballed examples) — if this matters for the presentation, revisit with a
proper scope-relevance pass over the 192, not another query-string patch.

**Also fixed alongside this**: `run_consolidate()` in
`pangaea_deep_search.py` iterated over the *entire* pickle cache rather
than filtering to DOIs in the current pass-1 CSV. Cache is additive/never
pruned (by design, for resumability), so after any query tightening that
drops DOIs, consolidate was leaking stale, no-longer-matched DOIs into the
parquet output with a blank `techniques_found`. Fixed to skip cached DOIs
not present in the current pass-1 CSV (logs how many it skips).

**Q2/Q3/Q4 re-run against the corrected 1,984 baseline (2026-08-13, same
day, same methodology as the original investigation — see below for what
changed vs. what didn't)**:

- **Q2 — collection/member double-counting**: 193 collections in the
  1,984 set (was 200/3,255) reference **2,961** distinct member DOIs
  (was 2,990). Of those, **426** are also independently present as their
  own row in the current 1,984 set (was 432/3,255), and **152** of the
  193 collections have ≥1 such member (was 158/200). In absolute terms
  the double-count is essentially unchanged — the HSI fix didn't touch
  this mechanism — but as a *share* of the (much smaller) corrected
  corpus it roughly doubled: **426/1,984 = 21.5%**, vs. 432/3,255 = 13.3%
  before. This is arithmetic, not a new finding: removing ~1,271 mostly
  non-collection false-positive rows while leaving the collection
  structure intact necessarily concentrates its relative share. HSI's own
  collection proportion is unchanged at 24/192 = 12.5% (still above the
  corpus-wide 9.7%, was 6% pre-fix) — confirmed by direct count on the
  regenerated `pangaea_df_datasets.parquet`, not re-derived.
- **Q3 — `supplement_to`/`relations`**: fresh live sample, same
  methodology (seed=42, n=250, ~12.6% of the corrected 1,984 pool — not
  the old 250-sample, since ~1,298 of those DOIs no longer exist in this
  corpus). Found **5/250 (2.0%)** datasets with a dataset-to-dataset
  `relations`/`supplement_to` link whose target resolves to a DOI inside
  the current 1,984 set (up from 0/250 in the original run — expected,
  same arithmetic-concentration effect as Q2). **Manually inspected all
  5 by title/content, and none are duplicates**: e.g. "Titanium counts and
  age..." (`Source`→) "X-ray fluorescence analysis..." (derived vs. raw,
  different content); "XRF data from Tenaghi Philippon" ↔ "Pollen data
  from Tenaghi Philippon" (different proxies, same site); "Hyperspectral
  camera raw data (PS149)" ↔ the melt-pond-specific subset of the same
  cruise. These are PANGAEA's normal companion-dataset linking pattern
  (distinct-but-related records), not accidental duplication — the
  **"≤1.2% within-set overlap, negligible" conclusion is confirmed, and
  strengthened**: even the small positive hits found here are not
  duplicates on manual inspection, so Q3 contributes **0** to any
  dedup count.
- **Q4 sanity check — distinct scientific efforts**: re-run with the same
  method (IODP/ODP/DSDP expedition-number parsing from event labels;
  campaign-token parsing for everything else) directly against the
  regenerated `pangaea_df_events.parquet` (already scoped to 1,984).
  IODP/ODP/DSDP-linked datasets: **359 (18.1%)** across **38 expeditions**
  (was a false 1,609/49.4% across "39", almost entirely one false-positive
  expedition). Non-IODP: 60 distinct campaign tokens covering 633
  datasets, 859 with events but unparseable campaign, 133 with no events.
  **Total distinct scientific efforts: 1,090** (down from the old ~1,283,
  which was inflated by Expedition 386's fake splitting — that number is
  now confirmed wrong and superseded, as expected). **1,984 dataset
  records / 1,090 efforts ≈ 1.8 records per effort** — much flatter than
  the old ~2.5 ratio, since the extreme 83:1 Expedition-386 outlier that
  dragged the old average up is gone.

**One clean updated view, as requested** — total 1,984, minus what Q2/Q3
dedup would remove:
- Q3 removes **0** (no genuine duplicates found).
- Q2 removes **426** if you keep each collection as the unit-of-record and
  drop its independently-listed members → **1,984 − 426 = 1,558**; or
  removes **152** if you keep the finer-grained member records (the ones
  actually carrying technique-specific measurements) and drop the
  collection wrapper row instead → **1,984 − 152 = 1,832**. Which
  convention to use is a presentation-framing choice, not a data
  question — deliberately not picked here, left for the "how to present
  this" conversation.
- So: **genuinely distinct dataset records ≈ 1,558–1,832** (Q2-dependent),
  separate from the **1,090 campaign-level estimate** (Q4) — the two
  numbers answer different questions ("how many database rows, after
  removing structural duplication" vs. "how many real-world expeditions/
  cruises/campaigns") and should not be confused for each other.

### 2026-08-14 — Q2 convention decided; three-number framing implemented

**Decision**: drop the collection wrapper, keep the members (they carry
the actual measurements) → **1,832** is the "genuinely distinct
measurement datasets" figure, not 1,558.

**Implementation caveat found while wiring this up (flagged, not silently
resolved)**: naively reusing `is_collection` (or an alias of it) as the
drop-filter reproduces **1,791**, not 1,832 — a straight `~is_collection`
filter drops all 193 collection rows unconditionally. That overshoots: 41
of the 193 collections have **zero** members independently present in the
1,984-row corpus (their listed members were never themselves matched by
the technique search), so for those 41 the collection row is the *only*
representation of that content here — dropping them is data loss, not
dedup. Only the **152** collections that do have ≥1 member independently
present are safe to drop without losing content; `1,984 − 152 = 1,832`,
matching the number this file already committed to on 2026-08-13.

**Fixed in `pangaea_deep_search.py`'s `run_consolidate()`**: added three
columns to `pangaea_df_datasets.parquet` (regenerated via `consolidate`
only — no new pass1/pass2 network calls needed, data itself didn't
change):
- `is_collection_wrapper` — structural alias of `is_collection` (kept for
  self-documentation, NOT the dedup filter by itself).
- `n_collection_members_in_corpus` — how many of a collection's listed
  members are independently present as their own row in the current
  corpus; the evidence behind the next column, exposed rather than
  hidden inside an opaque boolean.
- `is_redundant_collection` — `is_collection AND n_collection_members_
  in_corpus > 0`. **This is the actual dedup flag.**
  `df_datasets[~is_redundant_collection]` = 1,832 rows, verified.

**Notebook** (`pangaea_survey_analysis.ipynb`): Section 3 (the
descriptive-summary/counts section — the request said "Section 2" but
Section 2 is Setup/imports; applied to the correct counts section
instead) now computes and prints all three numbers together — 1,984 raw,
1,832 distinct measurement datasets (via `is_redundant_collection`), and
1,090 distinct scientific efforts, with the Q4 IODP-expedition/campaign-
token heuristic implemented as explicit commented code in-notebook
(previously only an ad hoc investigation, not part of the reproducible
pipeline — now it is, per the project's no-black-box-heuristics
convention). Section 11's final summary rewritten with the same
three-number framing and one sentence per number explaining what it
answers. Notebook re-executed end to end, 0 errors.

### 2026-08-14 — Cross-domain HSI scope, flagged not removed — CLOSING entry, incident resolved

**Decision**: keep the 27 cross-domain-candidate HSI datasets in the
corpus (don't remove them), but flag/segregate with an explicit scope
column so downstream statistics can include or exclude them on purpose.
No default behavior in the pipeline or notebook changes — this is
labeling only.

**Classification result (manual/eyeballed, per-DOI title+abstract review —
not an automated rule, not reproducible from a query, not guaranteed
exhaustive against a differently-scoped future corpus)**: of the 27
candidates, **26 are confirmed outside sedimentology/paleoceanography
scope**; **1 is genuinely in scope** and was kept: `doi:10.1594/
PANGAEA.994138` ("Hyperspectral data Late Glacial sediments, Lago di
Mezzano, Central Italy") — a real sediment-core HSI dataset paired with
an existing XRF-CS record (`doi:10.1594/PANGAEA.994156`) from the same
site, exactly the genuine recall the query fix was meant to gain, not a
false positive. **Flagging all 27 verbatim would have wrongly excluded
this one** — caught during implementation, not assumed from the earlier
"~27 cross-domain" framing.

The 26 confirmed out-of-scope DOIs (all HSI-technique, full per-DOI
reasoning as source comments): Kilimanjaro forest LiDAR+hyperspectral,
a 6-dataset German agricultural test-site cluster (Gebesee crop
monitoring), a 3-dataset Arctic sea-ice optics cluster (POLARSTERN
PS106), Great Barrier Reef atmospheric composition, a POLAR 5/SoRPIC
sea-ice+dropsonde pair, MOSAiC sea-ice melt-pond hyperspectral raw data,
NEON biodiversity mapping, a tallgrass-prairie UAS vegetation
classification, coastal Oregon/Moreton Bay/diverse-aquatic-environments
water-column optics, an inland-water remote-sensing validation campaign,
a field spectro-goniometer instrument demo, and a Maria S. Merian cruise
chlorophyll/turbidity transect. Full list with one-line reasoning per
DOI: `pangaea_deep_search.py`, `OUT_OF_SEDIMENTOLOGY_SCOPE_DOIS`.

**Implementation**: `run_consolidate()` adds `in_sedimentology_scope`
(bool, default `True`, `False` for the 26) to `pangaea_df_datasets.parquet`
— regenerated via `consolidate` only, no new pass1/pass2 network calls.
Verified: 26 `False` / 1,958 `True`, all 26 are HSI, `PANGAEA.994138`
confirmed `True`. **Not used as a filter anywhere in the pipeline or
notebook by default** — any future scope-filtered statistic is a
deliberate choice made explicitly, case by case, per the user's
instruction, not baked in here.

**Notebook**: Section 3 and Section 11 each gained one line reporting
"26 of the 1,984 are outside sedimentology/paleoceanography scope
(flagged, not excluded)" — no existing computed statistic's default
behavior changed. Re-executed end to end, 0 errors.

**Incident status: CLOSED.** No open items remain from the 2026-08-13/14
HSI data-quality incident (query fix, consolidate stale-cache bug, Q2/Q3/
Q4 re-audit, dedup convention, cross-domain scope flag). Current
authoritative baseline: **1,984 raw / 1,832 distinct measurement datasets
/ 1,090 distinct scientific efforts**, with 26 HSI records additionally
flagged (not excluded) as outside project scope.

## Methodology changes

### 2026-08-14 — Cluster analysis (Section 9) reworked: technique-independent features, k re-justified

**Trigger**: user reviewed the k=4 cluster-means table from the corrected
baseline and flagged two problems: (1) the headline visual was a bare PCA
scatter, uninformative to a PaleoIMAGING audience; (2) the feature matrix
included one-hot technique columns, which the cluster means table showed
were dominating the result — 3 of 4 clusters were ≥97% single-technique,
the 4th 85% HSI, i.e. the clustering was just reconstructing "which
technique is this," not revealing new structure.

**Fix, feature matrix**: dropped `has_HSI`/`has_XRF-CS`/`has_micro-XRF`/
`has_micro-CT` from the feature matrix entirely. Remaining features:
`year_num, mean_lat, mean_lon, n_projects, n_authors, n_params, n_events`.

**Fix, k selection — a second problem found during the rework, not
anticipated going in**: re-running elbow/silhouette on the reduced feature
set with the same plain-`StandardScaler` recipe as before gave a silhouette
score that climbed jaggedly to k=20 with no stable peak. Root cause:
`n_params`/`n_events`/`n_authors` are heavily right-skewed (skew 11.9/
11.0/2.7; max 640/541/41 vs. medians 5/1/2) — under plain standardization
outlier magnitude dominates distance, so KMeans finds it cheap to carve off
ever-smaller outlier splinters as k grows (confirmed: k=14 produced several
clusters of size 10-14), mechanically inflating silhouette without adding
real structure. Fixed by `log1p`-transforming the four skewed count
features (`n_projects, n_authors, n_params, n_events`) before scaling —
standard preprocessing for right-skewed counts, not invented data.
Re-running elbow/silhouette on the transformed features (k=2-15) gives a
flatter curve with a genuine local peak at **k=6** (silhouette 0.311,
higher than both k=5/0.289 and k=7/0.299) well below the global max at
k=15 (0.335, still an outlier-splinter artifact — smallest cluster only
22/1,752 = 1.3%). k=6's smallest cluster is 44/1,752 = 2.5%, confirming
it's a stable partition. k=6 chosen over the global max for the same
outlier-splinter reason as before, documented explicitly in-notebook.

**Result — genuinely different from, and more informative than, the old
k=4 technique-reconstruction**: XRF-CS still separates out almost purely
on its own (98.4% and 97.5% of two clusters, n=505 and n=511) — but splits
in two by geography+program (South Atlantic/AWI, older, vs. broader
Northern-Hemisphere/mixed AWI+IODP+permafrost, slightly more recent)
rather than forming one cluster, confirming geography does real,
independent separating work even where technique alone would already
explain the split. The other four clusters genuinely mix all four
techniques, organized by: institutional scale (n=256, richer
multi-institution submissions tied to CMES/ODP/IODP, median 6 authors/11
params vs. ~1/0 in the XRF-CS clusters); sampling design (n=44, defined by
extreme event density — median 92 events/dataset vs. 1 elsewhere — 73%
MOSAiC Arctic sea-ice/snowpit fieldwork plus unrelated high-event-count
outliers pulled in by the same event-per-record-bundling pattern: 8
East-Frisian-Wadden-Sea micro-XRF sediment-facies datasets and 4
Antarctic/Australian XRF-CS geochemistry-reference compilations —
confirmed by checking the outlier points directly on a geographic map, not
assumed); metadata completeness (n=348, every single dataset has **zero**
listed PANGAEA project, verified directly, cutting across all four
techniques — a data-completeness pattern, not a science one, and directly
relevant to the Section 10 minimum-metadata discussion); and a single field
campaign (n=88, 98% IODP Expedition 389 "Hawaiian Drowned Reefs," Hawaii,
recognizable by its ~34-author expedition science party rather than by
technique).

**Fix, visualization**: replaced the old PCA-scatter-only cell with a
headline visual (stacked-bar technique composition per cluster + small-
multiples of scale-metric medians, side by side) as the actual
deliverable, a geographic map colored by cluster as a supporting view
(this is what surfaced the cluster-3 non-MOSAiC outliers above), and the
PCA scatter kept only as a secondary supporting view, annotated with
per-cluster labels at the centroids.

**Notebook**: Section 9 rewritten (intro, feature-matrix cell, k-selection
cell, final-k cell, new crosstab cell, new per-cluster-profile-table cell,
new headline/geo/PCA visualization cells, interpretation cell). Section
11's cluster-analysis bullet rewritten to match. Re-executed end to end via
`jupyter nbconvert --execute`, 0 errors. Does not touch the 1,984/1,832/
1,090 baseline or any other section — cluster analysis only.

### 2026-08-14 — Cluster 3 and Cluster 4 framing corrected (verified readings, do not regress)

**Trigger**: user independently verified two readings of the k=6 cluster
rework above and asked that the corrected framing replace any earlier
geographic (cluster 3) or independent/unaffiliated (cluster 4) framing,
notebook-wide.

**Cluster 3 — corrected reading**: not a geographic ("Arctic") cluster.
It is defined purely by extreme sampling/event density — every member
bundles dozens to hundreds of individual events (ice cores, snow pits,
sediment-facies segments, reference sites) into one PANGAEA record, a
median of 92 events/dataset vs. 1 everywhere else. 73% (32/44) is MOSAiC
Arctic sea-ice fieldwork, but the other 27% (12/44) are unrelated
campaigns — Germany's East Frisian Wadden Sea (micro-XRF sediment-facies
classification) and the Southern Hemisphere (XRF-CS geochemistry
reference compilations, New South Wales and Antarctica) — with no
geographic or thematic link to MOSAiC, joined only by sharing the same
event-bundling structure. **Correct label: "high event-density /
many-sub-samples-per-record." Do not call it "Arctic" or any other
geographic name.**

**Cluster 4 — corrected reading**: not an independent/unaffiliated
small-scale-studies cluster. It groups datasets with no PANGAEA
"project" tag — but is not older or thinly documented (median year 2023,
median 6 co-authors). Predominantly (47%) these are single-publication
"bundled" deposits submitted alongside one journal article rather than
tied to an umbrella funded program or expedition. **This reflects a gap
in PANGAEA's project-tagging convention for paper-linked submissions,
not a distinct scientific category or evidence of independent/
unaffiliated work.**

**Implementation**: Section 9's interpretation cell (cluster-3 and
cluster-4 bullets) rewritten with the corrected framing verbatim. Section
11's cluster-analysis summary rewritten to match (drops the old bare "73%
MOSAiC Arctic fieldwork" and "zero listed PANGAEA project" phrasings that,
while not stating the wrong framing outright, didn't carry the
not-geography / not-unaffiliated caveats either). Section 7's intro
(source-diversity discussion) gained one added paragraph noting the same
Cluster 4 finding as a limitation on `projects`/`n_projects` as a
source-diversity proxy: a missing project tag reflects submission
workflow, not absence of institutional affiliation. Re-executed end to
end via `jupyter nbconvert --execute`, 0 errors. Does not touch the
1,984/1,832/1,090 baseline, the k=6 partition itself, or any other
section.

### 2026-08-14 — Figure/table export to disk, four formatting fixes

**Trigger**: user needed every notebook figure available as a standalone
file for slides, plus fixes for four specific rendering problems noticed
in review.

**Figure/table export**: added `FIGURES_DIR = Path("figures")` and a
`save_fig(fig, name)` helper in the setup cell (Section 2); every
figure-producing cell now calls it right before `plt.show()`, saving a
300 dpi PNG under `figures/` with a section-numbered, self-explanatory
name (e.g. `05_temporal_distribution.png`, `09_cluster_profiles.png`).
Section 10 (previously markdown-only, no backing DataFrame) gained a new
code cell that transcribes the same table into a `df_metadata_requirements`
DataFrame, exports it as `figures/10_pangaea_metadata_requirements.csv`
(full text + source URLs, for reuse) and renders a matching annotated PNG
table (mandatory rows shaded green) — no new dependency added. First
attempt rendered it with `matplotlib`'s `ax.table()` using wrapped
multi-line cell text; rendering it showed the same class of bug hit in
formatting fix 3 below — `ax.table()` gives every row uniform height
regardless of how many wrapped lines its content needs, so long Status
cells overlapped the row below. Fixed the same way: hand-drawn rows (via
`ax.text`/`Rectangle`, no table primitive) sized to their own wrapped-
line count. See "Current state" above for the one-line figures/-handling
note; `figures/` is versioned (NOT gitignored), unlike the raw CSV
outputs.

**Four formatting fixes**:

1. **Cluster profiles plot (Section 9 headline visual, cell now saved as
   `09_cluster_profiles.png`)**: the technique-composition legend sat
   inside the left panel at lower-right and overlapped the "IODP 389"
   bar; the scale-metrics legend crowded the tallest bars on the
   right panel's log-scale axis. Both moved outside the axes (left
   panel's legend below the plot, horizontal, 4 columns; right panel's
   legend to the right via `bbox_to_anchor`).
2. **Top recurring authors chart (Section 7)**: raw author-name counts
   alone aren't informative, and `authors[].affiliations` is mostly
   empty/unreliable (see "Key findings during extraction" above) so an
   author x institution breakdown was not attempted — confirmed with the
   user before implementing. **Chosen alternative: author x technique**
   (stacked horizontal bar, top 15 authors, split by technique share,
   reusing `TECH_COLORS`) — `techniques_found` is complete for every
   dataset (unlike `projects`, missing for ~14%), and this reuses styling
   already established elsewhere in the notebook. Shows whether top
   recurring authors are single-technique specialists or span multiple
   techniques; `authors_tech_exploded` (computed but unused in the old
   cell) is now the basis for this chart.
3. **Top projects per technique (Section 7, small multiples)**: the old
   2x2 grid let the right column's long project-name labels visually
   bleed into the left column's plot area (confirmed by rendering the
   cell — not a hypothetical). Both subplots were already horizontal
   bars (`kind="barh"`) — the fix was layout, not orientation. First
   attempt: one technique per row (4 rows x 1 column, full figure width
   per subplot) plus `textwrap`-wrapped labels — this fixed the
   cross-panel bleed but introduced a *second*, different overlap
   (caught by re-rendering the cell rather than assuming the layout
   change alone was sufficient): matplotlib's `barh` gives every
   category the same uniform y-spacing regardless of label length, so
   the handful of projects needing 3+ wrapped lines collided vertically
   with their neighbors. Fixed by giving each bar its own y-slot sized
   to its actual wrapped-line count (`UNIT_IN` per line + a fixed gap),
   instead of relying on uniform per-category spacing — no more overlap
   at any label length. The single "top 15 projects overall" chart
   (same section) was already a clean horizontal bar and did not need
   this fix.
4. **Datasets per year per technique (Section 5)**: switched from
   line+marker to a **stacked bar chart** (not grouped) — with 4
   techniques across ~25+ years, grouped bars would put 100+ thin bars
   in the same width; stacked keeps one bar per year and still shows
   each technique's contribution by color, at the cost of making small-
   technique year-to-year trends harder to read in isolation (acceptable
   since per-technique totals are already reported in Sections 3-4).

**Notebook**: re-executed end to end via `jupyter nbconvert --execute`,
0 errors. Does not touch the 1,984/1,832/1,090 baseline, the k=6
partition, or any computed statistic — visualization/export only.

### 2026-08-14 — Section 10 table split into full + mandatory-only exports

**Trigger**: the 33-row full metadata table is fine as a reference/
appendix export but too tall for a headline slide.

**Fix**: refactored the Section 10 hand-drawn table renderer (see fix
above) into a `draw_metadata_table()` function, called twice on the same
`df_metadata_requirements` DataFrame — no new research, no re-wording,
just filtered: once unchanged (all 33 rows →
`figures/10_pangaea_metadata_requirements.png`, same as before) and once
on `df_metadata_requirements[Mandatory]` (21 of 33 rows →
`figures/10_pangaea_metadata_requirements_mandatory_only.png`, larger
font/line spacing since there's more room per row). The mandatory-only
title states the omission count and points back to the full table for
the optional/inconsistent fields. CSV export unchanged (still the full
33-row table only — a mandatory-only CSV was not requested).

**Notebook**: re-executed end to end via `jupyter nbconvert --execute`,
0 errors. Section 10 export only — no other section touched.

## Notebook objectives — ALL COMPLETE, re-run against corrected baseline (see `pangaea_survey_analysis.ipynb`)

1. ✅ Dataset counts per technique and total, with overlap between techniques
   — Sections 3-4 (UpSet plot chosen over Venn; see rationale below).

2. ✅ Source diversity — Section 7. `projects` used as primary proxy,
   `df_authors` top-15 as secondary/cross-check signal.

3. ✅ Temporal distribution — Section 5.

4. ✅ Geographic distribution — Section 6 (cartopy maps).

5. ✅ Cluster analysis — Section 9 (KMeans, k=6 chosen by local silhouette
   peak on a technique-independent feature set; see "Methodology changes",
   2026-08-14, for the rework and why technique one-hot was dropped).

6. ✅ Data type classification — Section 8 (explicit heuristic over
   `df_params` name/type).

7. ✅ Minimum metadata required by PANGAEA — Section 10, researched from
   wiki.pangaea.de, every table row cites the specific page it came from
   (not a generic wiki link).

## Notebook results (corrected, re-run 2026-08-13 post HSI-fix)

- **1,984 unique datasets** (193 collections / 1,791 members). Per
  technique: XRF-CS 1,633 · HSI 192 · micro-XRF 99 · micro-CT 84.
- Overlap still exclusively pairwise: 24 datasets (1.2%), same breakdown as
  before the fix (XRF-CS+micro-XRF 19, HSI+XRF-CS 4, HSI+micro-XRF 1) —
  the HSI fix removed false positives, it didn't touch the genuine overlap
  structure.
- **Source diversity flipped**: top project is now Paleoenvironmental
  Reconstructions from Marine Sediments @ AWI, **657 datasets (33.1%)** —
  overtakes IODP/IODC, which drops to 242 (12.2%) once Expedition 386's
  false positives are gone. Top recurring author is now Kuhn, Gerhard (327
  datasets, 16.5%) — individually plausible counts, not the old
  ~1,250-1,336-per-author figures that were really one shared 42-author
  IODP expedition list riding along on 1,250 false-positive records.
- **HSI data-type mix changed dramatically**: 99.1% tabular, 0.05% raw,
  0.65% image/binary (was 8.4% raw / 1.2% image/binary pre-fix) — the old
  "raw/image" share was mostly non-HSI Expedition 386 parameter types
  (X-ray CT images, MSCL data) riding along on the false-positive records.
  XRF-CS mix is essentially unchanged (query untouched), confirming the
  fix was isolated to HSI as intended.
- **Cluster analysis simplified, then reworked**: first corrected-baseline
  run used k=4 (silhouette 0.500, was k=9/0.608 pre-fix), 1,752/1,984
  (88.3%) retained, technique one-hot included in the feature matrix. The
  old dominant high-author-count cluster (n=1,326, mean 41.2
  authors/dataset) and both extreme outlier clusters (639 mean
  params/dataset; a single 4,107-event dataset) were gone — all were
  Expedition 386 artifacts. Genuine remaining extremes were smaller:
  max 640 params (HSI, MOSAiC full-spectral-channel radiometer data — a
  real dataset, not an artifact) and max 541 events (micro-CT, MOSAiC
  snowpit data). **Superseded 2026-08-14** — see "Methodology changes"
  above for the reworked k=6, technique-independent version; this k=4 run
  is kept here for history only, do not cite it as current.
- Full corrected key-numbers summary in the notebook's final cell (Section
  11), which also carries a correction notice pointing back to this file.

## Notebook results (pre-fix run, 2026-08-13) — STALE, built on contaminated 3,255 baseline, kept for history only, do not cite

- Overlap between techniques is **exclusively pairwise**: 24 datasets (0.7%)
  match 2 techniques, **zero** match 3 or 4. Breakdown: XRF-CS+micro-XRF
  (19), HSI+XRF-CS (4), HSI+micro-XRF (1). Confirms/refines the pass-1 "24
  appear in ≥2 techniques" number above.
- Source diversity is dominated by one project: Integrated Ocean Drilling
  Program / International Ocean Discovery Program, 1,492 datasets (45.8% of
  all 3,255) — far ahead of #2 (AWI paleoenvironmental reconstructions, 658).
  Top-15 recurring authors all sit at ~1,250-1,336 datasets each — this
  reflects shared large-expedition author lists (IODP-style), not many
  datasets independently led by the same PI (confirmed by cluster analysis:
  the largest cluster, n=1,326, has mean 41.2 authors/dataset).
- Data type heuristic (parameter-level, all techniques): 83.4% tabular,
  10.9% raw, 2.8% derived, 2.8% image/binary (of 37,952 parameters).
  XRF-CS skews more raw/image (19.2% raw, 7.0% image/binary) than HSI (8.4%
  raw, 1.2% image/binary) — consistent with the "HSI raw cube is usually a
  separate linked file" finding above.
- Cluster analysis: k=9 (silhouette score 0.608), 3,015/3,255 datasets
  (92.6%) included in complete-case analysis (240 excluded for missing
  year/coordinates, not imputed — never impute per project convention).
  Notable outlier clusters: one with mean 639 params/dataset (10 datasets,
  all HSI, 2025), one singleton dataset with 4,107 events.
- Full key-numbers summary written for direct slide reuse in the notebook's
  final cell (Section 11).

## Known issues / library workarounds (do not re-derive)

- **`upsetplot` 0.9.0 (latest release, unmaintained since before pandas 3.0)
  is incompatible with pandas 3.0's always-on copy-on-write**: it relies on
  `styles[col].fillna(..., inplace=True)`, which silently no-ops under CoW
  and leaves `NaN` colors that crash matplotlib's `scatter`. Fixed by
  pinning `pandas>=2.0,<3.0` in `requirements.txt` — do not upgrade pandas
  past 3.0 in this `.venv` unless `upsetplot` releases a fix.
- **`upsetplot`'s `show_counts=True` also crashes under matplotlib ≥3.10**:
  `_label_sizes()` positions count-labels via `np.diff(ax.get_xlim())`,
  which returns a length-1 array; matplotlib now refuses an array as a text
  coordinate. Worked around by setting `show_counts=False` in Section 4 —
  exact combination counts are printed as text instead, so no information
  is lost. If `upsetplot` is ever upgraded past 0.9.0, re-test whether
  `show_counts=True` works again before re-enabling it.
- Both cartopy and scikit-learn installed cleanly from prebuilt wheels in
  this `.venv` — no GEOS/PROJ/BLAS system-level issues encountered.

## Project conventions (always follow)

- **All code, comments, notebook markdown, variable names, and output text
  must be in English.** (Conversation with the user may happen in
  Portuguese; project artifacts are English-only.)
- Environment: Ubuntu, Python 3, inside the existing `.venv`.
- Authorship header on mature notebooks/scripts (URL not wrapped, breaking
  the line would break the markdown link syntax):
  ```
  Created by [A. L. Belem](https://observatoriooceanografico.org/people/andre-belem/) & [FRIDAY](https://observatoriooceanografico.org/people/friday-bot/)
  ```
  with last-updated date.
- Never use synthetic or fictitious data at any stage. Missing data stays as
  NaN/None, never invented.
- Prefer simple, stable libraries; avoid experimental dependencies.
- If new dependencies are needed, update `requirements.txt` in the same step.
- Every notebook must run start to finish without manual intervention
  (except package installation).
- For any claim about PANGAEA requirements/schema: search and cite the real
  official page, never assume.

## Execution notes

- The `search.php` endpoint used by `PanQuery` is not formally documented as
  a public API — it's reverse-engineered and maintained by the pangaeapy
  team itself. If it breaks, check:
  `python3 -c "import pangaeapy.panquery as pq, inspect; print(inspect.getsource(pq))"`.
- Pass 2 (`PanDataSet` per DOI) is one request per dataset. For 3,255 DOIs
  with ~0.5-1s sleep between calls, expect 30-55 min runtime. Resumable via
  checkpointed cache — does not need to finish in one run.

## Repository & release preparation

### 2026-08-18 — Reproducibility and license decided; pre-push audit fixes

**Trigger**: preparing to `git init` and push this repo for the first
time. An audit surfaced a local-path leak in a notebook output plus several
`.gitignore`/documentation/consistency issues, and two open questions
needed a decision before they could be fixed: whether to commit the
Parquet tables and pickle cache (data reproducibility) and what license to
use.

**Decisions**:
- **Data reproducibility**: commit the four Parquet tables
  (`pangaea_df_datasets.parquet`, `pangaea_df_events.parquet`,
  `pangaea_df_params.parquet`, `pangaea_df_authors.parquet`) and
  `pangaea_metadata_cache.pkl` to git, rather than gitignoring them as
  regeneratable script output. A fresh clone must be able to open and run
  `pangaea_survey_analysis.ipynb` immediately, with no live PANGAEA
  re-scrape required — `pangaea_deep_search.py`'s `pass1`/`pass2` stages
  are for *refreshing* the data, not for reproducing the existing
  analysis. `.gitignore` updated accordingly (explicit `!` include rules
  for these five files) and `README.md` gained a "Reproducibility"
  section stating this plainly.
- **License**: MIT, with copyright line "Copyright (c) 2026 André L.
  Belem" (matches the project's existing sole-author attribution
  convention — see the authorship header format above). Added as
  `LICENSE`, referenced from `README.md`.

**Also fixed in the same pass**:
- **Notebook local-path leak**: the UpSet-plot cell (Section 4) emitted 4
  `FutureWarning`s from `upsetplot` 0.9.0's internal chained-assignment
  `fillna(..., inplace=True)` calls (see "Known issues" above), each one
  printing the full local filesystem path to `upsetplot`'s installed
  `plotting.py`. Suppressed at the source with a scoped
  `warnings.catch_warnings()` / `filterwarnings()` block around just the
  `upset.plot(fig=fig)` call (matching `FutureWarning` + the `fillna`
  message), not by clearing the cell output — the old fix would have
  reappeared on the next re-run, this one won't. Notebook re-executed;
  confirmed the warning text no longer appears in any cell output.
- **`.gitignore`**: blanket `*.csv` rule was catching
  `figures/10_pangaea_metadata_requirements.csv`, which is meant to be
  versioned (see "Figure/table export to disk" above). Scoped the rule to
  `/*.csv` (repo root only) and added an explicit `!figures/*.csv`
  safety-net rule alongside it.
- **Notebook Section 2 markdown**: previously said the pickle cache was
  "kept for provenance / spot-checks, not used directly in the analysis" —
  true of the analysis cells, but read as implying the file wasn't really
  needed, which conflicts with the reproducibility decision above (all
  five data files ship with the repo and are required for a fresh clone to
  run start to finish). Reworded to state plainly that all five files are
  committed and required, while still noting the pickle specifically isn't
  read by the analysis cells past Section 2.
- **`pdf_style.css`**: referenced by the `README.md` pandoc command but
  never committed. Recreated with the page-break/margin rules the README
  already documents (avoid splitting figures/tables across a page break,
  avoid orphaning a heading at the bottom of a page).
- **Install instructions**: `README.md`'s `pip install` line (no flag) and
  `pangaea_deep_search.py`'s docstring (`--break-system-packages`)
  disagreed. Removed the flag from the docstring — the project's own setup
  instructions use a `.venv`, and `--break-system-packages` is a
  Debian/Ubuntu PEP 668 flag for installing into the *system* Python; it's
  neither needed nor correct once a venv is activated.
- **Authorship line format**: `slides_outline.md` and this file's
  "Project conventions" note used the plain-text `A. L. Belem & FRIDAY`
  form; both now use the linked markdown form already used in
  `README.md` and `pangaea_paleoimaging_findings.md`.
- **`year` NaN figure**: the pass-2 sanity-checks entry above had this
  stuck at a superseded pre-fix number (212) marked "pending recheck".
  Re-checked directly against `pangaea_df_datasets.parquet`: confirmed
  **208/1,984 (10.5%)** — matches what the notebook's Section 5 already
  computes fresh on every run (`n_missing_year`), so its "per `FRIDAY.md`"
  citation now actually resolves to a current number.
- **HSI incident entry, Q1–Q4 pointer**: "see the Q1–Q4 investigation in
  session history" is not resolvable by a reader without that session —
  replaced with an inline one-paragraph summary of what each question
  actually asked, directly in the entry (see above).

**Notebook**: re-executed end to end via `jupyter nbconvert --execute`, 0
errors. Does not touch the 1,984/1,832/1,090 baseline, the k=6 partition,
or any computed statistic — the local-path-leak fix, the Section 2 wording
fix, and the "Last updated" date bump (2026-08-18) are the only notebook
changes in this pass.
