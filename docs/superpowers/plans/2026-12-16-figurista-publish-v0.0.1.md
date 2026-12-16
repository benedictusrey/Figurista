# Figurista v0.0.1 GitHub Publication & Release Monitoring Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans and ponytail to carry out and monitor this release end-to-end.

**Goal:** Finalize canonical repository URLs (`https://github.com/benedictusrey/Figurista`), fast-forward `main`, build the verified `v0.0.1` wheel, create public repository `benedictusrey/Figurista`, push ONLY `main` + `v0.0.1`, publish GitHub Release `v0.0.1`, and verify live endpoints/community health.

**Architecture:** Sync package/citation/plugin metadata before fast-forwarding `main`, keep historical working branches (`feat/figurista-v1`, `feat/figurista-v2`) local only, attach an offline-built pure-Python `.whl` with SHA-256 checksum to Release `v0.0.1`, and monitor remote branches, tags, community profile, and HTTP status via `gh` CLI.

**Tech Stack:** `git`, GitHub CLI (`gh`), `uv build --wheel --offline`, `pytest`, Python 3.13.

**Spec:** Current user request to commit, publish, and monitor `Figurista v0.0.1` on GitHub.

## Global Constraints

- Repository target: `benedictusrey/Figurista` (`--public`).
- Push ONLY `main` and annotated tag `v0.0.1` (leave `feat/figurista-v1` and `feat/figurista-v2` unpushed).
- Confirm `pytest -q` passes 100% (`0` failures) AFTER syncing URLs and BEFORE pushing.
- Remove build artifacts (`build/`, `skills/figurista/core/figurista.egg-info/`) cleanly so working tree stays clean.

## Review Focus

- `plugin.json`, `CITATION.cff`, and `pyproject.toml` must point to `https://github.com/benedictusrey/Figurista` cleanly without breaking manifest validation (`tests/test_skill_files.py`).
- `gh repo create` must NOT push `--all` branches; explicit `git push -u origin main` + `git push origin v0.0.1` guarantees clean remote history.
- Built `.whl` must bundle all 10 `figurista/profiles/*.json` files and match the SHA-256 published in release notes.

---

### Task 1: Save Release Plan Document
- Create `docs/superpowers/plans/2026-12-16-figurista-publish-v0.0.1.md`.

### Task 2: Sync GitHub URLs, Fast-Forward `main`, Retag `v0.0.1`, & Run `pytest -q`
- Edit `plugin.json`, `CITATION.cff`, `pyproject.toml`, commit, fast-forward `main`, move annotated tag `v0.0.1` to `main`, and run `./.venv/Scripts/pytest.exe -q`.

### Task 3: Build Offline Release Wheel & Compute SHA-256
- Build `.whl` via `uv build --wheel --offline`, verify 10 bundled profile JSONs, clean `build/` & `.egg-info/`, and record SHA-256.

### Task 4: Create Public Repo, Push `main` + `v0.0.1`, Set Topics, & Publish Release
- `gh repo create`, `git push`, `gh repo edit` (15 topics), Private Vulnerability Reporting check, and `gh release create v0.0.1`.

### Task 5: Monitor & Verify Live Release End-to-End
- Verify live repo metadata, single `main` branch, `v0.0.1` tag, release asset status (`isDraft=false`), community profile score, and HTTP `200` on repo & release URLs.
