# Contributing to Figurista

Thank you for helping improve **Figurista** for scientific and social researchers across **Claude Code**, **Codex**, and **Google Antigravity**.

## Development Setup

```bash
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
```

Use the repo `.venv` whenever regenerating showcase figures or running tests.

## Non-Negotiable Craft & Integrity Standards

1. **Deterministic code only:** All figures and graphical abstracts must be generated strictly from code and real/disclosed data. Never commit generative AI chart artwork.
2. **Exact physical dimensions:** Never pass `bbox_inches="tight"`. Use `figurista.style.figure(profile, width, height_mm)` and `figurista.export.export(...)`.
3. **Zero preflight failures or warnings & offline critic pass:** Every figure script must pass `figurista.preflight.check_figure(fig, prof)`, `figurista check` (`0 FAIL / 0 WARN`), and `figurista score` (`>= 9.0/10`, `ship`), including CVD (`ΔE2000 >= 10`) and grayscale contrast checks where applicable.
4. **Honest data provenance:** Include exact `n`, uncertainty definitions, missing-data disclosures, `"Simulated"` labels on synthetic panels, `"Illustrative"` notes on conceptual counts, and open data licenses (`data/LICENCE.txt`).
5. **Fail-closed journal specs:** Only add or update journal rules backed by official publisher artwork URLs read on disk. Unverified venues remain refused with `UnverifiedJournal`.

## Adding or Updating a Journal Profile

1. Place a JSON profile in `skills/figurista/core/figurista/profiles/<name>.json` matching [schema.json](skills/figurista/core/figurista/profiles/schema.json).
2. Cite the exact verified publisher URL(s) and verification date in `"sources"`.
3. Run `pytest tests/test_profiles.py tests/test_preflight.py -v` and update the profile table in [README.md](README.md).
4. **Never commit copyrighted publisher HTML or PDF guideline files** (they belong in gitignored `inputs/journals/`).

## Adding a Showcase Example

1. Create `showcase/<nn>-<topic>/` with a standalone `figure.py`, `data/` + `data/LICENCE.txt` (open-source or public-domain data), `before.png`, `after.png`, target deliverable (`after.pdf` / `after.tiff` / `after.jpg`), and `report.txt`.
2. Verify `Select-String`/`grep` across `showcase/*/report.txt` shows `0 FAIL` and `0 WARN`.
3. Add or update assertions in [tests/test_showcase.py](tests/test_showcase.py) and link the figure in [README.md](README.md).

## Pull Requests, Commits & Privacy

- Use concise **Conventional Commits** (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- Write regression tests before fixing core bugs in `advise.py`, `typography.py`, `spatial.py`, `imaging.py`, `craft.py`, `critic.py`, `diagnose.py`, `export.py`, or `preflight.py`.
- **Never commit** API tokens, `.env` files, private keys, personal machine paths (`C:\Users\...`, `/Users/...`), or personally identifiable datasets.
- Ensure [CITATION.cff](CITATION.cff), `pyproject.toml`, `plugin.json`, and `.claude-plugin/*.json` stay version-aligned across releases (`0.0.2`).
