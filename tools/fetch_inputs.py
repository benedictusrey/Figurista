"""Fetch real external inputs (journal guidelines, CC BY Gold Corpus figures, open datasets) into inputs/."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import ssl
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "inputs"
USER_AGENT = "Figurista-ResearchFetcher/0.9 (academic-open-science-tool; polite-single-get)"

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


def _http_get(url: str, timeout: int = 20) -> tuple[int, str, bytes]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/pdf,application/json,application/xml,image/*,*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
        ctype = resp.headers.get("Content-Type", "")
        return int(resp.status), ctype, resp.read()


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


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--journals", action="store_true")
    args = p.parse_args()
    if args.journals:
        fetch_journals()
