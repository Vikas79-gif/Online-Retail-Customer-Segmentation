# Online Retail Customer Segmentation

> Auditable RFM customer segmentation over the UCI Online Retail dataset (541,909 transaction rows, Dec 2010 – Dec 2011). Executed, validated, and reproducible end to end.

**Author:** Vikas (Vikas79-gif)

---

## Executive summary

| Item | Detail |
|---|---|
| **Business question** | Create auditable customer profiles after explicit cancellation, return, duplicate, and missing-ID treatment |
| **Intended user** | E-commerce CRM / retention analyst |
| **Dataset** | 541,909 UCI Online Retail transaction rows, Dec 2010 – Dec 2011 (23.7 MB xlsx) |
| **Method** | Transaction cleaning → customer-level RFM → log scaling → K-means vs. Gaussian mixture → silhouette / Davies–Bouldin / Calinski–Harabasz + seed stability + outlier sensitivity → PCA evidence |
| **Verified result** | **4,338 customers segmented into 2 stable RFM groups** — silhouette 0.432, seed ARI 0.999 |
| **Decision supported** | Design differentiated retention and reactivation experiments without sensitive profiling |
| **Status** | ✅ Executed & validated — zero notebook errors, artifacts checksummed |

## The result at a glance

| Segment | Customers | Share of customers | Median recency | Median frequency | Median monetary | Total revenue |
|---|---:|---:|---:|---:|---:|---:|
| 🔵 **High-value loyal customers** | 1,666 | 38% | 16 days | 6 | £2,061 | £7.56 M |
| 🟢 **Occasional low-value customers** | 2,672 | 62% | 96 days | 1 | £363 | £1.32 M |

The loyal segment is the smaller group but drives ~88% of revenue — protect it. The occasional segment (median last purchase 96 days ago) is the reactivation pool.

**Primary evidence figure** (regenerated on every run):

![Primary evidence](projects/Online-Retail-Customer-Segmentation/reports/figures/online_retail_segmentation_evidence.png)

![RFM cluster projection](projects/Online-Retail-Customer-Segmentation/reports/figures/rfm_cluster_projection.png)

## Model selection

K-means was compared against a Gaussian mixture at K = 2–7, scored on silhouette, Davies–Bouldin, Calinski–Harabasz, seed-stability ARI, and minimum segment share.

**Selection rule:** composite rank among K-means candidates with a smallest segment ≥ 5% of customers and seed ARI ≥ 0.80.

| K | K-means silhouette | K-means seed ARI | GMM silhouette |
|---:|---:|---:|---:|
| **2** ✅ | **0.432** | **0.999** | 0.289 |
| 3 | 0.337 | 0.997 | 0.260 |
| 4 | 0.337 | 0.970 | 0.173 |
| 5 | 0.316 | 0.944 | 0.155 |
| 6 | 0.312 | 0.956 | 0.123 |
| 7 | 0.309 | 0.994 | 0.099 |

**Selected: K = 2** — silhouette 0.432, Davies–Bouldin 0.892, Calinski–Harabasz 4,367, seed ARI 0.999.
**Robustness:** winsorizing at the 99th percentile shifts assignments only marginally (ARI 0.985 vs. the primary run).

Full comparison: [`reports/tables/cluster_model_selection.csv`](projects/Online-Retail-Customer-Segmentation/reports/tables/cluster_model_selection.csv) · machine-readable: [`reports/metrics.json`](projects/Online-Retail-Customer-Segmentation/reports/metrics.json)

## Data pipeline

```
541,909 source rows
   − 5,268   exact duplicate rows
   − 9,288   cancelled transactions (returns)
   − 135,080 rows missing CustomerID
   − other invalid / non-purchase rows
─────────────────────────
 392,692 valid purchase rows
         → 4,338 customers → RFM features (log1p + standardize)
```

Cleaning rules are explicit in `src/analysis.py`; row impacts are saved in `reports/tables/cleaning_funnel.csv` and `reports/tables/data_quality.csv`.

## Pipeline workflow

The diagram below mirrors the executed notebook and `src/analysis.py`, from raw data to verified artifacts:

```mermaid
flowchart TD
    A["UCI Online Retail: 541,909 transaction rows (Dec 2010 – Dec 2011)"] --> B["Load xlsx + SHA-256 checksum validation"]
    B --> C["Data quality audit: 5,268 duplicates · 9,288 cancellations · 135,080 missing CustomerID"]
    C --> D["392,692 valid purchase rows"]
    D --> E["Customer-level RFM features: 4,338 customers"]
    E --> F["log1p + standardization"]
    F --> G["K-means, K = 2–7"]
    F --> H["Gaussian mixture, K = 2–7"]
    G --> I["Internal metrics: silhouette · Davies–Bouldin · Calinski–Harabasz"]
    H --> I
    I --> J["Seed stability ARI + outlier sensitivity"]
    J --> K["Selection: composite rank with smallest segment ≥ 5% and seed ARI ≥ 0.80"]
    K --> L["Selected model: K = 2 (silhouette 0.432, ARI 0.999)"]
    L --> M["PCA 2-D projection + evidence-based segment profiles"]
    M --> N["reports/: metrics.json · tables · figures"]
```

## Repository structure

```text
Online-Retail-Customer-Segmentation/
├── README.md                          ← this file
├── requirements.txt                   ← Python 3.12+ dependencies
├── scripts/
│   └── execute_notebooks.py           ← runs & persists notebook outputs
├── portfolio_lib/
│   └── reporting.py                   ← shared evidence/report helpers
└── projects/Online-Retail-Customer-Segmentation/
    ├── README.md                      ← full project documentation
    ├── PROJECT_SUMMARY.md             ← one-page review summary
    ├── Untitled.ipynb                 ← scratch notebook (can be deleted)
    ├── data/
    │   ├── online_retail.xlsx         ← source dataset (23.7 MB, checksummed)
    │   └── README.md                  ← provenance & local-file manifest
    ├── notebooks/
    │   └── 01_end_to_end_analysis.ipynb  ← executed end-to-end notebook
    ├── src/
    │   └── analysis.py                ← reusable pipeline (cleaning → RFM → clustering → evidence)
    └── reports/
        ├── metrics.json               ← verified headline metrics
        ├── figures/
        │   ├── online_retail_segmentation_evidence.png
        │   └── rfm_cluster_projection.png
        └── tables/
            ├── cleaning_funnel.csv
            ├── cluster_model_selection.csv
            ├── customer_segments.csv    ← all 4,338 per-customer assignments
            ├── data_quality.csv
            └── segment_profiles.csv
```

## Setup and run

Requires Python 3.12+ (also verified on 3.14):

```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2a. Run the pipeline directly
python projects/Online-Retail-Customer-Segmentation/src/analysis.py

# 2b. Re-execute the notebook and persist all cell outputs
python scripts/execute_notebooks.py --project Online-Retail-Customer-Segmentation
```

A successful run prints:

```
PASS projects\Online-Retail-Customer-Segmentation\notebooks\01_end_to_end_analysis.ipynb
```

and refreshes everything under `projects/Online-Retail-Customer-Segmentation/reports/` (tables, figures, `metrics.json`). Total runtime ≈ 100 s on a typical laptop.

### Run in Jupyter (interactive)

The notebook is the official interactive entry point: it imports and executes the same `src/analysis.py` implementation, so the Jupyter run and the CLI run always agree.

**Step 1 — Install and start JupyterLab** (one time):

```bash
python -m pip install jupyterlab
cd projects/Online-Retail-Customer-Segmentation
python -m jupyterlab
```

Then open the printed URL (e.g. `http://127.0.0.1:8888/lab?token=...`).

**Step 2 — Run the notebook:** open `notebooks/01_end_to_end_analysis.ipynb` and press **Run → Run All Cells**. The notebook is committed with outputs already filled in, so it reads as a finished report even without re-running.

**Step 3 — Watch the pipeline cell stream results** (~100 s):

| Notebook stage | What you see |
|---|---|
| Environment & data load | Python/library versions, xlsx size + SHA-256, sample rows |
| Pipeline | Cleaning stats: 541,909 → 392,692 valid rows, 4,338 customers |
| Data-quality table | Per-column missingness, cardinality, checksums |
| Model selection | K-means vs GMM table, selected K = 2 |
| Evidence | The 4-panel figure + cluster projection paint inline |
| Artifact log | Every report file with size + SHA-256 |
| Final self-check | `PASS: metrics status, figures, tables, and non-empty artifacts verified` |

```mermaid
flowchart TD
    S1["1. pip install jupyterlab"] --> S2["2. python -m jupyterlab (from project dir)"]
    S2 --> S3["3. Open notebooks/01_end_to_end_analysis.ipynb"]
    S3 --> S4["4. Run → Run All Cells (~100 s)"]
    S4 --> S5["5. Cell outputs stream live: checksums → cleaning → RFM → model table → figures"]
    S5 --> S6["6. Final self-check prints PASS"]
    S6 --> S7["7. artifacts refreshed in reports/ (metrics.json, tables, figures)"]
    S4 -. "or: read-only" .-> S8["8. committed outputs already filled in — no run needed"]
```

> Tip: the `.ipynb_checkpoints/` folder next to the notebook is Jupyter's autosave backup — it's git-ignored and safe to delete.

## Technologies & skills demonstrated

Python 3.12+ · pandas · NumPy · SciPy · scikit-learn · Matplotlib · OpenPyXL · joblib · Jupyter · data-quality engineering · unsupervised RFM segmentation · internal cluster validation · reproducibility (deterministic seeds, checksummed artifacts) · responsible interpretation.

## Contributors

All design, implementation, execution, and documentation in this repository.

| Name | GitHub | Contributions |
|---|---|---|
| **Vikas** | [Vikas79-gif](https://github.com/Vikas79-gif) | End-to-end pipeline, notebook, evidence reports, and this documentation |

**Contact:** vikasv@gmail.com

## Limitations and responsible use

- Segments describe **historical** purchasing behavior; they do not imply future behavior or causality.
- Internal cluster metrics are descriptive evidence — **not** proof of objectively real groups.
- 24.9% of transaction rows lack a CustomerID and are excluded by design (no guest purchases).
- **Must not** support discriminatory pricing, credit decisions, or sensitive profiling.
- No code license is distributed with this repository; dataset terms (UCI) must be reviewed before redistribution.

## Review order

1. This file → project [`README`](projects/Online-Retail-Customer-Segmentation/README.md) for the full audit trail
2. Primary figure + comparison table above
3. Executed notebook: [`01_end_to_end_analysis.ipynb`](projects/Online-Retail-Customer-Segmentation/notebooks/01_end_to_end_analysis.ipynb)
4. Source: [`src/analysis.py`](projects/Online-Retail-Customer-Segmentation/src/analysis.py)
5. Machine-readable: [`reports/metrics.json`](projects/Online-Retail-Customer-Segmentation/reports/metrics.json)
