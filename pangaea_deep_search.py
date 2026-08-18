"""
pangaea_deep_search.py

Deep search in PANGAEA (Data Publisher for Earth & Environmental Science)
for datasets mentioning HSI, XRF-CS, micro-XRF or micro-CT.

Two stages, controlled by the `stage` command-line argument:

  pass1        search via PanQuery (search.php), one query per technique,
               saves CSV with DOI/score/type/techniques found.
               [original script behavior, default if no argument is
               passed]

  pass2        second pass: for each unique DOI from the pass1 CSV,
               opens PanDataSet(doi, include_data=False) — metadata only,
               no data table download — and extracts title/year/authors/
               events/params/license/projects/keywords. Cached in pickle
               (checkpoint every 100 DOIs), resumable across runs.

  consolidate  from the cache (no network request at all), generates
               4 normalized tables in parquet: df_datasets (1 row per
               DOI), df_events, df_params, df_authors (exploded, 1 row
               per event/parameter/author).

  all          runs pass1 + pass2 + consolidate in sequence.

Install (inside the project's .venv, see README.md "Setup" -- do not use
--break-system-packages here, that flag is for installing into the system
Python on Debian/Ubuntu (PEP 668) and is neither needed nor correct once a
venv is activated):
    pip install -r requirements.txt

Created by A. L. Belem & FRIDAY
Last updated: 2026-08-13
"""

import argparse
import pickle
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from tqdm import tqdm

from pangaeapy.panquery import PanQuery
from pangaeapy.pandataset import PanDataSet

# ---------------------------------------------------------------------------
# Common configuration
# ---------------------------------------------------------------------------

# Search terms per technique. Each string is run as a separate query
# (more precise than one giant OR, which generates relevance noise).
# PANGAEA syntax accepts quotes for exact phrase and OR.
QUERIES = {
    # 2026-08-13 data-quality incident: the bare '"HSI"' term was matched by
    # PANGAEA's search as a token, colliding with hyphenated author names
    # tokenized on '-' (e.g. "Hsiung, Kan-Hsi" -> tokens "Kan" + "Hsi"),
    # inflating this technique with ~1,267 false positives (1,250 of them a
    # single IODP expedition's boilerplate-abstract records). Tightened to
    # an explicit list of "hyperspectral <noun>" phrases -- covers 100% of
    # previously-confirmed true positives with 0 of the identified false
    # positives. See FRIDAY.md "Data quality incidents" for the full
    # investigation and a residual cross-domain scope caveat.
    "HSI": (
        '"hyperspectral data" OR "hyperspectral image" OR "hyperspectral imaging" '
        'OR "hyperspectral sensor" OR "hyperspectral core" OR "hyperspectral camera"'
    ),
    "XRF-CS": '"XRF core scanner" OR "XRF-CS" OR "Avaatech"',
    "micro-XRF": '"micro-XRF" OR "µ-XRF" OR "microXRF"',
    "micro-CT": '"micro-CT" OR "µ-CT" OR "microCT" OR "micro computed tomography"',
}

LIMIT = 500        # maximum allowed per PanQuery call
SLEEP = 1.0         # be polite to the server between search calls (pass1)
PASS2_SLEEP = 0.5   # same, between PanDataSet calls (pass2)
CHECKPOINT_EVERY = 100  # save the cache every N DOIs processed in pass2

PASS1_CSV = "pangaea_hsi_xrf_ct_results.csv"
CACHE_PATH = "pangaea_metadata_cache.pkl"
DATASETS_PARQUET = "pangaea_df_datasets.parquet"
EVENTS_PARQUET = "pangaea_df_events.parquet"
PARAMS_PARQUET = "pangaea_df_params.parquet"
AUTHORS_PARQUET = "pangaea_df_authors.parquet"

# ---------------------------------------------------------------------------
# 2026-08-14 data-quality incident, residual finding: the tightened HSI query
# (see QUERIES["HSI"] above) recovered 27 datasets not present in the old,
# contaminated corpus -- genuine recall gain, but "hyperspectral imaging" is
# a cross-domain term (remote sensing, agriculture, ecology) in a way none of
# the other three technique names are, and several of those 27 turned out to
# be outside this project's actual scope (sedimentology/paleoceanography).
#
# This list is a ONE-TIME MANUAL/EYEBALLED CLASSIFICATION -- each DOI's
# title and abstract were read individually and judged against the project
# scope. It is NOT an automated rule, NOT reproducible from a query, and NOT
# guaranteed exhaustive if the corpus changes (e.g. a future re-run of pass1
# with a broader query could surface more out-of-scope datasets that would
# need the same manual review before being added here). Do not assume any
# future dataset is in/out of scope without doing the same manual check.
#
# Of the 27 candidates reviewed, 26 are out of scope (below). The one
# exception, kept in scope: doi:10.1594/PANGAEA.994138 ("Hyperspectral data
# Late Glacial sediments, Lago di Mezzano, Central Italy") -- a genuine
# sediment-core HSI dataset, paired with an existing XRF-CS record
# (doi:10.1594/PANGAEA.994156) from the same site -- exactly the kind of
# real recall the query fix was meant to gain, not a false positive.
OUT_OF_SEDIMENTOLOGY_SCOPE_DOIS = {
    "doi:10.1594/PANGAEA.770653",  # Sea ice thickness/radiation, POLAR 5 SoRPIC campaign
    "doi:10.1594/PANGAEA.779522",  # Airborne hyperspectral bathymetry map, Heron Reef
    "doi:10.1594/PANGAEA.819494",  # Field spectro-goniometer instrument demo video
    "doi:10.1594/PANGAEA.855997",  # Spectral reflectance library, Siberian/Alaskan tundra
    "doi:10.1594/PANGAEA.864310",  # Spectral reflectance library, Moreton Bay benthic habitats
    "doi:10.1594/PANGAEA.902230",  # In situ optical properties, diverse aquatic environments
    "doi:10.1594/PANGAEA.903796",  # Landscape photos, Gebesee agricultural test site
    "doi:10.1594/PANGAEA.903797",  # Phenology photos, Gebesee agricultural test site
    "doi:10.1594/PANGAEA.903798",  # Sky photos, Gebesee agricultural test site
    "doi:10.1594/PANGAEA.903800",  # Hyperspectral surface reflectance, Gebesee agricultural test site
    "doi:10.1594/PANGAEA.903801",  # Acreage extent/location, Gebesee agricultural test site
    "doi:10.1594/PANGAEA.903827",  # Gebesee crop-monitoring database
    "doi:10.1594/PANGAEA.908073",  # HCRF of bare Arctic sea ice, PS106/2
    "doi:10.1594/PANGAEA.908074",  # Reflectance of bare ice/melt ponds, PS106/1
    "doi:10.1594/PANGAEA.908075",  # Optical measurements of bare ice/melt ponds, PS106 (collection)
    "doi:10.1594/PANGAEA.922004",  # Dropsonde meteorological measurements, SORPIC 2010
    "doi:10.1594/PANGAEA.931767",  # Optical/thermal remote sensing campaign, soil moisture, Germany
    "doi:10.1594/PANGAEA.942824",  # Airborne LiDAR + hyperspectral, Mt. Kilimanjaro slopes
    "doi:10.1594/PANGAEA.942856",  # Laser-scanning point clouds, European forest plots
    "doi:10.1594/PANGAEA.955224",  # Hyperspectral/DSM/orthophoto, Inland Water Remote Sensing campaign
    "doi:10.1594/PANGAEA.955779",  # Hyperspectral raw data, sea-ice melt ponds, MOSAiC
    "doi:10.1594/PANGAEA.956083",  # Bray-Curtis dissimilarity from NEON biodivMapR ecology data
    "doi:10.1594/PANGAEA.960345",  # Atmospheric composition, Great Barrier Reef campaign
    "doi:10.1594/PANGAEA.967351",  # UAS vegetation classification, tallgrass prairie, Urbana IL
    "doi:10.1594/PANGAEA.974368",  # In-line hyperspectral optical data, coastal Oregon
    "doi:10.1594/PANGAEA.995185",  # Chlorophyll-a/turbidity along RV Maria S. Merian cruise MSM140/2
}


# ---------------------------------------------------------------------------
# Pass 1 — search via PanQuery (original)
# ---------------------------------------------------------------------------

def fetch_all(query, limit=LIMIT, max_records=2000):
    """Paginate the results of a query up to max_records or end of results."""
    offset = 0
    all_results = []
    while offset < max_records:
        q = PanQuery(query=query, limit=limit, offset=offset)
        if q.error:
            print(f"  [error] {query!r}: {q.error}")
            break
        all_results.extend(q.result)
        if offset == 0:
            print(f"  total reported by PANGAEA: {q.totalcount}")
        if len(q.result) < limit or offset + limit >= q.totalcount:
            break
        offset += limit
        time.sleep(SLEEP)
    return all_results


def run_pass1():
    rows = []
    for technique, query in QUERIES.items():
        print(f"Searching: {technique}  ->  {query}")
        results = fetch_all(query)
        for r in results:
            rows.append({
                "technique": technique,
                "doi": r.get("URI"),
                "score": r.get("score"),
                "type": r.get("type"),
                "html": r.get("html"),
            })
        time.sleep(SLEEP)

    df = pd.DataFrame(rows)

    # remove duplicates when a dataset appears under more than one technique
    # keep a record of which techniques each DOI covers
    if not df.empty:
        coverage = (
            df.groupby("doi")["technique"]
            .apply(lambda x: ", ".join(sorted(set(x))))
            .reset_index()
            .rename(columns={"technique": "techniques_found"})
        )
        df_unique = df.drop_duplicates(subset="doi").drop(columns="technique")
        df_final = df_unique.merge(coverage, on="doi")
        df_final = df_final.sort_values("score", ascending=False)
    else:
        df_final = df

    df_final.to_csv(PASS1_CSV, index=False)
    print(f"\n{len(df_final)} unique datasets saved to {PASS1_CSV}")
    print("Datasets that appear under more than one technique (multi-proxy):")
    multi = df_final[df_final["techniques_found"].str.contains(",")]
    print(multi[["doi", "techniques_found"]].to_string(index=False))


# ---------------------------------------------------------------------------
# Pass 2 — second pass via PanDataSet, with pickle cache
# ---------------------------------------------------------------------------

def load_cache(cache_path=CACHE_PATH):
    path = Path(cache_path)
    if path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)
    return {}


def save_cache(cache, cache_path=CACHE_PATH):
    # write to a temp file and rename — avoids corrupting the cache if the
    # process gets interrupted mid-write.
    tmp_path = Path(cache_path).with_suffix(".pkl.tmp")
    with open(tmp_path, "wb") as f:
        pickle.dump(cache, f)
    tmp_path.replace(cache_path)


def extract_record(ds):
    """Extract the fields of interest from an already-loaded PanDataSet.

    Structure confirmed by reading the source code of the installed
    pangaeapy and a real test against doi:10.1594/PANGAEA.982340 (see
    session history).
    """
    if ds.datastatus == "deleted":
        status = "deleted"
    elif ds.title is None:
        status = "no_metadata"
    else:
        status = "ok"

    authors = [
        {
            "fullname": a.fullname,
            "orcid": a.ORCID,
            "position": i + 1,
        }
        for i, a in enumerate(ds.authors)
    ]

    events = [
        {
            "label": e.label,
            "latitude": e.latitude,
            "longitude": e.longitude,
            "elevation": e.elevation,
            "datetime": e.datetime,
            "device": e.device,
        }
        for e in ds.events.values()
    ]

    params = [
        {
            "name": p.name,
            "shortName": p.shortName,
            "type": p.type,
            "source": p.source,
            "unit": p.unit,
        }
        for p in ds.params.values()
    ]

    bbox = ds.geometryextent or {}

    return {
        "status": status,
        "error_msg": None,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "datastatus": ds.datastatus,
        "loginstatus": ds.loginstatus,
        "moratorium": ds.moratorium,
        "is_collection": ds.isCollection,
        "collection_members": list(ds.collection_members) if ds.isCollection else [],
        "title": ds.title,
        "year": ds.year,
        "abstract": ds.abstract,
        "citation": ds.citation,
        "license_label": ds.licence.label if ds.licence else None,
        "license_uri": ds.licence.URI if ds.licence else None,
        "keywords": list(ds.keywords) if ds.keywords else [],
        "projects": [
            {"label": p.label, "name": p.name, "url": p.URL} for p in ds.projects
        ],
        "authors": authors,
        "topotype": ds.topotype,
        "bbox": {
            "west": bbox.get("westBoundLongitude"),
            "east": bbox.get("eastBoundLongitude"),
            "south": bbox.get("southBoundLatitude"),
            "north": bbox.get("northBoundLatitude"),
            "mean_lon": bbox.get("meanLongitude"),
            "mean_lat": bbox.get("meanLatitude"),
        },
        "events": events,
        "params": params,
    }


def run_pass2(pass1_csv=PASS1_CSV, cache_path=CACHE_PATH, retry_errors=False):
    df1 = pd.read_csv(pass1_csv)
    dois = df1["doi"].dropna().unique().tolist()
    cache = load_cache(cache_path)

    pending = [
        d for d in dois
        if d not in cache or (retry_errors and cache[d]["status"] == "error")
    ]
    print(f"{len(dois)} DOIs in pass1, {len(cache)} already cached, "
          f"{len(pending)} to process now.")

    processed_since_checkpoint = 0
    try:
        for doi in tqdm(pending, desc="pass2 (PanDataSet)"):
            try:
                ds = PanDataSet(doi, include_data=False)
                cache[doi] = extract_record(ds)
            except Exception as e:
                cache[doi] = {
                    "status": "error",
                    "error_msg": str(e),
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            processed_since_checkpoint += 1
            if processed_since_checkpoint >= CHECKPOINT_EVERY:
                save_cache(cache, cache_path)
                processed_since_checkpoint = 0
            time.sleep(PASS2_SLEEP)
    finally:
        save_cache(cache, cache_path)

    n_ok = sum(1 for v in cache.values() if v["status"] == "ok")
    n_err = sum(1 for v in cache.values() if v["status"] == "error")
    n_other = len(cache) - n_ok - n_err
    print(f"\nFinal cache: {len(cache)} DOIs ({n_ok} ok, {n_err} error, "
          f"{n_other} other statuses) in {cache_path}")


# ---------------------------------------------------------------------------
# Consolidation — cache (pickle) -> 4 normalized tables in parquet
# ---------------------------------------------------------------------------

def _to_float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def run_consolidate(pass1_csv=PASS1_CSV, cache_path=CACHE_PATH):
    df1 = pd.read_csv(pass1_csv).rename(
        columns={"score": "pass1_score", "type": "pass1_type"}
    )
    cache = load_cache(cache_path)
    if not cache:
        raise SystemExit(
            f"Cache {cache_path} is empty or missing — run 'pass2' first."
        )

    # The pickle cache is additive and never pruned (pass2 only ever adds
    # DOIs, e.g. across query re-runs after a QUERIES change) -- it can
    # contain DOIs that no longer appear in the current pass1 CSV (a
    # technique query got tightened and stopped matching them). Consolidate
    # must only emit rows for DOIs currently in pass1_csv, otherwise stale
    # entries leak into the parquet output with no techniques_found label.
    current_dois = set(df1["doi"].dropna())
    stale = set(cache) - current_dois
    if stale:
        print(f"Skipping {len(stale)} cached DOIs no longer in {pass1_csv} "
              "(dropped by a query change since they were cached).")

    dataset_rows, event_rows, param_rows, author_rows = [], [], [], []

    for doi, rec in cache.items():
        if doi not in current_dois:
            continue
        status = rec.get("status")
        bbox = rec.get("bbox", {}) or {}
        params = rec.get("params", []) or []
        n_params_data = sum(1 for p in params if p.get("source") == "data")
        n_params_geocode = sum(1 for p in params if p.get("source") == "geocode")

        # Dedup convention decided 2026-08-14 (FRIDAY.md, "Data quality
        # incidents"): drop the collection wrapper, keep the members, since
        # members carry the actual measurements. That's only a safe drop
        # when the collection's content survives elsewhere in the corpus,
        # i.e. at least one of its listed members is independently present
        # as its own row here -- NOT every is_collection row qualifies (41
        # of the 193 collections in the 1,984 baseline have zero members
        # independently present, meaning the collection row is the *only*
        # representation of that content in this corpus; dropping those
        # would be data loss, not dedup). n_collection_members_in_corpus
        # makes that check explicit rather than baking an opaque boolean.
        collection_members = rec.get("collection_members", []) or []
        n_members_in_corpus = sum(1 for m in collection_members if m in current_dois)

        dataset_rows.append({
            "doi": doi,
            "status": status,
            "error_msg": rec.get("error_msg"),
            "fetched_at": rec.get("fetched_at"),
            "datastatus": rec.get("datastatus"),
            "loginstatus": rec.get("loginstatus"),
            "moratorium": rec.get("moratorium"),
            "is_collection": rec.get("is_collection"),
            # Structural alias of is_collection (this row *is* a collection
            # wrapper) -- kept as a separate, clearly-named column so
            # downstream consumers don't have to already know is_collection
            # doubles as this concept. NOT the dedup filter by itself --
            # see is_redundant_collection below for that.
            "is_collection_wrapper": rec.get("is_collection"),
            "n_collection_members": len(collection_members),
            # How many of this collection's listed members are themselves
            # an independent row in the current corpus. >0 means the
            # collection's content is duplicated elsewhere and the wrapper
            # row is safe to drop for dedup purposes; ==0 means this
            # collection is the *only* representation of that content here
            # and dropping it would be data loss, not dedup.
            "n_collection_members_in_corpus": n_members_in_corpus,
            # The actual dedup flag for the 2026-08-14 convention ("drop
            # the collection wrapper, keep the members"): True only for
            # collections whose content is confirmed duplicated by an
            # independently-present member row. df_datasets[~is_redundant_
            # collection] is the "genuinely distinct measurement datasets"
            # view (1,832 on the corrected 1,984-row baseline).
            "is_redundant_collection": bool(rec.get("is_collection")) and n_members_in_corpus > 0,
            # Manual/eyeballed scope classification, not an automated rule
            # -- see OUT_OF_SEDIMENTOLOGY_SCOPE_DOIS above for the full
            # explanation and per-DOI reasoning. True by default; labeling
            # only, never auto-filtered anywhere in this pipeline or the
            # notebook -- any exclusion by this flag is a deliberate,
            # explicit choice made downstream, not a default.
            "in_sedimentology_scope": doi not in OUT_OF_SEDIMENTOLOGY_SCOPE_DOIS,
            "title": rec.get("title"),
            "year": rec.get("year"),
            "abstract": rec.get("abstract"),
            "citation": rec.get("citation"),
            "license_label": rec.get("license_label"),
            "license_uri": rec.get("license_uri"),
            "keywords": rec.get("keywords", []) or [],
            "n_keywords": len(rec.get("keywords", []) or []),
            "projects": [p["name"] or p["label"] for p in (rec.get("projects") or [])],
            "n_projects": len(rec.get("projects", []) or []),
            "authors": [a["fullname"] for a in (rec.get("authors") or [])],
            "n_authors": len(rec.get("authors", []) or []),
            "topotype": rec.get("topotype"),
            "bbox_west": _to_float(bbox.get("west")),
            "bbox_east": _to_float(bbox.get("east")),
            "bbox_south": _to_float(bbox.get("south")),
            "bbox_north": _to_float(bbox.get("north")),
            "mean_lat": _to_float(bbox.get("mean_lat")),
            "mean_lon": _to_float(bbox.get("mean_lon")),
            "n_events": len(rec.get("events", []) or []),
            "n_params": len(params),
            "n_params_data": n_params_data,
            "n_params_geocode": n_params_geocode,
        })

        for e in rec.get("events", []) or []:
            event_rows.append({"doi": doi, **e})

        for p in params:
            param_rows.append({"doi": doi, **p})

        for a in rec.get("authors", []) or []:
            author_rows.append({
                "doi": doi,
                "author_fullname": a["fullname"],
                "author_orcid": a["orcid"],
                "author_position": a["position"],
            })

    df_datasets = pd.DataFrame(dataset_rows).merge(
        df1[["doi", "techniques_found", "pass1_score", "pass1_type"]],
        on="doi", how="left",
    )
    df_events = pd.DataFrame(event_rows)
    df_params = pd.DataFrame(param_rows)
    df_authors = pd.DataFrame(author_rows)

    df_datasets.to_parquet(DATASETS_PARQUET, index=False)
    df_events.to_parquet(EVENTS_PARQUET, index=False)
    df_params.to_parquet(PARAMS_PARQUET, index=False)
    df_authors.to_parquet(AUTHORS_PARQUET, index=False)

    print(f"df_datasets: {len(df_datasets)} rows -> {DATASETS_PARQUET}")
    print(f"df_events:   {len(df_events)} rows -> {EVENTS_PARQUET}")
    print(f"df_params:   {len(df_params)} rows -> {PARAMS_PARQUET}")
    print(f"df_authors:  {len(df_authors)} rows -> {AUTHORS_PARQUET}")
    print("\nstatus (pass2):")
    print(df_datasets["status"].value_counts(dropna=False).to_string())


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage",
        nargs="?",
        default="pass1",
        choices=["pass1", "pass2", "consolidate", "all"],
        help="stage to run (default: pass1, same behavior as before)",
    )
    parser.add_argument(
        "--retry-errors",
        action="store_true",
        help="in pass2, retry the DOIs that ended up with status=error in the cache",
    )
    args = parser.parse_args()

    if args.stage in ("pass1", "all"):
        run_pass1()
    if args.stage in ("pass2", "all"):
        run_pass2(retry_errors=args.retry_errors)
    if args.stage in ("consolidate", "all"):
        run_consolidate()


if __name__ == "__main__":
    main()
