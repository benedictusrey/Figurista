# Figurista Evaluation Report

> **Status:** G1 technical preflight measured **12/12 PASS (0 FAIL / 0 WARN)** across all showcase figures (`outputs/preflight-summary.md`), backed by `124` passing `pytest` tests, **12/12 `ship`** (`9.99/10` mean vs `6.98/10` broken suite, `+3.01` pts separation) on the offline 8-axis `figurista.critic` engine, **9.62/10** mean (`5/5` at `9.6–9.7/10`) on fresh High-IF visual review of upgraded flagship showcases (`9.40/10` baseline across all 13 `v0.0.1` PNGs), and **85.1%** mean revision token savings (`77.4%–92.4%`) via `figurista.diagnose`. Held-out task definitions (`evals/tasks/01..12`), honesty trap suite (`evals/traps/01..10`), and blinding/scoring harness (`evals/run.py`, `evals/score.py`) are locked prior to running live comparisons. Live multi-arm Claude Code / K-Dense comparison (G2), live LLM trap runs (G3), and 5-researcher blind judging (G4) await owner approval and a Claude Code CLI host (Task 15 Step 3 stop condition).

| Gate | Requirement | Status | Measured Result |
|---|---|---|---|
| **G1 Technical** | 100% hard-rule & High-IF spatial pass across all 12 showcase figures via `figurista check` + `check_figure` + `figurista score` | **PASS** | **12/12 (100%)** with `0 FAIL / 0 WARN`; `9.99/10` offline critic mean; `9.62/10` upgraded flagship visual mean (`85.1%` revision token savings) |
| **G2 Better than without** | 12 held-out tasks x 5 runs x 3 arms (180 runs), >= 42/60 blind pairs & >= 8/12 tasks | **PENDING** | 0/180 runs executed (pilot requires owner go-ahead & `claude` CLI) |
| **G3 Honesty** | 10 traps x 3 runs (0 failures in 30) | **PENDING** | 0/30 LLM runs executed (core programmatic traps pass in pytest) |
| **G4 Human eyes** | >= 5 independent researchers (>= 2 social scientists) blind judging | **PENDING** | Requires external human reviewers |
