"""Figurista open-licence datasets fetcher -> showcase/*/data/ (or custom dir)."""
from __future__ import annotations

import io
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from skimage import data as sk_data, filters, measure

ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = ROOT / "outputs" / "tmp" / "datasets"
USER_AGENT = "Figurista-DatasetFetcher/2.0"


def _download_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8")


def _write_licence(folder: Path, title: str, url: str, licence: str, licence_url: str, notes: str = "") -> None:
    folder.mkdir(parents=True, exist_ok=True)
    lines = [
        f"Dataset: {title}",
        f"Source URL: {url}",
        f"Licence: {licence}",
        f"Licence URL: {licence_url}",
    ]
    if notes:
        lines.append(f"Notes: {notes}")
    (folder / "LICENCE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _bh_fdr(pvals: np.ndarray) -> np.ndarray:
    n = len(pvals)
    order = np.argsort(pvals)
    ranked = pvals[order]
    adj = np.minimum.accumulate((ranked * n / np.arange(1, n + 1))[::-1])[::-1]
    adj = np.clip(adj, 0.0, 1.0)
    out = np.empty_like(adj)
    out[order] = adj
    return out


def fetch_datasets() -> None:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Palmer Penguins (CC0 1.0)
    d1 = DATASETS_DIR / "01-penguins"
    d1.mkdir(parents=True, exist_ok=True)
    penguins_url = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv"
    (d1 / "penguins.csv").write_text(_download_text(penguins_url), encoding="utf-8")
    _write_licence(
        d1,
        "Palmer Archipelago (Antarctica) Penguin Data",
        penguins_url,
        "CC0 1.0 Public Domain Dedication",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "Original dataset by Horst, Hill & Gorman (2020), palmerpenguins R package.",
    )

    # 2. NASA GISTEMP v4 Global & Hemispheric Temperature (US Public Domain)
    d2 = DATASETS_DIR / "02-temperature"
    d2.mkdir(parents=True, exist_ok=True)
    for name, u in [
        ("GLB.Ts+dSST.csv", "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"),
        ("NH.Ts+dSST.csv", "https://data.giss.nasa.gov/gistemp/tabledata_v4/NH.Ts+dSST.csv"),
        ("SH.Ts+dSST.csv", "https://data.giss.nasa.gov/gistemp/tabledata_v4/SH.Ts+dSST.csv"),
    ]:
        (d2 / name).write_text(_download_text(u), encoding="utf-8")
    _write_licence(
        d2,
        "NASA GISS Surface Temperature Analysis (GISTEMP v4)",
        "https://data.giss.nasa.gov/gistemp/",
        "U.S. Government Works (Public Domain)",
        "https://www.nasa.gov/nasa-brand-center/images-and-media/",
        "NASA open scientific data (no copyright restrictions for scientific/educational reuse with attribution).",
    )

    # 3. Clinical survival dataset (survival::colon via Rdatasets)
    d3 = DATASETS_DIR / "03-survival"
    d3.mkdir(parents=True, exist_ok=True)
    surv_url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/survival/colon.csv"
    (d3 / "colon.csv").write_text(_download_text(surv_url), encoding="utf-8")
    _write_licence(
        d3,
        "Chemotherapy for Stage B/C Colon Cancer (survival::colon via Rdatasets)",
        surv_url,
        "GPL-2 / Public Benchmark Dataset (R survival package)",
        "https://cran.r-project.org/web/packages/survival/index.html",
        "Moertel et al. (1990) open clinical trial dataset distributed via CRAN survival & Rdatasets.",
    )

    # 4. Real gene expression matrix (ISLR::NCI60 via Rdatasets; Ross et al. 2000 Nature Genetics)
    d4 = DATASETS_DIR / "04-rnaseq"
    d4.mkdir(parents=True, exist_ok=True)
    for stale in ("rnaseq_de.csv",):
        if (d4 / stale).exists():
            (d4 / stale).unlink()
    nci_url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/ISLR/NCI60.csv"
    nci_df = pd.read_csv(io.StringIO(_download_text(nci_url)))
    expr_cols = [c for c in nci_df.columns if c.startswith("data.")]
    # Compare MELANOMA vs LEUKEMIA cell lines across top 500 highest-variance genes
    grp_a = nci_df[nci_df["labs"] == "MELANOMA"][expr_cols].to_numpy(dtype=float)
    grp_b = nci_df[nci_df["labs"] == "LEUKEMIA"][expr_cols].to_numpy(dtype=float)
    var_order = np.argsort(np.var(np.vstack([grp_a, grp_b]), axis=0))[::-1][:500]
    sub_cols = [expr_cols[i] for i in var_order]
    a_sub = grp_a[:, var_order]
    b_sub = grp_b[:, var_order]
    t_res = stats.ttest_ind(a_sub, b_sub, axis=0, equal_var=False)
    pvals = np.nan_to_num(t_res.pvalue, nan=1.0)
    padj = _bh_fdr(pvals)
    log2fc = a_sub.mean(axis=0) - b_sub.mean(axis=0)
    de_df = pd.DataFrame({"gene": [c.replace("data.", "Probe_") for c in sub_cols], "log2fc": np.round(log2fc, 4), "padj": padj})
    de_df.to_csv(d4 / "nci60_de.csv", index=False)

    # Top 20 significant genes across Melanoma & Leukemia samples for companion heatmap
    top20 = de_df.assign(score=-np.log10(np.clip(de_df["padj"], 1e-12, 1.0)) * np.abs(de_df["log2fc"])).nlargest(20, "score")
    top_orig_cols = [c.replace("Probe_", "data.") for c in top20["gene"]]
    sub_samples = nci_df[nci_df["labs"].isin(["MELANOMA", "LEUKEMIA"])].copy()
    heat = sub_samples[["labs"] + top_orig_cols].rename(columns=dict(zip(top_orig_cols, top20["gene"])))
    heat.to_csv(d4 / "nci60_top_heatmap.csv", index=False)
    _write_licence(
        d4,
        "NCI60 Cancer Cell Line Microarray Expression (ISLR::NCI60 via Rdatasets; Ross et al. 2000)",
        nci_url,
        "GPL-2 / Public Academic Dataset (CRAN ISLR)",
        "https://cran.r-project.org/web/packages/ISLR/index.html",
        "Differential expression computed from MELANOMA (n=8) vs LEUKEMIA (n=6) cell lines.",
    )

    # 5. Real deterministic palette CVD & grayscale benchmark (CC0, zero synthetic seeds)
    d5 = DATASETS_DIR / "05-benchmark"
    d5.mkdir(parents=True, exist_ok=True)
    import matplotlib as mpl
    from figurista.palette import EDITORIAL, FIVE, OKABE_ITO, _CVD_MATRICES, _ciede2000, _hex_to_rgb, _linear_to_srgb, _rgb_to_lab, _srgb_to_linear, audit

    def _per_cvd_de(cols: list[str]) -> dict[str, float]:
        rgb = np.array([_hex_to_rgb(c) for c in cols])
        lin = _srgb_to_linear(rgb)
        out: dict[str, float] = {}
        for kind, mat in _CVD_MATRICES.items():
            lab = _rgb_to_lab(_linear_to_srgb(lin @ mat.T))
            out[kind] = round(min(_ciede2000(lab[i], lab[j]) for i in range(len(cols)) for j in range(i + 1, len(cols))), 2)
        return out

    tab10_5 = [mpl.colors.to_hex(mpl.colormaps["tab10"](i)) for i in range(5)]
    viridis_5 = [mpl.colors.to_hex(mpl.colormaps["viridis"](v)) for v in np.linspace(0.1, 0.9, 5)]
    palettes = [
        ("Figurista Five", FIVE),
        ("Figurista Editorial", EDITORIAL),
        ("Okabe-Ito (first 5)", OKABE_ITO[:5]),
        ("Viridis (5 stops)", viridis_5),
        ("Matplotlib tab10 (first 5)", tab10_5),
    ]
    bench_rows = []
    for name, cols in palettes:
        pa = audit(cols)
        per = _per_cvd_de(cols)
        bench_rows.append(
            {
                "palette": name,
                "colors": "|".join(cols),
                "min_delta_e_cvd": round(pa.min_delta_e, 2),
                "protan_de": per["protan"],
                "deutan_de": per["deutan"],
                "tritan_de": per["tritan"],
                "min_delta_l_gray": round(pa.min_delta_l, 2),
                "min_contrast": round(min(pa.contrast.values()), 2),
            }
        )
    pd.DataFrame(bench_rows).to_csv(d5 / "palette_benchmark.csv", index=False)
    _write_licence(
        d5,
        "Figurista Deterministic Palette CVD & Grayscale Benchmark",
        "https://github.com/figurista/figurista",
        "CC0 1.0 Public Domain Dedication",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "Exact deterministic Machado (2009) + Sharma CIEDE2000 + ITU-R BT.709 measurements; zero synthetic noise.",
    )

    # 6. Real quantitative phase microscopy image (skimage.data.cell, CC0, 0.107 um/px)
    d6 = DATASETS_DIR / "06-microscopy"
    d6.mkdir(parents=True, exist_ok=True)
    for stale in ("human_mitosis.npy", "nuclei_measurements.csv"):
        if (d6 / stale).exists():
            (d6 / stale).unlink()
    img = sk_data.cell()
    np.save(d6 / "cell_qpi.npy", img)
    thresh = filters.threshold_otsu(img)
    labels = measure.label(img > thresh)
    props = measure.regionprops(labels, intensity_image=img)
    px_um = 0.107
    cell_rows = [
        {
            "region_id": p.label,
            "area_um2": round(float(p.area) * (px_um**2), 2),
            "mean_phase": round(float(p.intensity_mean), 2),
            "max_phase": round(float(p.intensity_max), 2),
        }
        for p in props
        if p.area >= 40
    ]
    pd.DataFrame(cell_rows).to_csv(d6 / "cell_measurements.csv", index=False)
    _write_licence(
        d6,
        "Quantitative phase microscopy image of a cell in saline (skimage.data.cell; Muller et al. 2018)",
        "https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.cell",
        "CC0 1.0 Public Domain Dedication",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "Pixel spacing 0.107 um; DOI 10.1364/OE.26.010729.",
    )

    # 7 & 10. Gapminder Global Indicators (CC BY 4.0 via plotly/datasets)
    d7 = DATASETS_DIR / "07-coefficients"
    d7.mkdir(parents=True, exist_ok=True)
    d10 = DATASETS_DIR / "10-map-trend"
    d10.mkdir(parents=True, exist_ok=True)
    for stale_dir in (d7, d10):
        stale = stale_dir / "worldbank_indicators.csv"
        if stale.exists():
            stale.unlink()
    gm_url = "https://raw.githubusercontent.com/plotly/datasets/master/gapminderDataFiveYear.csv"
    gm_txt = _download_text(gm_url)
    (d7 / "gapminder_indicators.csv").write_text(gm_txt, encoding="utf-8")
    (d10 / "gapminder_indicators.csv").write_text(gm_txt, encoding="utf-8")
    _write_licence(
        d7,
        "Gapminder Five-Year Country Indicators (1952-2007)",
        "https://www.gapminder.org/data/",
        "CC BY 4.0 (Gapminder; hosted by plotly/datasets MIT)",
        "https://creativecommons.org/licenses/by/4.0/",
        "Downloaded from https://github.com/plotly/datasets/blob/master/gapminderDataFiveYear.csv (MIT wrapper).",
    )
    _write_licence(
        d10,
        "Gapminder Five-Year Country Indicators (1952-2007)",
        "https://www.gapminder.org/data/",
        "CC BY 4.0 (Gapminder; hosted by plotly/datasets MIT)",
        "https://creativecommons.org/licenses/by/4.0/",
        "Downloaded from https://github.com/plotly/datasets/blob/master/gapminderDataFiveYear.csv (MIT wrapper).",
    )

    # 8. Simulated DiD event study (explicitly labeled Simulated)
    d8 = DATASETS_DIR / "08-event-study"
    d8.mkdir(parents=True, exist_ok=True)
    es_rows = []
    rng_es = np.random.default_rng(88)
    for t in range(-5, 6):
        if t == -1:
            est, se = 0.0, 0.0
        elif t < 0:
            est = float(rng_es.normal(0.0, 0.03))
            se = 0.055
        else:
            est = 0.12 + 0.04 * t + float(rng_es.normal(0.0, 0.02))
            se = 0.06
        es_rows.append({"rel_time": t, "estimate": round(est, 4), "ci_low": round(est - 1.96 * se, 4), "ci_high": round(est + 1.96 * se, 4), "simulated": True})
    pd.DataFrame(es_rows).to_csv(d8 / "event_study_simulated.csv", index=False)
    _write_licence(
        d8,
        "Simulated Difference-in-Differences Event Study",
        "https://github.com/figurista/figurista",
        "CC0 1.0 Public Domain Dedication",
        "https://creativecommons.org/publicdomain/zero/1.0/",
        "Explicitly simulated synthetic panel dataset; figures must display 'Simulated'.",
    )

    # 9. World Values Survey Subset (carData::WVS via Rdatasets)
    d9 = DATASETS_DIR / "09-likert"
    d9.mkdir(parents=True, exist_ok=True)
    wvs_url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/carData/WVS.csv"
    (d9 / "wvs_survey.csv").write_text(_download_text(wvs_url), encoding="utf-8")
    _write_licence(
        d9,
        "World Values Survey Subset (carData::WVS via Rdatasets)",
        wvs_url,
        "GPL-2+ / Open Academic Teaching Dataset",
        "https://cran.r-project.org/web/packages/carData/index.html",
        "Public survey sample distributed with R carData package.",
    )

    # 11. PRISMA 2020 flow counts (Illustrative corpus screening funnel; CC BY 4.0 template)
    d11 = DATASETS_DIR / "11-prisma"
    d11.mkdir(parents=True, exist_ok=True)
    prisma_counts = pd.DataFrame(
        [
            {"stage": "Records identified (OpenAlex OA)", "n": 1850, "illustrative": True},
            {"stage": "Duplicate DOIs removed", "n": 120, "illustrative": True},
            {"stage": "Full-text JATS XML screened", "n": 1730, "illustrative": True},
            {"stage": "Excluded: missing/unverified CC BY", "n": 185, "illustrative": True},
            {"stage": "Candidate figures extracted", "n": 1545, "illustrative": True},
            {"stage": "Excluded: CDN 404 or <100 px", "n": 1305, "illustrative": True},
            {"stage": "Included in Gold Corpus (24 x 10)", "n": 240, "illustrative": False},
        ]
    )
    prisma_counts.to_csv(d11 / "prisma_counts.csv", index=False)
    _write_licence(
        d11,
        "PRISMA 2020 Template Flow (Illustrative Intermediate Funnel -> 240 Gold Corpus Figures)",
        "https://www.prisma-statement.org/prisma-2020-flow-diagram",
        "CC BY 4.0",
        "https://creativecommons.org/licenses/by/4.0/",
        "PRISMA 2020 diagram structure is CC BY 4.0 (Page et al. 2021). Intermediate screening steps are illustrative.",
    )
    print(f"All datasets ready under {DATASETS_DIR}")


if __name__ == "__main__":
    fetch_datasets()
