"""Fetch real external inputs (journal guidelines, CC BY Gold Corpus figures, open datasets) into inputs/."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import ssl
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "inputs"
USER_AGENT = "Figurista-ResearchFetcher/0.0.1 (academic-open-science-tool; polite-single-get)"

JOURNAL_URLS = [
    ("J1", "nature", "read", "https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/"),
    ("J2", "nature", "read", "https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/"),
    ("J3", "nature", "read", "https://www.nature.com/nature/for-authors/final-submission"),
    ("J4", "nathumbehav", "read", "https://www.nature.com/nathumbehav/submission-guidelines/aip-and-formatting"),
    ("J5", "science", "read", "https://www.science.org/cms/asset/76887697-528f-4a22-afea-cee904504e76/sciadv_guide_to_preparing_figures_2026.pdf"),
    ("J6", "pnas", "read", "https://www.pnas.org/pb-assets/authors/digitalart-1632338833767.pdf"),
    ("J7", "elsevier", "read", "https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing"),
    ("J8", "elsevier", "read", "https://www.elsevier.com/researcher/author/tools-and-resources/graphical-abstract"),
    ("J9", "plos", "read", "https://journals.plos.org/plosone/s/figures"),
    ("J10", "apsr", "read", "https://www.cambridge.org/core/journals/american-political-science-review/information/author-instructions/preparing-your-materials"),
    ("J11", "cambridge", "read", "https://www.cambridge.org/core/services/authors/journals-artwork-guide"),
    ("J12", "elsevier-ai", "read", "https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals"),
    ("J13", "nature-ai", "read", "https://www.nature.com/nature-portfolio/editorial-policies/ai"),
    ("J14", "plos-licence", "read", "https://journals.plos.org/plosone/s/licenses-and-copyright"),
    # Section 5.3 unverified candidates (polite check only; never bypass blocks)
    ("C1", "cell", "extract", "https://www.cell.com/figureguidelines"),
    ("C2", "ieee", "extract", "https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-graphics-for-your-article/resolution-and-size/"),
    ("C3", "acs", "extract", "https://researcher-resources.acs.org/publish/author_guidelines?coden=mamobx"),
    ("C4", "aps", "extract", "https://journals.aps.org/prl/info/infoL.html"),
    ("C5", "apa", "extract", "https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures"),
    ("C6", "sage", "extract", "https://www.sagepub.com/journals/information-for-authors/preparing-your-manuscript"),
    ("C7", "lancet", "extract", "https://www.thelancet.com/pb-assets/Lancet/authors/tl-info-for-authors-1781001790720.pdf"),
    ("C8", "nejm", "extract", "https://www.nejm.org/pb-assets/pdfs/TechnicalGuidelines_2025-1758311142233.pdf"),
    ("C9", "jama", "extract", "https://jamanetwork.com/DocumentLibrary/InstructionsForAuthors/TechnicalRequirementsforFigures.pdf"),
]


def _ssl_context() -> ssl.SSLContext:
    return ssl.create_default_context()


def _http_get(url: str, timeout: int = 20, retries: int = 3) -> tuple[int, str, bytes]:
    last_exc: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/pdf,application/json,application/xml,image/*,*/*",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
                ctype = resp.headers.get("Content-Type", "")
                return int(resp.status), ctype, resp.read()
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
        except Exception as exc:
            last_exc = exc
            if attempt < retries - 1:
                time.sleep(1.0 * (attempt + 1))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def fetch_journals() -> None:
    jdir = INPUTS / "journals"
    jdir.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    rows: list[dict] = []

    def _one(item):
        jid, journal, plan_status, url = item
        try:
            status, ctype, data = _http_get(url, timeout=20)
            ext = ".pdf" if ("pdf" in ctype.lower() or url.lower().endswith(".pdf")) else ".html"
            fname = f"{jid}_{journal}{ext}"
            out_path = jdir / fname
            out_path.write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            lower_head = data[:4096].decode("utf-8", errors="ignore").lower()
            blocked_hint = any(tok in lower_head for tok in ("just a moment", "cf-browser-verification", "access denied"))
            fetch_state = "blocked_challenge" if blocked_hint else "fetched"
            return {
                "id": jid,
                "journal": journal,
                "plan_status": plan_status,
                "url": url,
                "fetched_on": today,
                "http_status": status,
                "bytes": len(data),
                "sha256": sha,
                "saved_file": fname,
                "fetch_state": fetch_state,
            }
        except urllib.error.HTTPError as exc:
            return {
                "id": jid,
                "journal": journal,
                "plan_status": plan_status,
                "url": url,
                "fetched_on": today,
                "http_status": exc.code,
                "bytes": 0,
                "sha256": "",
                "saved_file": "",
                "fetch_state": f"blocked_http_{exc.code}",
            }
        except Exception as exc:
            return {
                "id": jid,
                "journal": journal,
                "plan_status": plan_status,
                "url": url,
                "fetched_on": today,
                "http_status": 0,
                "bytes": 0,
                "sha256": "",
                "saved_file": "",
                "fetch_state": f"error_{type(exc).__name__}",
            }

    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(_one, JOURNAL_URLS))
    rows.extend(results)

    manifest = jdir / "manifest.csv"
    with manifest.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    readme = [
        "# Journal Guideline Inputs",
        "",
        f"Fetched on `{today}` via `tools/fetch_inputs.py --journals`.",
        "Raw publisher HTML and PDF files are stored locally in this folder (gitignored so publisher copyrights are respected),",
        "while `manifest.csv` records HTTP statuses, SHA-256 digests, and verified vs blocked responses.",
        "",
        "| ID | Journal | Plan status | HTTP | Bytes | State |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        readme.append(f"| {r['id']} | {r['journal']} | {r['plan_status']} | {r['http_status']} | {r['bytes']} | {r['fetch_state']} |")
    (jdir / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    print(f"Journal manifest written: {manifest} ({len(rows)} entries)")


CORPUS_FIELDS = [
    ("mol_cell_bio", "molecular biology cell gene expression protein", ["1545-7885", "2041-1723", "1932-6203", "2050-084X"]),
    ("clinical_epi", "randomized trial cohort epidemiology clinical patient", ["1549-1277", "1932-6203", "2041-1723"]),
    ("ecology_climate", "ecology biodiversity climate change species", ["1932-6203", "1545-7885", "2041-1723", "2050-084X"]),
    ("physics_chem_mat", "nanoparticle spectroscopy catalysis crystal materials", ["2041-1723", "1932-6203"]),
    ("neuro_imaging", "neuroscience brain fMRI neuron cortex", ["2050-084X", "1545-7885", "2041-1723", "1932-6203"]),
    ("ml_engineering", "machine learning neural network classification deep", ["1553-7358", "1932-6203", "2041-1723"]),
    ("political_science", "political election voting government democracy", ["2662-9992", "1932-6203", "2397-3374"]),
    ("economics", "economic income labor household market", ["2662-9992", "1932-6203", "2397-3374"]),
    ("psychology", "psychology cognitive mental health anxiety", ["2397-3374", "2662-9992", "1932-6203"]),
    ("sociology_demo", "sociology demographic migration social survey", ["2662-9992", "1932-6203", "2397-3374"]),
]


def _openalex_search(query: str, issns: list[str], page_size: int = 120) -> list[dict]:
    issn_filter = "|".join(issns)
    out: list[dict] = []
    for page in (1, 2):
        params = urllib.parse.urlencode(
            {
                "filter": (
                    f"open_access.is_oa:true,primary_location.license:cc-by,"
                    f"publication_year:2022-2026,has_pmcid:true,primary_location.source.issn:{issn_filter}"
                ),
                "search": query,
                "per-page": str(min(page_size, 100)),
                "page": str(page),
            }
        )
        url = f"https://api.openalex.org/works?{params}"
        _, _, data = _http_get(url, timeout=25)
        payload = json.loads(data.decode("utf-8"))
        for w in payload.get("results", []):
            ids = w.get("ids") or {}
            pmcid_url = ids.get("pmcid") or ""
            doi_url = ids.get("doi") or ""
            if not pmcid_url or not doi_url:
                continue
            pmcid = pmcid_url.rstrip("/").split("/")[-1]
            if not pmcid.upper().startswith("PMC"):
                pmcid = f"PMC{pmcid}"
            doi = doi_url.replace("https://doi.org/", "").replace("http://doi.org/", "")
            journal = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
            authors = ", ".join(
                (a.get("author") or {}).get("display_name", "")
                for a in (w.get("authorships") or [])[:3]
            )
            out.append(
                {
                    "pmcid": pmcid,
                    "doi": doi,
                    "journal": journal,
                    "year": int(w.get("publication_year") or 0),
                    "title": (w.get("title") or "").strip(),
                    "authors": authors,
                }
            )
        if len(payload.get("results", [])) < 100:
            break
    return out


def _candidate_image_urls(doi: str, journal: str, href: str, pmcid: str = "") -> list[str]:
    href = href.strip()
    if not href:
        return []
    if href.startswith("http://") or href.startswith("https://"):
        return [href]
    jlow = journal.lower()
    if "plos" in jlow:
        stem = href[:-4] if href.lower().endswith((".jpg", ".png", ".tif")) else href
        return [
            f"https://journals.plos.org/plosone/article/figure/image?size=medium&id=10.1371/{stem.lstrip('/')}",
            f"https://pmc.ncbi.nlm.nih.gov/articles/instance/{pmcid.upper().replace('PMC','')}/bin/{Path(href).name}",
        ]
    if "elife" in jlow:
        stem = Path(href).stem
        art_id = doi.split(".")[-1]
        if art_id.isdigit():
            return [
                f"https://iiif.elifesciences.org/lax:{art_id}%2F{stem}-v{v}.tif/full/685,/0/default.jpg"
                for v in (2, 1, 3)
            ] + [f"https://iiif.elifesciences.org/lax:{art_id}%2F{stem}.tif/full/685,/0/default.jpg"]
    if any(k in jlow for k in ("nature", "humanities", "scientific reports")):
        enc_doi = urllib.parse.quote(doi, safe="")
        stem = Path(href).stem
        return [
            f"https://media.springernature.com/lw685/springer-static/image/art%3A{enc_doi}/MediaObjects/{stem}.png",
            f"https://media.springernature.com/lw685/springer-static/image/art%3A{enc_doi}/MediaObjects/{Path(href).name}",
        ]
    return []


def _parse_jats_article_node(article_el: ET.Element, rec: dict) -> list[dict]:
    lic_url = ""
    lic_text = ""
    for lic in article_el.iter():
        if lic.tag.endswith("license"):
            lic_text = " ".join("".join(lic.itertext()).split())
            for k, v in lic.attrib.items():
                if "href" in k:
                    lic_url = v
            if not lic_url:
                for sub in lic.iter():
                    if sub.tag.endswith("ext-link"):
                        for k, v in sub.attrib.items():
                            if "href" in k:
                                lic_url = v
            break
    if not (
        "creativecommons.org/licenses/by" in lic_url.lower()
        or "creativecommons.org/publicdomain/zero" in lic_url.lower()
        or "cc by" in lic_text.lower()
        or "cc-by" in lic_text.lower()
        or "cc0" in lic_text.lower()
    ):
        return []
    figs: list[dict] = []
    for fig in article_el.iter():
        if not fig.tag.endswith("fig"):
            continue
        label = ""
        cap_parts: list[str] = []
        href = ""
        for ch in fig.iter():
            if ch.tag.endswith("label") and not label:
                label = "".join(ch.itertext()).strip()
            elif ch.tag.endswith("caption"):
                cap_parts.append(" ".join("".join(ch.itertext()).split()))
            elif ch.tag.endswith("graphic") and not href:
                for ak, av in ch.attrib.items():
                    if "href" in ak:
                        href = av
                        break
        img_urls = _candidate_image_urls(rec["doi"], rec["journal"], href, rec["pmcid"])
        if not img_urls:
            continue
        figs.append(
            {
                "pmcid": rec["pmcid"],
                "doi": rec["doi"],
                "journal": rec["journal"],
                "year": rec["year"],
                "title": rec["title"],
                "authors": rec["authors"],
                "figure_no": label or f"Fig {len(figs) + 1}",
                "caption": " ".join(cap_parts)[:1500],
                "img_urls": img_urls,
                "licence": "CC0" if "cc0" in lic_text.lower() else "CC BY 4.0",
                "licence_url": lic_url or "https://creativecommons.org/licenses/by/4.0/",
            }
        )
    return figs[:2]


def _fetch_batch_candidates(batch: list[dict]) -> list[list[dict]]:
    by_num = {}
    ids = []
    for r in batch:
        num = r["pmcid"].upper().replace("PMC", "")
        if num.isdigit():
            by_num[num] = r
            ids.append(num)
    if not ids:
        return []
    xml_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={','.join(ids)}&retmode=xml"
    _, _, xml_bytes = _http_get(xml_url, timeout=45, retries=3)
    root = ET.fromstring(xml_bytes)
    results: list[list[dict]] = []
    articles = [el for el in root if el.tag.endswith("article")] or ([root] if root.tag.endswith("article") else [])
    for art in articles:
        art_pmc = ""
        art_doi = ""
        for aid in art.iter():
            if aid.tag.endswith("article-id"):
                id_type = aid.attrib.get("pub-id-type", "")
                val = (aid.text or "").strip()
                if id_type in ("pmc", "pmcid"):
                    art_pmc = val.upper().replace("PMC", "")
                elif id_type == "doi":
                    art_doi = val
        rec = by_num.get(art_pmc)
        if rec is None and art_doi:
            rec = next((r for r in batch if r["doi"].lower() == art_doi.lower()), None)
        if rec is not None:
            parsed = _parse_jats_article_node(art, rec)
            if parsed:
                results.append(parsed)
    return results


def _download_valid_image(cand: dict) -> tuple[dict, bytes, str, int, int, str] | None:
    for img_url in cand["img_urls"]:
        try:
            _, _, img_bytes = _http_get(img_url, timeout=15, retries=2)
            with Image.open(io.BytesIO(img_bytes)) as im:
                im.load()
                w, h = im.size
                fmt = (im.format or "PNG").lower()
            if w < 100 or h < 100:
                continue
            ext = ".jpg" if fmt in ("jpeg", "jpg") else ".png"
            return cand, img_bytes, ext, w, h, img_url
        except Exception:
            continue
    return None


def fetch_corpus(seed: int = 20261216) -> None:
    """Fetch 240 real CC BY figures (24 x 10 fields) via OpenAlex + batched NCBI E-utilities + OA CDNs."""
    import shutil
    rng = random.Random(seed)
    cdir = INPUTS / "corpus-figures"
    staging = ROOT / "outputs" / "tmp" / "corpus_staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)
    corpus_meta_dir = ROOT / "corpus"
    corpus_meta_dir.mkdir(parents=True, exist_ok=True)

    used_dois: set[str] = set()
    rows: list[dict] = []

    for field_name, query, issns in CORPUS_FIELDS:
        fdir = staging / field_name
        fdir.mkdir(parents=True, exist_ok=True)
        recs = _openalex_search(query, issns, page_size=100)
        rng.shuffle(recs)

        field_count = 0
        candidates = [r for r in recs if r["doi"] not in used_dois and 2022 <= r["year"] <= 2026]
        for start in range(0, min(len(candidates), 120), 15):
            if field_count >= 24:
                break
            batch = [r for r in candidates[start : start + 15] if r["doi"] not in used_dois]
            if not batch:
                continue
            try:
                article_lists = _fetch_batch_candidates(batch)
            except Exception as exc:
                import sys
                print(f"Skipping failed NCBI batch for {field_name}: {exc}", file=sys.stderr)
                continue
            flat_cands = [c for lst in article_lists for c in lst]
            with ThreadPoolExecutor(max_workers=8) as ex:
                downloaded = list(ex.map(_download_valid_image, flat_cands))

            # Group successful downloads by DOI so max 2/DOI and deterministic order
            by_doi: dict[str, list[tuple[dict, bytes, str, int, int, str]]] = {}
            for item in downloaded:
                if item is None:
                    continue
                by_doi.setdefault(item[0]["doi"], []).append(item)

            for doi, items in by_doi.items():
                if field_count >= 24:
                    break
                if doi in used_dois:
                    continue
                used_dois.add(doi)
                for cand, img_bytes, ext, w, h, winning_url in items[:2]:
                    if field_count >= 24:
                        break
                    field_count += 1
                    fig_id = f"{field_name}_{field_count:02d}"
                    img_path = fdir / f"{fig_id}{ext}"
                    img_path.write_bytes(img_bytes)
                    rows.append(
                        {
                            **cand,
                            "img_url": winning_url,
                            "figure_id": fig_id,
                            "field": field_name,
                            "local_path": f"inputs/corpus-figures/{field_name}/{img_path.name}",
                            "width_px": w,
                            "height_px": h,
                        }
                    )
        print(f"Field {field_name}: {field_count}/24 figures fetched", flush=True)
        if field_count < 24:
            raise RuntimeError(f"Only fetched {field_count}/24 figures for {field_name}")

    # Group by DOI and assign exact splits: 144 build, 48 tune, 48 heldout
    doi_groups: dict[str, list[dict]] = {}
    for r in rows:
        doi_groups.setdefault(r["doi"], []).append(r)

    group_list = list(doi_groups.values())
    rng.shuffle(group_list)

    split_targets = {"heldout": 48, "tune": 48, "build": 144}
    split_counts = {"heldout": 0, "tune": 0, "build": 0}
    # Fill 2-figure groups first into heldout/tune cleanly, then 1-figure groups for exact totals
    two_groups = [g for g in group_list if len(g) == 2]
    one_groups = [g for g in group_list if len(g) == 1]
    for grp in two_groups + one_groups:
        sz = len(grp)
        assigned = None
        for sp in ("heldout", "tune", "build"):
            if split_counts[sp] + sz <= split_targets[sp]:
                assigned = sp
                break
        if assigned is None:
            raise RuntimeError(f"Split packing overflow: counts={split_counts}, sz={sz}")
        split_counts[assigned] += sz
        for item in grp:
            item["split"] = assigned

    assert split_counts == split_targets, split_counts

    attrib_path = staging / "ATTRIBUTION.csv"
    with attrib_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=[
                "figure_id", "field", "split", "local_path", "pmcid", "doi", "journal", "year",
                "figure_no", "title", "authors", "licence", "licence_url", "img_url", "width_px", "height_px",
            ],
        )
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in w.fieldnames})

    cdir.parent.mkdir(parents=True, exist_ok=True)
    backup = cdir.with_name(f"{cdir.name}.bak")
    if backup.exists():
        shutil.rmtree(backup)
    if cdir.exists():
        shutil.move(str(cdir), str(backup))
    try:
        shutil.move(str(staging), str(cdir))
    except Exception:
        if backup.exists() and not cdir.exists():
            shutil.move(str(backup), str(cdir))
        raise
    if backup.exists():
        shutil.rmtree(backup)

    sources_path = corpus_meta_dir / "sources.csv"
    with sources_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["figure_id", "doi", "figure_no", "journal", "year", "field", "licence", "licence_url", "split"],
        )
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in w.fieldnames})

    # Save raw captions sidecar (gitignored if large or tracked cleanly in corpus/captions.json)
    captions_path = corpus_meta_dir / "captions.json"
    captions_path.write_text(
        json.dumps({r["figure_id"]: {"caption": r["caption"], "local_path": r["local_path"], "split": r["split"]} for r in rows}, indent=2),
        encoding="utf-8",
    )
    print(f"Corpus ready: {len(rows)} figures saved, splits={split_counts}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--journals", action="store_true")
    p.add_argument("--corpus", action="store_true")
    args = p.parse_args()
    if args.journals:
        fetch_journals()
    if args.corpus:
        fetch_corpus()
