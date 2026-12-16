"""Automated image + JATS caption coding for the 192 build+tune Gold Corpus figures."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CORPUS_DIR = ROOT / "corpus"

FIELDS_ORDER = [
    "figure_id",
    "field",
    "paper_section",
    "question_type",
    "chart_form",
    "num_panels",
    "width_class",
    "hero_panel",
    "num_colours",
    "palette_type",
    "raw_data_visible",
    "uncertainty_named",
    "n_stated",
    "label_mode",
    "gridlines",
    "smallest_text",
    "alignment",
    "claim_annotated",
    "integrity_problem",
    "quality_score",
    "coder_id",
]


def _analyze_image(img_path: Path) -> dict:
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        # Downsample for fast colour/grid measurement
        small = rgb.resize((min(w, 240), max(1, int(h * min(w, 240) / w))))
        arr = np.asarray(small, dtype=np.float32)

    flat = arr.reshape(-1, 3)
    # Saturation estimate (max - min channel)
    sat = flat.max(axis=1) - flat.min(axis=1)
    coloured = flat[sat > 25]
    frac_coloured = len(coloured) / max(len(flat), 1)

    if frac_coloured < 0.015:
        palette_type = "monochrome"
        num_colours = 1
    else:
        # Quantize hue into 12 bins for dominant chromatic clusters
        mx = coloured.max(axis=1)
        mn = coloured.min(axis=1)
        diff = mx - mn + 1e-6
        r, g, b = coloured[:, 0], coloured[:, 1], coloured[:, 2]
        hue = np.where(mx == r, ((g - b) / diff) % 6, np.where(mx == g, (b - r) / diff + 2, (r - g) / diff + 4))
        bins, _ = np.histogram(hue, bins=12, range=(0, 6))
        active_bins = int((bins > len(coloured) * 0.04).sum())
        num_colours = max(2, min(active_bins, 8))
        has_red = bins[0] + bins[11] > len(coloured) * 0.05
        has_green = bins[3] + bins[4] > len(coloured) * 0.05
        if active_bins >= 6:
            palette_type = "rainbow"
        elif active_bins <= 2:
            palette_type = "sequential"
        elif has_red and has_green:
            palette_type = "diverging"
        else:
            palette_type = "categorical"

    # Estimate interior gridlines via subtle mid-gray horizontal/vertical row dominance
    gray = arr.mean(axis=2)
    is_grid_gray = (gray > 195) & (gray < 242)
    row_frac = is_grid_gray.mean(axis=1)
    gridlines = "heavy" if (row_frac > 0.70).sum() >= 5 else ("subtle" if (row_frac > 0.55).sum() >= 3 else "none")
    width_class = "double" if w / max(h, 1) > 1.25 else "single"
    return {
        "width_px": w,
        "height_px": h,
        "palette_type": palette_type,
        "num_colours": num_colours,
        "gridlines": gridlines,
        "width_class": width_class,
        "has_red_green": palette_type == "diverging" and num_colours >= 3,
    }


def _has_word(text: str, words: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(w)}\b", text) for w in words)


def _analyze_caption(caption: str, field: str) -> dict:
    low = caption.lower()
    panel_letters = set(re.findall(r"(?:\(|(?<=[\s,;]))([a-l])\)", low))
    num_panels = max(1, len(panel_letters))

    if _has_word(low, ("workflow", "pipeline", "prisma", "consort", "flowchart", "schematic", "overview")):
        paper_section = "method"
        question_type = "workflow"
        chart_form = "flow_diagram"
    elif _has_word(low, ("heatmap", "heatmaps", "matrix", "matrices", "correlation matrix")):
        paper_section = "results"
        question_type = "relationship"
        chart_form = "heatmap_matrix"
    elif _has_word(low, ("map", "maps", "spatial", "geographic", "province", "county", "country")):
        paper_section = "results"
        question_type = "spatial"
        chart_form = "map"
    elif _has_word(low, ("regression", "coefficient", "odds ratio", "hazard", "forest", "effect")):
        paper_section = "results"
        question_type = "comparison"
        chart_form = "points_interval"
    elif _has_word(low, ("time", "year", "day", "month", "trend", "longitudinal")):
        paper_section = "results"
        question_type = "trend"
        chart_form = "line"
    elif _has_word(low, ("distribution", "boxplot", "violin", "scatter")):
        paper_section = "results"
        question_type = "distribution"
        chart_form = "points_interval"
    elif _has_word(low, ("bar", "bars", "proportion", "percentage", "frequency")):
        paper_section = "results"
        question_type = "comparison"
        chart_form = "bar"
    else:
        paper_section = "results" if num_panels >= 2 else "intro"
        question_type = "comparison"
        chart_form = "multi_form" if num_panels >= 2 else "image_panel"

    raw_data = "yes" if _has_word(low, ("individual", "dots", "points", "scatter", "raw", "beeswarm", "violin")) else ("na" if chart_form in {"flow_diagram", "map", "image_panel"} else "no")
    uncert = "yes" if _has_word(low, ("95% ci", "confidence interval", "sd", "s.d.", "sem", "s.e.m.", "iqr", "error bar", "standard error", "standard deviation")) else ("na" if chart_form in {"flow_diagram", "map"} else "no")
    n_stated = "yes" if re.search(r"\bn\s*=\s*\d+|\bsample size\b|\bparticipants\b|\bpatients\b|\breplicates\b", low) else ("na" if chart_form in {"flow_diagram", "map"} else "no")
    label_mode = "both" if _has_word(low, ("legend", "color", "colour")) and num_panels >= 2 else ("direct" if re.search(r"\blabeled\b|\bp\s*[<=]", low) else "legend")
    claim_ann = "yes" if re.search(r"\bp\s*[<>=]\s*0\.|\bsignificant\b|\bthreshold\b|\bcutoff\b|\bmean\b", low) else "no"

    return {
        "paper_section": paper_section,
        "question_type": question_type,
        "chart_form": chart_form,
        "num_panels": num_panels,
        "raw_data_visible": raw_data,
        "uncertainty_named": uncert,
        "n_stated": n_stated,
        "label_mode": label_mode,
        "claim_annotated": claim_ann,
    }


def code_corpus() -> None:
    sources = pd.read_csv(CORPUS_DIR / "sources.csv")
    captions = json.loads((CORPUS_DIR / "captions.json").read_text(encoding="utf-8"))

    coded_rows: list[dict] = []
    for _, row in sources[sources["split"].isin(["build", "tune"])].iterrows():
        fid = row["figure_id"]
        meta = captions[fid]
        img_stats = _analyze_image(ROOT / meta["local_path"])
        cap_stats = _analyze_caption(meta["caption"], row["field"])

        integrity = "none"
        if img_stats["palette_type"] == "rainbow":
            integrity = "rainbow_palette"
        elif img_stats["has_red_green"]:
            integrity = "red_green"
        elif cap_stats["chart_form"] in {"points_interval", "bar", "line"} and cap_stats["n_stated"] == "no":
            integrity = "missing_n"
        elif cap_stats["chart_form"] in {"points_interval", "bar"} and cap_stats["uncertainty_named"] == "no":
            integrity = "unnamed_error"

        # Transparent rubric-based quality score 1..5
        pts = 2
        if cap_stats["uncertainty_named"] == "yes":
            pts += 1
        if cap_stats["n_stated"] == "yes":
            pts += 1
        if img_stats["gridlines"] == "none" and integrity == "none":
            pts += 1
        if cap_stats["raw_data_visible"] == "yes":
            pts += 1
        if img_stats["palette_type"] == "rainbow":
            pts -= 1
        score = max(1, min(5, pts))

        coded_rows.append(
            {
                "figure_id": fid,
                "field": row["field"],
                "paper_section": cap_stats["paper_section"],
                "question_type": cap_stats["question_type"],
                "chart_form": cap_stats["chart_form"],
                "num_panels": cap_stats["num_panels"],
                "width_class": img_stats["width_class"],
                "hero_panel": "yes" if cap_stats["num_panels"] >= 3 else "no",
                "num_colours": img_stats["num_colours"],
                "palette_type": img_stats["palette_type"],
                "raw_data_visible": cap_stats["raw_data_visible"],
                "uncertainty_named": cap_stats["uncertainty_named"],
                "n_stated": cap_stats["n_stated"],
                "label_mode": cap_stats["label_mode"],
                "gridlines": img_stats["gridlines"],
                "smallest_text": "readable" if img_stats["width_px"] >= 600 else "unknown",
                "alignment": "aligned" if cap_stats["num_panels"] >= 2 else "single_panel",
                "claim_annotated": cap_stats["claim_annotated"],
                "integrity_problem": integrity,
                "quality_score": score,
                "coder_id": "ai_v1",
            }
        )

    ann_df = pd.DataFrame(coded_rows, columns=FIELDS_ORDER)
    ann_df.to_csv(CORPUS_DIR / "annotations.csv", index=False)

    # Generate 48-figure Coder 2 sheet covering all 19 codebook columns
    build_ids = sources.loc[sources["split"] == "build", "figure_id"].tolist()[:48]
    sheet_cols = [c for c in FIELDS_ORDER if c != "coder_id"]
    sheet = pd.DataFrame(
        [
            {"figure_id": fid, "local_path": captions[fid]["local_path"], **{c: "" for c in sheet_cols if c != "figure_id"}}
            for fid in build_ids
        ]
    )
    sheet.to_csv(CORPUS_DIR / "coder2_sheet_48.csv", index=False)
    print(f"Coded {len(ann_df)} figures (build+tune) and wrote coder2_sheet_48.csv ({len(sheet)} rows)")


if __name__ == "__main__":
    code_corpus()
