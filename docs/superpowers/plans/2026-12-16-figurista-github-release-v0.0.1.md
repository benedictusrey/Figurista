# Figurista v0.0.1 GitHub Release Preparation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans and ponytail to execute this plan cleanly task-by-task.

**Goal:** Harden `.gitignore` against accidental credential commits, add professional GitHub community-health files and issue/PR templates, add automated release-safety tests, update documentation counts, and create the local annotated git tag `v0.0.1`.

**Architecture:** Pair standard GitHub root files (`CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`) and `.github/` forms (without `.github/workflows/`) with automated YAML/secret/gitignore assertions in `tests/test_skill_files.py`.

**Tech Stack:** Python 3.13, `pytest`, `PyYAML`, GitHub Issue Forms, Git annotated tags.

**Spec:** Current user release request (public GitHub readiness, credential safety, `v0.0.1` tag).

## Global Constraints

- Do NOT create `.github/workflows/`.
- Do NOT push, publish, or modify `Figurista_development plan.md` or historical `docs/superpowers/*v2*`.
- Retain `README.md` disclaimer verbatim: `Independent project. Not affiliated with or endorsed by any publisher.`.
- Create local annotated tag `v0.0.1` on the final release commit.

## Review Focus

- Ensure `.gitignore` blocks `.env*`, private keys (`*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`), local credential files, and local agent configs (`.claude/settings.local.json`, `.codex/`, `.gemini/`).
- Validate `.github/ISSUE_TEMPLATE/*.yml` files parse cleanly via `yaml.safe_load`.
- Assert zero common API/token prefixes (`ghp_`, `github_pat_`, `sk-`, `AIza`, `AKIA`, private keys) appear in any tracked text file.
- Keep `pytest` total test count synchronized across `README.md`, `CHANGELOG.md`, `outputs/preflight-summary.md`, and `evals/results/report.md`.

---

### Task 1: Save Implementation Plan
- **Files:** `docs/superpowers/plans/2026-12-16-figurista-github-release-v0.0.1.md` (create).

### Task 2: Harden `.gitignore` & Add Governance / Template Files
- **Files:** `.gitignore`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/{config.yml,bug_report.yml,journal_profile.yml}`, `.github/PULL_REQUEST_TEMPLATE.md`.

### Task 3: Add Release-Safety Tests & Sync Docs
- **Files:** `tests/test_skill_files.py`, `README.md`, `CHANGELOG.md`, `outputs/preflight-summary.md`, `evals/results/report.md`.

### Task 4: Verify, Commit & Tag `v0.0.1`
- **Commands:** Link validator, `./.venv/Scripts/pytest.exe -q`, commit cleanly, `git tag -a v0.0.1`, confirm clean `git status --short` and post-commit `pytest -q`.
