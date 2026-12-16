# Figurista Brand Assets, Sorted Banners & README Overhaul Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans and ponytail to implement this plan task-by-task cleanly.

**Goal:** Integrate the `assets/Figurista.png` emblem and four sorted GitHub showcase banners (`01-hero.jpeg` through `04-engines.jpeg`), fix the deleted `assets/logo.svg` reference in manifests/installer/tests, overhaul `README.md` for scientific and social researchers, and refine supporting docs.

**Architecture:** Read `logo` path dynamically from `plugin.json` in `tools/install.py` to prevent filename drift; normalize `assets/banner/` filenames to URL-safe sorted slugs (`01-hero.jpeg`..`04-engines.jpeg`); structure `README.md` around visual banners without duplicating text rendered inside them.

**Tech Stack:** Python 3.13, `pytest`, GitHub Flavored Markdown, static PNG/JPEG assets.

**Spec:** Current conversation requirements (`assets/Figurista.png`, `assets/banner/*`, `assets/harness-icons/*`, `README.md`, supporting docs).

## Global Constraints

- `assets/Figurista.png` must appear centered in `README.md` above/before `assets/banner/01-hero.jpeg`.
- All 4 banners must appear in narrative order (`01-hero` -> `02-features` -> `03-highlights` -> `04-engines`).
- Retain `README.md` disclaimer verbatim: `Independent project. Not affiliated with or endorsed by any publisher.`
- Preserve immutable docs untouched (`Figurista_development plan.md`, `docs/superpowers/*v2*`, `corpus/findings.md`, `inputs/journals/README.md`).
- Zero AI buzzwords (`unlock`, `elevate`, `empower`, `seamless`, `cutting-edge`, `revolutionary`); keep `pytest` test counts synchronized after final test run.

## Review Focus

- `assets/logo.svg` was deleted from disk before this plan; installer (`tools/install.py`), manifest (`plugin.json`), and tests (`tests/test_install.py`) must work with `assets/Figurista.png`.
- URL spaces in original banner filenames would break or clutter Markdown rendering; renaming to `01-hero.jpeg`..`04-engines.jpeg` avoids `%20` escapes.
- Duplicate hero/harness badge bars below `01-hero.jpeg` would create visual clutter since every banner already embeds `Figurista.png` + `Claude Code`, `Codex`, and `Google Antigravity`.
- Broken relative Markdown links in `README.md` must be checked automatically against files on disk.
- Test count citations across `README.md`, `CHANGELOG.md`, `outputs/preflight-summary.md`, and `evals/results/report.md` must match final `pytest -q`.

---

### Task 1: Save Implementation Plan Document
- **Files:** `docs/superpowers/plans/2026-12-16-figurista-readme-assets.md` (create).
- **Check:** File exists with clean header, constraints, review focus, and tasks.

### Task 2: Sort Banners & Sync Logo References
- **Files:** `assets/banner/*` (rename to `01-hero.jpeg`..`04-engines.jpeg`), `plugin.json`, `tools/install.py`, `tests/test_install.py`, `tests/test_skill_files.py`.
- **Check:** `./.venv/Scripts/pytest.exe tests/test_install.py tests/test_skill_files.py -v` fails ONLY on the not-yet-updated `README.md` banner/icon test (RED), while installer passes with `assets/Figurista.png`.

### Task 3: Overhaul `README.md`
- **Files:** `README.md`.
- **Check:** Renders centered `Figurista.png` emblem, `01-hero.jpeg`..`04-engines.jpeg` in order, complete 9-profile table, 12-row showcase gallery, concise install/API blocks, and verbatim disclaimer; `./.venv/Scripts/pytest.exe tests/test_skill_files.py -v` passes (GREEN).

### Task 4: Refine Supporting Docs & Synchronize Counts
- **Files:** `CHANGELOG.md`, `skills/figurista/references/harnesses.md`, `outputs/preflight-summary.md`, `evals/results/report.md`.
- **Check:** Zero active `logo.svg` references outside historical docs/logs; consistent `"Google Antigravity"` naming and verified `pytest` count (`107`).

### Task 5: Full Verification & Commit
- **Commands:** `./.venv/Scripts/pytest.exe -q`, relative-link Python validator on `README.md`, two clean commits (`feat(assets): ...`, `docs: ...`), final post-commit `./.venv/Scripts/pytest.exe -q`, and clean `git status --short`.
