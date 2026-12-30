# Online Retail Customer Segmentation

Auditable RFM customer segmentation over the UCI Online Retail dataset (541,909 transaction rows, Dec 2010 – Dec 2011).

## Project

- `projects/Online-Retail-Customer-Segmentation/` — data, notebook, source, and reports
  - `data/online_retail.xlsx` — source dataset
  - `src/analysis.py` — reusable pipeline (cleaning → RFM → clustering → evidence)
  - `notebooks/01_end_to_end_analysis.ipynb` — executed end-to-end notebook
  - `reports/` — metrics.json, tables, figures

## Setup and Run

Requires Python 3.12+ with:

```bash
python -m pip install -r requirements.txt
```

Run the pipeline:

```bash
python projects/Online-Retail-Customer-Segmentation/src/analysis.py
```

Re-execute and persist the notebook outputs:

```bash
python scripts/execute_notebooks.py --project Online-Retail-Customer-Segmentation
```

Results: 4,338 customers segmented into 2 stable RFM groups (silhouette 0.432, seed stability ARI 0.999). See `projects/Online-Retail-Customer-Segmentation/reports/metrics.json` and the project [README](projects/Online-Retail-Customer-Segmentation/README.md).
