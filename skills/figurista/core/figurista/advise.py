"""Deterministic read-only data profiler and From Data to Viz / Wilke / Datawrapper design router."""
from __future__ import annotations

import csv
import io
import json
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from figurista.profiles import Profile, load_profile

_BINARY_EXTS = {
    ".npy", ".npz", ".png", ".jpg", ".jpeg", ".tiff", ".tif",
    ".pdf", ".svg", ".eps", ".xlsx", ".xls", ".parquet", ".zip",
}
_MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none", "."}
_PII_RE = re.compile(r"(?:^|_)(?:email|mail|phone|tel|ssn|address|street|name|dob|birth|patient_name|ip)(?:$|_)", re.I)
_ID_RE = re.compile(r"(?:^|_)(?:id|subject|patient|participant|respondent|country|unit|cell_id)(?:$|_)", re.I)
_TIME_RE = re.compile(r"(?:^|_)(?:year|date|time|month|day|period|rel_time|follow_up|years)(?:$|_)", re.I)
_LIKERT_TOKENS = {
    "too little", "about right", "too much",
    "strongly disagree", "disagree", "neutral", "agree", "strongly agree",
    "never", "rarely", "sometimes", "often", "always",
}


@dataclass(frozen=True)
class FigureAdvice:
    dataset: str
    n_rows: int
    n_cols: int
    primary_form: str
    companion_panel: str | None
    playbook: str
    look: str
    mode: str
    width_slot: str
    height_mm: float
    primitives: list[str]
    journal_overrides: list[str]
    banned_patterns: list[str]
    hazards: list[str]
    brief_yaml: str

    def to_dict(self) -> dict:
        return asdict(self)


def _parse_float(s: str) -> float | None:
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def _skewness(arr: np.ndarray) -> float:
    if len(arr) < 4:
        return 0.0
    sd = float(np.std(arr, ddof=1))
    if sd <= 1e-12:
        return 0.0
    m = float(np.mean(arr))
    return float(np.mean(((arr - m) / sd) ** 3))


def _journal_overrides(prof: Profile) -> list[str]:
    notes: list[str] = [
        f"Widths(mm)={prof.widths_mm}",
        f"Fonts={prof.fonts}",
        f"Text(pt)={prof.text_pt[0]}..{prof.text_pt[1] or 'unbounded'}",
        f"Formats={prof.formats} (reject={prof.rejected_formats})",
    ]
    if prof.grayscale_required:
        notes.append("Grayscale required (use look='monochrome', ΔL* >= 15)")
    if prof.alt_text_required:
        notes.append("Must write non-empty <stem>.alt-text.md")
    forbids_low = " | ".join(prof.forbids).lower()
    if "gridline" in forbids_low:
        notes.append("Forbids background gridlines (ax.grid(False))")
    if "coloured text" in forbids_low or "colored text" in forbids_low:
        notes.append("Forbids colored text (use direct_labels(..., colored_text=False))")
    if "title inside" in forbids_low:
        notes.append("Forbids figure-level title inside plot (claim goes in caption)")
    return notes


def _read_table(path: Path, max_rows: int = 50_000) -> tuple[list[str], list[dict[str, str]], int, int]:
    if not path.is_file():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    if path.suffix.lower() in _BINARY_EXTS:
        raise ValueError(f"Unsupported binary file '{path.name}'; advise requires a CSV/TSV/TXT table.")
    delim = "\t" if path.suffix.lower() in {".tsv", ".txt"} else ","
    raw_text = path.read_text(encoding="utf-8-sig", errors="replace")
    # Skip GISTEMP-style unquoted banner lines where line 0 has zero delimiters and line 1 has delimiters
    head_lines = raw_text.splitlines(keepends=True)
    if len(head_lines) >= 2 and head_lines[0].count(delim) == 0 and '"' not in head_lines[0] and head_lines[1].count(delim) >= 1:
        raw_text = "".join(head_lines[1:])
    reader = csv.DictReader(io.StringIO(raw_text, newline=""), delimiter=delim)
    cols = [c.strip() for c in (reader.fieldnames or []) if c is not None]
    rows: list[dict[str, str]] = []
    total_rows = 0
    ragged_rows = 0
    for row in reader:
        total_rows += 1
        if None in row:
            ragged_rows += 1
        if len(rows) < max_rows:
            rows.append(
                {
                    k.strip(): (v.strip() if isinstance(v, str) else "")
                    for k, v in row.items()
                    if k is not None
                }
            )
    return cols, rows, total_rows, ragged_rows


def advise_dataset(path: Path, journal: str = "neutral", claim: str = "") -> FigureAdvice:
    """Inspect a tabular dataset read-only and return a concrete Figurista blueprint."""
    path = Path(path)
    prof = load_profile(journal)
    cols, rows, n_rows, ragged_rows = _read_table(path)
    n_cols = len(cols)
    cols_low = {c.lower(): c for c in cols}

    hazards: list[str] = []
    if ragged_rows > 0:
        hazards.append(f"Malformed CSV rows ({ragged_rows} row(s) had extra delimiter columns) -> verify column alignment")
    pii_cols = [c for c in cols if _PII_RE.search(c)]
    if pii_cols:
        hazards.append(f"PII-risk columns present (strip before plotting): {pii_cols}")

    missing_by_col: dict[str, int] = {}
    numeric_cols: list[str] = []
    cat_cols: list[str] = []
    likert_cols: list[str] = []
    skewed_cols: list[str] = []

    for c in cols:
        vals = [r.get(c, "") for r in rows]
        non_miss = [v for v in vals if v.lower() not in _MISSING_TOKENS]
        miss = len(vals) - len(non_miss)
        if miss > 0:
            missing_by_col[c] = miss
        if not non_miss or c in pii_cols:
            continue
        parsed = [_parse_float(v) for v in non_miss]
        nums = [v for v in parsed if v is not None]
        if len(nums) / len(non_miss) >= 0.9:
            arr = np.array(nums, dtype=float)
            uniq = len(set(nums))
            if _ID_RE.search(c) and uniq >= 2 and uniq < len(arr):
                hazards.append(f"Repeated observations detected in '{c}' ({len(arr)} rows across {uniq} units)")
            elif _ID_RE.search(c) and len(arr) >= 5 and uniq >= len(arr) * 0.95:
                continue
            elif uniq <= 6 and not _TIME_RE.search(c) and c.lower() not in {"rel_time", "status", "event"} and np.all((arr == np.floor(arr)) & (arr >= 0) & (arr <= 10)):
                cat_cols.append(c)
            else:
                numeric_cols.append(c)
                if abs(_skewness(arr)) >= 1.0:
                    skewed_cols.append(c)
        else:
            uniq = len(set(non_miss))
            low_vals = {v.lower() for v in non_miss}
            if low_vals & _LIKERT_TOKENS:
                likert_cols.append(c)
            elif _ID_RE.search(c) and uniq >= 2 and uniq < len(non_miss) * 0.95:
                hazards.append(f"Repeated unit ID '{c}' ({len(non_miss)} rows across {uniq} unique IDs)")
            elif _ID_RE.search(c) and len(non_miss) >= 5 and uniq >= len(non_miss) * 0.95:
                continue
            else:
                cat_cols.append(c)

    if missing_by_col:
        top_m = ", ".join(f"{k}={v}" for k, v in list(missing_by_col.items())[:4])
        hazards.append(f"Missing rows detected ({top_m}) -> disclose excluded n cleanly")
    if skewed_cols:
        hazards.append(f"Skewed distribution(s) {skewed_cols} -> avoid symmetric mean±SD bars; prefer median+IQR")

    min_group_n = n_rows
    card = 0
    if cat_cols:
        min_col = cat_cols[0]
        max_card_col = cat_cols[0]
        for cc in cat_cols:
            counts = Counter(r.get(cc, "") for r in rows if r.get(cc, "").lower() not in _MISSING_TOKENS)
            if not counts:
                continue
            c_len = len(counts)
            c_min = min(counts.values())
            if c_len > card:
                card = c_len
                max_card_col = cc
            if c_min < min_group_n:
                min_group_n = c_min
                min_col = cc
        if card > 0 and min_group_n <= 30:
            hazards.append(f"Small per-group sample size (min n = {min_group_n} <= 30) in '{min_col}'")
        if card > 5:
            hazards.append(f"High category count (k = {card} > 5) in '{max_card_col}' -> split to small multiples or highlight focal subset (spotlight)")
        long_cats = [
            str(k)
            for cc in cat_cols
            for k in {r.get(cc, "") for r in rows if r.get(cc, "").lower() not in _MISSING_TOKENS}
            if len(str(k)) > 20 or ("(" in str(k) and ")" in str(k) and len(str(k)) > 16)
        ]
        if long_cats:
            hazards.append("Long category labels (>20 chars) -> apply wrap_axis_labels() / set_wrapped_yticks() to preserve plot width")

    # Route using From Data to Viz + Wilke + Datawrapper + Rougier matrix
    looks_default = "monochrome" if prof.grayscale_required else ("editorial" if prof.name == "neutral" else "journal")
    mode_default = "editorial" if (prof.name == "neutral" and not any("title inside" in f.lower() for f in prof.forbids)) else "journal"

    if ("time" in cols_low or "years" in cols_low) and ("status" in cols_low or "event" in cols_low):
        primary_form = "Kaplan-Meier survival + 95% Greenwood CI + censoring ticks"
        companion = "Aligned Number-at-risk table (`aligned_table`, zero right overhang)"
        playbook = "recipes/scientific-distributions-trends.md"
        look = "monochrome" if prof.grayscale_required else "spotlight"
        mode = mode_default
        width_slot, height_mm = "double", 88.0
        prims = ["direct_labels", "aligned_table", "range_frame", "align_panel_labels"]
        banned = ["truncated y > 0 survival axis", "low-risk tail past adequate n", "colorless risk table"]
    elif likert_cols or any(k in cols_low for k in ("too little", "agree", "strongly_agree")):
        primary_form = "Centered diverging Likert horizontal bar + direct %"
        companion = "Right-aligned Net (Top − Bottom pp) summary column"
        playbook = "recipes/social-inference-surveys.md"
        look = "monochrome" if prof.grayscale_required else ("editorial" if prof.name == "neutral" else "journal")
        mode = mode_default
        width_slot, height_mm = "double", 74.0
        prims = ["ref_line", "halo_text", "range_frame", "editorial_header", "source_footer"]
        banned = ["negative % axis ticks (-60%)", "empty Missing=0% side panel", "0% line drawn over bar text"]
    elif "log2fc" in cols_low and ("padj" in cols_low or "pvalue" in cols_low or "fdr" in cols_low):
        primary_form = "Volcano scatter (−log10 FDR via mathtext >= 7.5pt) with quadrant callouts"
        companion = "Cohort-grouped Z-score heatmap with linked bold top hits"
        playbook = "recipes/scientific-omics-imaging.md"
        look = looks_default
        mode = "journal"
        width_slot, height_mm = "double", 90.0
        prims = ["ref_line", "place_callouts", "range_frame", "align_panel_labels", "typo"]
        banned = ["ASCII -log10 / Probe_ leaks", "rotated 2-char ticks", "unlinked volcano/heatmap IDs"]
    elif "estimate" in cols_low and ("ci_low" in cols_low or "ci_high" in cols_low):
        is_es = any(k in cols_low for k in ("rel_time", "event_time", "period"))
        if is_es:
            primary_form = "Event-study DiD path with 90%/95% CI + baseline/mean ref_line"
            companion = None
            look = "monochrome" if prof.grayscale_required else "spotlight"
            mode = mode_default
            prims = ["regime_band", "ref_line", "inline_top_unit", "range_frame", "editorial_header"]
        else:
            primary_form = "Layered 90%/95% CI forest/coefficient plot with block divider"
            companion = "Right-aligned decimal β (95% CI) `aligned_table`"
            look = looks_default
            mode = mode_default
            prims = ["ref_line", "aligned_table", "range_frame"]
        playbook = "recipes/social-inference-surveys.md"
        width_slot, height_mm = "double", 76.0
        banned = ["prop_cycle dashed CI whiskers", "mismatched marker/table emphasis", "unanchored ATT summary"]
    elif any(_TIME_RE.search(c) for c in cols) and len(numeric_cols) >= 1:
        if card > 5:
            primary_form = "Faceted small multiples (shared Y scale + light global ghost ref)"
        else:
            primary_form = "Multi-line trend + direct end-of-line labels (`direct_labels`)"
        companion = "Latest cross-section quantile/spread panel (`sharey=True`)" if card > 1 else None
        playbook = "recipes/scientific-distributions-trends.md"
        look = looks_default if card <= 5 else ("monochrome" if prof.grayscale_required else "spotlight")
        mode = mode_default
        width_slot, height_mm = "double", 86.0 if companion else 74.0
        prims = ["regime_band", "ref_line", "direct_labels", "place_callouts", "range_frame", "align_panel_labels"]
        banned = ["spaghetti >5 colored lines", "detached legend box", "ref_line overhanging labels"]
    elif len(numeric_cols) >= 8 and len(cat_cols) <= 2:
        primary_form = "Cohort-grouped Z-score heatmap / clustered matrix"
        companion = None
        playbook = "recipes/scientific-omics-imaging.md"
        look = looks_default
        mode = "journal"
        width_slot, height_mm = "double", 88.0
        prims = ["attach_colorbar", "align_panel_labels", "typo"]
        banned = ["detached colorbar", "unaligned heatmap/scatter baselines", "rainbow cmap"]
    elif len(cat_cols) >= 1 and len(numeric_cols) >= 1 and min_group_n <= 2:
        primary_form = "Sorted horizontal Cleveland dot / lollipop ranking"
        companion = None
        playbook = "recipes/social-inference-surveys.md"
        look = looks_default
        mode = mode_default
        width_slot, height_mm = "single", 68.0
        prims = ["set_wrapped_yticks", "halo_text", "ref_line", "range_frame"]
        banned = ["raincloud/KDE on n <= 2 summary rows", "pie/donut chart", "alphabetical bar chart"]
    elif len(cat_cols) >= 1 and len(numeric_cols) >= 1:
        if card > 8:
            primary_form = "Sorted horizontal dot/Cleveland or ridgeline distribution"
            companion = None
        else:
            primary_form = "Raincloud (clipped half-KDE + one-sided beeswarm + median/mean interval)"
            companion = "Shared-Y scatter + OLS 95% CI ribbon with marker-matched direct callouts" if len(numeric_cols) >= 2 else None
        playbook = "recipes/scientific-distributions-trends.md"
        look = looks_default
        mode = mode_default
        width_slot = "double" if companion else "single"
        height_mm = 76.0 if companion else 68.0
        prims = ["raincloud", "sig_bracket", "place_callouts", "range_frame", "align_panel_labels"]
        banned = ["bar+SE dynamite plot", "symmetric folded swarm dots", "wrong marker badges in legend/callouts"]
    elif len(numeric_cols) >= 2:
        primary_form = "Hexbin / 2D density contour (n > 500)" if n_rows > 500 else "Scatter + regression fit & 95% CI ribbon"
        companion = "Marginal 1D histograms/KDEs on shared GridSpec spines" if n_rows > 200 else None
        playbook = "recipes/scientific-distributions-trends.md"
        look = looks_default
        mode = mode_default
        width_slot, height_mm = ("double" if companion else "single"), 74.0
        prims = ["place_callouts", "ref_line", "range_frame"]
        banned = ["opaque overplotted scatter (n>500)", "3D scatter"]
    else:
        primary_form = "Sorted horizontal Cleveland dot / lollipop ranking"
        companion = None
        playbook = "recipes/social-inference-surveys.md"
        look = looks_default
        mode = mode_default
        width_slot, height_mm = "single", 68.0
        prims = ["halo_text", "range_frame"]
        banned = ["pie/donut chart", "alphabetical bar chart", "opaque white label boxes"]

    if prof.widths_mm and width_slot not in prof.widths_mm:
        width_slot = next(iter(prof.widths_mm))
    if any("title inside" in f.lower() for f in prof.forbids):
        prims = [p for p in prims if p != "editorial_header"]

    claim_txt = claim.strip() or f"<State concrete direction/magnitude supported by {path.name}>"
    brief_lines = [
        f"claim: {json.dumps(claim_txt)}",
        f"dataset: {json.dumps(path.name)}",
        f"n_rows: {n_rows}",
        f"primary_form: {json.dumps(primary_form)}",
        f"journal: {json.dumps(prof.name)}",
        f"look: {json.dumps(look)}",
        f"mode: {json.dumps(mode)}",
        f"width_slot: {json.dumps(width_slot)}",
        f"height_mm: {height_mm}",
    ]
    return FigureAdvice(
        dataset=path.name,
        n_rows=n_rows,
        n_cols=n_cols,
        primary_form=primary_form,
        companion_panel=companion,
        playbook=playbook,
        look=look,
        mode=mode,
        width_slot=width_slot,
        height_mm=height_mm,
        primitives=prims,
        journal_overrides=_journal_overrides(prof),
        banned_patterns=banned,
        hazards=hazards,
        brief_yaml="\n".join(brief_lines),
    )


def format_advice(adv: FigureAdvice) -> str:
    """Format FigureAdvice into a concise terminal/agent blueprint."""
    lines = [
        f"Figurista Blueprint | data={adv.dataset} ({adv.n_rows}x{adv.n_cols}) | look={adv.look} mode={adv.mode} width={adv.width_slot} ({adv.height_mm} mm)",
        f"  Primary form   : {adv.primary_form}",
        f"  Companion panel: {adv.companion_panel or 'None (single crisp focus)'}",
        f"  Playbook       : {adv.playbook}",
        f"  Primitives     : {', '.join(adv.primitives)}",
        f"  Avoid          : {'; '.join(adv.banned_patterns)}",
    ]
    if adv.hazards:
        lines.append("  Data hazards   : " + " | ".join(adv.hazards))
    lines.append("  Journal rules  : " + " | ".join(adv.journal_overrides))
    return "\n".join(lines)
