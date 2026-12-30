"""Build the official project presentation PDF from committed reports.

Usage:
    python scripts/build_presentation.py

Output:
    projects/Online-Retail-Customer-Segmentation/reports/presentation.pdf
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "projects" / "Online-Retail-Customer-Segmentation"
REPORTS = PROJECT / "reports"

ACCENT = "#2563eb"
ACCENT_SOFT = "#dbeafe"
INK = "#111827"
GRAY = "#6b7280"
LIGHT = "#f3f4f6"
W, H = 13.333, 7.5  # 16:9 in inches


def slide_base(fig: plt.Figure, title: str, subtitle: str = "") -> None:
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 9)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 8.6), 16, 0.4, facecolor=ACCENT))
    ax.text(0.6, 8.0, title, fontsize=26, fontweight="bold", color=INK, va="center")
    if subtitle:
        ax.text(0.6, 7.45, subtitle, fontsize=13, color=GRAY, va="center")
    ax.text(15.4, 0.35, "Vikas · Vikas79-gif", fontsize=9, color=GRAY, ha="right")
    return ax


def text_block(ax, x, y, lines, fontsize=13, color=INK, line_spacing=1.5, weight="normal"):
    for i, line in enumerate(lines):
        ax.text(x, y - i * line_spacing * fontsize / 100, line, fontsize=fontsize,
                color=color, va="top", fontweight=weight)


def kpi_card(ax, x, y, value, label):
    ax.add_patch(Rectangle((x, y), 3.4, 2.0, facecolor=ACCENT_SOFT, edgecolor="none"))
    ax.text(x + 1.7, y + 1.35, value, fontsize=24, fontweight="bold", color=ACCENT, ha="center")
    ax.text(x + 1.7, y + 0.55, label, fontsize=10.5, color=INK, ha="center")


def make_deck() -> Path:
    m = json.loads((REPORTS / "metrics.json").read_text(encoding="utf-8"))
    dq, sel, segs = m["data_quality"], m["model_selection"], m["segment_profiles"]
    pdf = PdfPages(REPORTS / "presentation.pdf")
    fig = plt.Figure(figsize=(W, H), dpi=100)

    # ---- 1. Title ----
    slide_base(fig, "", "")
    ax = fig.axes[0]
    ax.add_patch(Rectangle((0, 4.0), 16, 4.6, facecolor=ACCENT, edgecolor="none"))
    ax.text(8, 6.6, "Online Retail Customer Segmentation", fontsize=34,
            fontweight="bold", color="white", ha="center")
    ax.text(8, 5.9, "Auditable RFM segmentation over 541,909 UCI Online Retail transactions",
            fontsize=15, color="#dbeafe", ha="center")
    ax.text(8, 5.0, "Dec 2010 – Dec 2011  ·  Python / scikit-learn / Jupyter",
            fontsize=12, color="#bfdbfe", ha="center")
    ax.text(8, 2.8, "Prepared by Vikas", fontsize=18, fontweight="bold", color=INK, ha="center")
    ax.text(8, 2.2, "github.com/Vikas79-gif/Online-Retail-Customer-Segmentation",
            fontsize=11, color=GRAY, ha="center")
    ax.text(8, 0.8, "Status: executed and validated — all artifacts checksummed", fontsize=10,
            color=GRAY, ha="center")
    pdf.savefig(fig); fig.clear()

    # ---- 2. Business problem & decision ----
    slide_base(fig, "Business problem", "For an e-commerce CRM / retention analyst")
    ax = fig.axes[0]
    kpi_card(ax, 0.7, 3.4, "541,909", "source transactions")
    kpi_card(ax, 4.8, 3.4, "4,338", "customers segmented")
    kpi_card(ax, 8.9, 3.4, "2", "stable RFM segments")
    text_block(ax, 0.8, 6.6, [
        "Decision supported:",
        "Design differentiated retention and reactivation experiments without sensitive profiling.",
        "",
        "Key challenge: explicit treatment of cancellations, returns, duplicates, and missing customer IDs.",
    ], fontsize=13, line_spacing=1.7)
    text_block(ax, 0.8, 2.9, [
        "Not in scope: causality claims, production readiness, discriminatory pricing, credit decisions, sensitive profiling.",
    ], fontsize=11, color=GRAY)
    pdf.savefig(fig); fig.clear()

    # ---- 3. Data cleaning funnel ----
    slide_base(fig, "Data quality pipeline", "541,909 source rows → 392,692 valid purchase rows")
    ax = fig.axes[0]
    funnel = [
        ("Source rows", dq["source_rows"], INK),
        ("− exact duplicates", dq["exact_duplicates_excluded"], GRAY),
        ("− cancelled invoices", dq["cancelled_rows"], GRAY),
        ("− missing customer ID", dq["rows_missing_customer_id"], GRAY),
        ("Valid purchase rows", dq["valid_purchase_rows"], ACCENT),
    ]
    y = 6.3
    for label, count, color in funnel:
        wbar = max(3.0, 8.5 * (count / dq["source_rows"]))
        ax.add_patch(Rectangle((1.0, y), wbar, 0.72,
                                facecolor=ACCENT_SOFT if color is not GRAY else LIGHT, edgecolor="none"))
        ax.text(1.25, y + 0.36, f"{label:22s}  {count:>10,}", fontsize=13,
                color=color, va="center", fontweight="bold" if color is not GRAY else "normal")
        y -= 1.15
    text_block(ax, 10.5, 6.3, [
        "24.9% of rows lack a CustomerID and are",
        "excluded by design (no guest purchases).",
        "",
        "Every cleaning rule is explicit in",
        "src/analysis.py; row impacts are saved in",
        "reports/tables/cleaning_funnel.csv",
    ], fontsize=11, color=GRAY, line_spacing=1.5)
    pdf.savefig(fig); fig.clear()

    # ---- 4. Methodology ----
    slide_base(fig, "Methodology", "Reusable pipeline in src/analysis.py; the notebook executes the same implementation")
    ax = fig.axes[0]
    steps = [
        ("1", "Transaction cleaning", "explicit duplicate / cancellation /\nreturn / missing-ID rules"),
        ("2", "Customer-level RFM", "recency days, unique purchase\ninvoices, net positive revenue"),
        ("3", "Feature scaling", "log1p + standardization"),
        ("4", "Model comparison", "K-means vs Gaussian mixture,\nK = 2–7, internal metrics"),
        ("5", "Validation", "seed-stability ARI, outlier\nsensitivity, PCA evidence"),
        ("6", "Segment profiles", "evidence-based naming +\nrevenue attribution"),
    ]
    x, y = 0.8, 4.6
    for i, (n, head, body) in enumerate(steps):
        col, row = i % 3, i // 3
        bx, by = x + col * 4.9, y - row * 2.6
        ax.add_patch(Rectangle((bx, by), 4.4, 2.1, facecolor=LIGHT, edgecolor="none"))
        ax.text(bx + 0.3, by + 1.7, n, fontsize=20, fontweight="bold", color=ACCENT)
        ax.text(bx + 1.1, by + 1.7, head, fontsize=14, fontweight="bold", color=INK)
        ax.text(bx + 0.3, by + 0.95, body, fontsize=10, color=GRAY, va="top")
    text_block(ax, 0.8, 1.5, [
        "Selection rule: composite rank among K-means candidates with smallest segment ≥ 5% and seed ARI ≥ 0.80.",
    ], fontsize=11, color=GRAY)
    pdf.savefig(fig); fig.clear()

    # ---- 5. Model selection ----
    slide_base(fig, "Model selection", "Internal metrics across K = 2–7 (K-means vs Gaussian mixture)")
    ax = fig.axes[0]
    table = [
        ("K", "K-means silh.", "K-means ARI", "GMM silh."),
        ("2  ✓", "0.432", "0.999", "0.289"),
        ("3", "0.337", "0.997", "0.260"),
        ("4", "0.337", "0.970", "0.173"),
        ("5", "0.316", "0.944", "0.155"),
        ("6", "0.312", "0.956", "0.123"),
        ("7", "0.309", "0.994", "0.099"),
    ]
    ty = 6.0
    for r_i, row in enumerate(table):
        bg = ACCENT_SOFT if "✓" in row[0] else (LIGHT if r_i % 2 else "white")
        ax.add_patch(Rectangle((1.2, ty - 0.55), 7.0, 0.62, facecolor=bg, edgecolor="none"))
        for c_i, cell in enumerate(row):
            ax.text(1.8 + c_i * 1.85, ty - 0.24, cell, fontsize=12,
                    color=INK, ha="center", va="center",
                    fontweight="bold" if ("✓" in row[0] and c_i == 0) else "normal")
        ty -= 0.62
    text_block(ax, 9.3, 6.0, [
        "Selected: K = 2 (K-means)",
        "",
        f"Silhouette  {sel['selected_silhouette']:.3f}",
        f"Seed ARI    {sel['selected_seed_stability_ari']:.3f}",
        "Winsorized (p99) ARI: 0.985",
        "→ result is stable to seed",
        "  and to extreme values",
    ], fontsize=12, line_spacing=1.7)
    pdf.savefig(fig); fig.clear()

    # ---- 6. Segments ----
    slide_base(fig, "The two segments", "4,338 customers, named from evidence")
    ax = fig.axes[0]
    for i, s in enumerate(segs):
        bx = 0.8 + i * 6.7
        ax.add_patch(Rectangle((bx, 1.6), 6.0, 4.6, facecolor=LIGHT, edgecolor="none"))
        ax.text(bx + 3.0, 5.7, s["segment_name"], fontsize=15, fontweight="bold",
                color=ACCENT, ha="center")
        text_block(ax, bx + 0.6, 5.1, [
            f"Customers:          {s['customers']:,}  ({s['portfolio_share']*100:.0f}% of customers)",
            f"Median recency:     {s['median_recency']:.0f} days",
            f"Median frequency:   {s['median_frequency']:.0f} purchases",
            f"Median monetary:    £{s['median_monetary']:,.0f}",
            f"Total revenue:      £{s['total_revenue']:,.0f}",
        ], fontsize=13, line_spacing=1.9)
        ax.text(bx + 0.6, 2.0,
                "Revenue engine — protect" if "loyal" in s["segment_name"] else "Reactivation pool",
                fontsize=11, fontweight="bold", color=GRAY)
    text_block(ax, 0.8, 0.9, [
        "The loyal segment is ~38% of customers but drives ~88% of revenue.",
    ], fontsize=11, color=GRAY)
    pdf.savefig(fig); fig.clear()

    # ---- 7. Evidence figures ----
    for fname, caption in [
        ("online_retail_segmentation_evidence.png", "Primary evidence: cleaning funnel · stability · PCA · profiles"),
        ("rfm_cluster_projection.png", "PCA projection of log-scaled RFM features with K = 2 overlay"),
    ]:
        slide_base(fig, "Evidence", caption)
        ax = fig.axes[0]
        img = plt.imread(REPORTS / "figures" / fname)
        ax.imshow(img, aspect="auto", extent=[0.7, 15.3, 0.6, 6.6], interpolation="nearest")
        pdf.savefig(fig); fig.clear()

    # ---- 8. Recommendations & limits ----
    slide_base(fig, "What to do with it", "Business recommendations and responsible-use guardrails")
    ax = fig.axes[0]
    text_block(ax, 0.8, 6.6, [
        "Recommended actions",
        "  1. Prioritize a controlled retention experiment for the 1,666 high-value loyal customers.",
        "  2. Build a reactivation campaign for the 2,672 occasional customers (median 96 days since last purchase).",
        "  3. Keep the committed baseline: re-run on current data with a pre-specified metric before scaling.",
    ], fontsize=13, line_spacing=1.8)
    ax.add_patch(Rectangle((0.8, 0.9), 14.6, 2.2, facecolor=LIGHT, edgecolor="none"))
    text_block(ax, 1.2, 2.75, [
        "Guardrails",
        "Segments describe historical behavior only — no causality, no production readiness claimed.",
        "Must not support discriminatory pricing, credit decisions, or sensitive profiling.",
    ], fontsize=11.5, color=GRAY, line_spacing=1.6)
    pdf.savefig(fig); fig.clear()

    # ---- 9. Reproduce ----
    slide_base(fig, "Reproduce it yourself", "Everything above regenerates from the committed data in ~100 s")
    ax = fig.axes[0]
    ax.add_patch(Rectangle((0.8, 1.6), 14.6, 4.4, facecolor=LIGHT, edgecolor="none"))
    text_block(ax, 1.3, 5.5, [
        "python -m pip install -r requirements.txt",
        "",
        "python projects/Online-Retail-Customer-Segmentation/src/analysis.py",
        "python scripts/execute_notebooks.py --project Online-Retail-Customer-Segmentation",
        "",
        "Jupyter:  open notebooks/01_end_to_end_analysis.ipynb  →  Run All Cells",
    ], fontsize=14, line_spacing=1.7)
    text_block(ax, 0.8, 0.9, [
        "Expected: PASS + refreshed reports/metrics.json, tables, figures ·  Author: Vikas (Vikas79-gif)",
    ], fontsize=11, color=GRAY)
    pdf.savefig(fig)

    pdf.close()
    return REPORTS / "presentation.pdf"


if __name__ == "__main__":
    out = make_deck()
    print(f"OK  {out}  ({out.stat().st_size:,} bytes)")
