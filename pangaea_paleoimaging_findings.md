# PANGAEA and PaleoIMAGING: What the Repository Already Holds

A reproducible survey of PANGAEA (pangaea.de) for the four techniques central
to PaleoIMAGING's work — HSI, XRF-CS, micro-XRF, micro-CT — sediment and
paleoenvironmental datasets. Built with `pangaeapy` (search + metadata API),
1,984 unique dataset records covering 1,832 distinct measurement datasets and
an estimated 1,090 distinct scientific campaigns/expeditions.

The point of this survey is not to count for its own sake: PANGAEA already
holds a working body of data across exactly these four techniques, with an
established (if uneven) metadata discipline. That's a concrete starting point
for defining what PaleoIMAGING would archive, in what structure, and how it
would sit alongside what's already there.

---

## 1. Scale by technique

![Datasets per technique](figures/03_datasets_per_technique.png)

| Technique | Datasets |
|---|---|
| XRF-CS | 1,633 |
| HSI | 192 |
| micro-XRF | 99 |
| micro-CT | 84 |

XRF-CS dominates by volume — it's the most established of the four in
PANGAEA. HSI, micro-XRF and micro-CT are comparatively small, meaning
PaleoIMAGING's contributions in those three would represent a meaningful
share of the field's total public record, not a drop in an already-large
pool.

## 2. Multi-technique combination is still rare

![Technique overlap](figures/04_technique_overlap_upset.png)

Overlap between techniques in the same dataset is exclusively pairwise —
XRF-CS+micro-XRF (19 datasets), HSI+XRF-CS (4), HSI+micro-XRF (1). No
dataset combines three or four techniques. Multi-proxy combinations
involving HSI+XRF-CS co-registration — core to how PaleoIMAGING actually works — are
essentially absent from the published record. This is a specific gap
PaleoIMAGING's data could fill, and a concrete talking point: PANGAEA may
not yet have a clean structure for depositing a genuinely co-registered
multi-instrument dataset.

## 3. Growth over time

![Temporal distribution](figures/05_temporal_distribution.png)

XRF-CS shows large early spikes (2010, 2015) tied to individual big
programs, then a steadier base after 2018. HSI and micro-CT are recent and
still growing — most HSI activity is 2019 onward. This confirms HSI/micro-CT
data in PANGAEA is a young, still-forming corpus, which is favorable timing
for PaleoIMAGING to help shape conventions rather than retrofit into settled
ones.

## 4. Geographic distribution

![Geographic distribution](figures/06_geographic_distribution.png)

Each technique has a distinct regional signature: HSI concentrates in the
North Atlantic/Arctic and Europe; XRF-CS has near-global marine coverage;
micro-XRF clusters in Europe/Mediterranean plus scattered sites; micro-CT is
strongly Arctic (MOSAiC-driven) with a secondary spread. None currently show
meaningful presence in the South Atlantic/Brazilian margin — a natural
positioning point for PaleoIMAGING's own regional focus.

## 5. Who is publishing this data

![Top projects overall](figures/07_top_projects_overall.png)
![Top projects per technique](figures/07_top_projects_per_technique.png)
![Top authors by technique](figures/07_top_authors_by_technique.png)

AWI's own paleoenvironmental and permafrost programs dominate project-level
attribution overall, with IODP/IODC second. Per technique, the picture
sharpens: HSI is led by IODP and MOSAiC-linked Arctic programs; micro-CT is
led by MOSAiC and Arctic icebreaker consortia; micro-XRF's top entries are
smaller, single-purpose programs (Wadden Sea Archive, biomarker imaging).
Recurring author lists confirm this — the shared HSI+XRF-CS author cluster
(Yokoyama, Renema, Humblet, McGregor, and others, ~85–90 datasets each) maps
directly onto one coherent effort, IODP Expedition 389 (Hawaiian Drowned
Reefs) — currently the clearest existing example in PANGAEA of these
techniques co-published as a program.

Caveat worth stating plainly: PANGAEA's `projects` field is optional, and
roughly a fifth of all datasets carry none — this doesn't mean unaffiliated
or low-effort work, just that the dataset was submitted alongside a single
journal article rather than tagged to a funded program. Worth asking
directly whether PANGAEA can accommodate a persistent PaleoIMAGING
project tag across future submissions, so our contributions read as a
coherent body of work rather than scattered singles.

## 6. What kind of data is actually stored

![Data type composition](figures/08_data_type_composition.png)

This is the most directly relevant finding for the meeting. Across all four
techniques, parameters are overwhelmingly **tabular** (derived values,
depth/age scales, discrete measurements) — 92–99% for HSI, micro-XRF and
micro-CT. Raw sensor output or genuine image/binary content is a small
minority everywhere, and essentially absent for HSI (~1%). XRF-CS is the
partial exception, with a real raw-data share (~19%) alongside tabular.

In practice: **the raw hyperspectral cube, the raw XRF profile scan, the
raw CT volume — these generally do not live in PANGAEA as tabulated data.**
When present at all, they're linked supplementary files, not first-class
searchable content. This is exactly the question PANGAEA needs from us:
whether we intend to archive metadata and derived products (which fits
their existing pattern well) or the imaging products themselves (2D maps,
raw cubes, volumes — which would be new territory for them, at least at
scale for these techniques).

## 7. Structure beneath the data (cluster analysis)

![Cluster profiles](figures/09_cluster_profiles.png)
![Cluster geographic distribution](figures/09_cluster_geographic.png)
![PCA view](figures/09_cluster_pca.png)

Clustering on year, location, and scale metrics (project/author/parameter/
event counts) — deliberately excluding technique as an input — produced six
groups (k=6, chosen via silhouette score; see
`figures/09_cluster_k_selection.png`):

- **Clusters 0 and 1** (S. Ocean/S. Atlantic and N. Hemisphere XRF-CS
  baselines, ~505 and ~511 datasets): large, XRF-CS-only, geographically
  separated — the "default" shape of an XRF-CS submission today.
- **Cluster 2** ("multi-technique, rich metadata," 256 datasets): genuinely
  mixes HSI, XRF-CS, micro-XRF and micro-CT, with high project/author
  counts — the closest existing analogue to what a well-documented
  PaleoIMAGING submission might look like.
- **Cluster 3** ("extreme event-density," 44 datasets): not a geographic
  category — defined by datasets that bundle dozens to hundreds of
  individual sub-samples (ice cores, snow pits, facies segments) into one
  record. 73% MOSAiC, the rest unrelated campaigns worldwide sharing the
  same record-structuring pattern. Directly relevant to a practical question
  for the meeting: how PANGAEA expects a multi-core or multi-hole
  hyperspectral survey to be split (or not) across dataset records.
- **Cluster 4** ("multi-technique, no project listed," 348 datasets):
  the `projects`-field gap described above, recurring independently in the
  cluster structure.
- **Cluster 5** ("IODP 389, Hawaii," 88 datasets): the one clear existing
  case of coherent HSI+XRF-CS co-publication under a single program — worth
  citing directly as a working precedent when discussing structure with
  PANGAEA.

## 8. PANGAEA's own minimum metadata bar

![Metadata requirements, mandatory fields](figures/10_pangaea_metadata_requirements_mandatory_only.png)

(Full table with optional fields: `figures/10_pangaea_metadata_requirements.png`;
machine-readable version with source links: `figures/10_pangaea_metadata_requirements.csv`)

Mandatory, sourced directly from PANGAEA's own documentation:

- **Dataset-level**: title, authors, license, PI (name + email per data
  series), ≥1 reference, method per data series, and the standard citation
  elements (year, type, publisher, DOI).
- **Event-level**: unique label, latitude/longitude (WGS84, decimal
  degrees), date/time (ISO 8601, UTC), device/method used for sampling.
- **Campaign-level** (if a campaign applies): label, start/end date-time,
  responsible scientist(s).
- **Parameter-level**: full name, unit (for numeric parameters).

`Projects`, keywords, and elevation are optional/recommended, not required —
despite `projects` proving to be the single most useful field in this
analysis for understanding source diversity (Section 5). One inconsistency
in PANGAEA's own documentation was found and is worth raising directly
rather than resolving by assumption: device/method appears mandatory in the
general metadata overview but isn't restated as mandatory on the dedicated
Event page.

---

## Discussion points to bring to the meeting

1. **Data type**: do we archive metadata + derived tabular products
   (fits PANGAEA's existing pattern for these techniques almost exactly),
   or do we also want the raw imaging products (2D maps, hyperspectral
   cubes, CT volumes) hosted — which would be new for PANGAEA at this scale
   for HSI/micro-CT specifically (Section 6)?
2. **Record granularity**: how should a multi-core, multi-hole hyperspectral
   or XRF-CS survey be split into dataset records? IODP 389 (cluster 5) and
   the Expedition-386-style event-density pattern (cluster 3) are two real,
   very different precedents already in PANGAEA — worth asking which model
   fits a PaleoIMAGING submission better.
3. **Multi-proxy structure**: genuine co-registration of HSI+XRF-CS (or more
   techniques) in a single, clearly linked dataset is nearly absent from
   PANGAEA today (Section 2). Is there an existing mechanism for this
   (e.g. `supplement_to`/relations between datasets), or would this be a new
   pattern for them too?
4. **Project tagging**: can PaleoIMAGING submissions carry a persistent
   project identifier from the start, given how much analytical value this
   field carries and how often it's currently left blank (Section 5)?
5. **Device/method requirement**: clarify directly whether this is mandatory
   at the event level in practice, given the inconsistency found in their
   own documentation (Section 8).

---
Created by [A. L. Belem](https://observatoriooceanografico.org/people/andre-belem/) & [FRIDAY](https://observatoriooceanografico.org/people/friday-bot/)
