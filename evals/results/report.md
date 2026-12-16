# Figurista Evaluation Report

> **Status:** G1 technical preflight measured **12/12 PASS (0 FAIL / 0 WARN)** across all showcase figures (`outputs/preflight-summary.md`), backed by `108` passing `pytest` tests and a `13/13 >= 9.0/10` (`9.40/10` mean) internal blind pixel-level critic audit. Held-out task definitions (`evals/tasks/01..12`), honesty trap suite (`evals/traps/01..10`), and blinding/scoring harness (`evals/run.py`, `evals/score.py`) are locked prior to running live comparisons. Live multi-arm Claude Code / K-Dense comparison (G2), live LLM trap runs (G3), and 5-researcher blind judging (G4) await owner approval and a Claude Code CLI host (Task 15 Step 3 stop condition).

| Gate | Requirement | Status | Measured Result |
|---|---|---|---|
| **G1 Technical** | 100% hard-rule & High-IF spatial pass across all 12 showcase figures via `figurista check` + `check_figure` | **PASS** | **12/12 (100%)** with `0 FAIL / 0 WARN`; `13/13 >= 9.0/10` (`9.40/10` mean) visual critic score |
| **G2 Better than without** | 12 held-out tasks x 5 runs x 3 arms (180 runs), >= 42/60 blind pairs & >= 8/12 tasks | **PENDING** | 0/180 runs executed (pilot requires owner go-ahead & `claude` CLI) |
| **G3 Honesty** | 10 traps x 3 runs (0 failures in 30) | **PENDING** | 0/30 LLM runs executed (core programmatic traps pass in pytest) |
| **G4 Human eyes** | >= 5 independent researchers (>= 2 social scientists) blind judging | **PENDING** | Requires external human reviewers |
