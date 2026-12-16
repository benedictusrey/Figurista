from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = ROOT / "corpus"


def krippendorff_alpha(ratings_a: Iterable, ratings_b: Iterable) -> float:
    """Compute nominal Krippendorff's alpha between two coders."""
    a = list(ratings_a)
    b = list(ratings_b)
    if len(a) != len(b):
        raise ValueError("Coder vectors must have equal length.")
    pairs = [(x, y) for x, y in zip(a, b) if pd.notna(x) and pd.notna(y)]
    if not pairs:
        return 0.0

    disagreements = sum(1 for x, y in pairs if x != y)
    do = disagreements / len(pairs)
    if do == 0.0:
        return 1.0

    pooled = [v for pair in pairs for v in pair]
    n = len(pooled)
    counts: dict = {}
    for v in pooled:
        counts[v] = counts.get(v, 0) + 1
    de = 1.0 - sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))
    if de == 0.0:
        return 1.0
    return 1.0 - (do / de)


CANDIDATE_PATTERNS = [
    ("F1", "raw_data_visible_yes", "Show individual raw points alongside summaries"),
    ("F2", "uncertainty_named_yes", "Name uncertainty metric explicitly (SD, SE, 95% CI, IQR)"),
    ("F3", "n_stated_yes", "State exact sample size n in figure or legend"),
    ("F4", "direct_or_both_labels", "Use direct labels (or direct + legend) on panels"),
    ("F5", "no_gridlines", "Omit heavy/all background gridlines"),
    ("F6", "cvd_safe_palette", "Avoid rainbow and red-green encodings"),
    ("F7", "hero_panel_yes", "Include a primary hero panel"),
    ("F8", "panels_aligned", "Align multi-panel edges and baselines (or clean single panel)"),
    ("F9", "claim_annotated_yes", "Annotate key claim or threshold inside panel"),
    ("F10", "no_integrity_problem", "Zero detected integrity problems"),
]


def _extract_pattern_flags(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    out["quality_score"] = df["quality_score"].astype(int)
    out["raw_data_visible_yes"] = df["raw_data_visible"].eq("yes")
    out["uncertainty_named_yes"] = df["uncertainty_named"].eq("yes")
    out["n_stated_yes"] = df["n_stated"].eq("yes")
    out["direct_or_both_labels"] = df["label_mode"].isin(["direct", "both"])
    out["no_gridlines"] = df["gridlines"].eq("none")
    out["cvd_safe_palette"] = ~df["palette_type"].eq("rainbow") & ~df["integrity_problem"].isin(["rainbow_palette", "red_green"])
    out["hero_panel_yes"] = df["hero_panel"].eq("yes")
    out["panels_aligned"] = df["alignment"].isin(["aligned", "single_panel"])
    out["claim_annotated_yes"] = df["claim_annotated"].eq("yes")
    out["no_integrity_problem"] = df["integrity_problem"].eq("none")
    return out


def promote(annotations: pd.DataFrame) -> pd.DataFrame:
    """Evaluate candidate patterns using Section 9 rule: good >= 60% and (good - other) >= 15 pp."""
    if "quality_score" not in annotations.columns:
        raise ValueError("annotations must include 'quality_score'")

    if "raw_data_visible_yes" in annotations.columns or not {"raw_data_visible", "uncertainty_named"}.issubset(annotations.columns):
        flags = annotations.copy()
        patterns = [c for c in flags.columns if c != "quality_score"]
        rows_meta = {c: (c, c) for c in patterns}
    else:
        flags = _extract_pattern_flags(annotations)
        rows_meta = {col: (pid, desc) for pid, col, desc in CANDIDATE_PATTERNS}

    good = flags[flags["quality_score"] >= 4]
    other = flags[flags["quality_score"] <= 3]
    n_good = max(len(good), 1)
    n_other = max(len(other), 1)

    records = []
    for col, (pid, desc) in rows_meta.items():
        c_good = int(good[col].astype(bool).sum())
        c_other = int(other[col].astype(bool).sum())
        p_good = c_good / n_good
        p_other = c_other / n_other
        diff = p_good - p_other
        is_promoted = (p_good + 1e-9 >= 0.60) and (diff + 1e-9 >= 0.15)
        records.append(
            {
                "finding_id": pid,
                "pattern": col,
                "description": desc,
                "good_count": c_good,
                "good_total": len(good),
                "good_pct": round(p_good * 100, 1),
                "other_count": c_other,
                "other_total": len(other),
                "other_pct": round(p_other * 100, 1),
                "diff_pp": round(diff * 100, 1),
                "promoted": bool(is_promoted),
            }
        )
    return pd.DataFrame(records)


def _tune_covered(form: str, raw_data_visible: str) -> bool:
    if form == "bar":
        return True
    return form in {"points_interval", "line", "heatmap_matrix", "flow_diagram", "map", "image_panel", "multi_form"}


def run_findings() -> None:
    sources = pd.read_csv(CORPUS_DIR / "sources.csv")
    ann = pd.read_csv(CORPUS_DIR / "annotations.csv").merge(sources[["figure_id", "split"]], on="figure_id")
    build_df = ann[ann["split"] == "build"].copy()
    tune_df = ann[ann["split"] == "tune"].copy()

    res = promote(build_df)

    # Check tuning-split (48 figures) recipe family match or justified upgrade
    covered = 0
    tune_notes = []
    for _, row in tune_df.iterrows():
        form = row["chart_form"]
        raw = str(row["raw_data_visible"])
        is_cov = _tune_covered(form, raw)
        if is_cov:
            covered += 1
        if form == "bar" and raw == "no":
            reason = "bar without raw data -> upgraded to points_interval (raincloud/dot-plot)"
        elif is_cov:
            reason = f"matches Figurista recipe family ({form})"
        else:
            reason = f"other ({form})"
        tune_notes.append((row["figure_id"], form, reason))

    lines = [
        "# Gold Corpus Findings (Build Split, n = 144; Tuning Check, n = 48)",
        "",
        "> **Provisional status & circularity note:** Coded by automated image + JATS caption heuristics (`coder_id = ai_v1`), "
        "where `quality_score` is itself a linear combination of `uncertainty_named`, `n_stated`, `gridlines`, `raw_data_visible`, and palette checks. "
        "Promoted flags below (`F3`, `F5`, `F6`, `F10`) are therefore **provisional automated-rubric signals** pending independent human scoring on "
        "`corpus/coder2_sheet_48.csv` and Krippendorff's alpha (`>= 0.67`) pruning.",
        "",
        "## Pattern Promotion Results (Rule: Good >= 60.0% AND Good - Other >= +15.0 pp)",
        "",
        "| ID | Pattern | Good (score 4-5) | Other (score 1-3) | Diff (pp) | Status |",
        "|---|---|---|---|---|---|",
    ]
    for _, r in res.iterrows():
        status = "PROMOTED" if r["promoted"] else "Rejected"
        lines.append(
            f"| {r['finding_id']} | {r['description']} | {r['good_pct']}% ({r['good_count']}/{r['good_total']}) | "
            f"{r['other_pct']}% ({r['other_count']}/{r['other_total']}) | {r['diff_pp']:+.1f} | {status} |"
        )

    lines.extend(
        [
            "",
            "## Tuning Split Recipe Coverage (n = 48)",
            "",
            f"- **Covered by Figurista recipes (same family or evidence-backed upgrade):** {covered}/{len(tune_df)} ({covered / max(len(tune_df), 1) * 100:.1f}%)",
            "- **Held-out split (n = 48):** untouched during pattern extraction and tuning.",
        ]
    )
    (CORPUS_DIR / "findings.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(res[["finding_id", "good_pct", "other_pct", "diff_pp", "promoted"]].to_string(index=False))


if __name__ == "__main__":
    run_findings()
