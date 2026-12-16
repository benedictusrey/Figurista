from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable


@dataclass(frozen=True)
class Summary:
    wins: int
    total: int
    share: float
    ci_low: float
    ci_high: float
    wins_per_task: dict[str, int]
    per_comparator: dict[str, "Summary"] = field(default_factory=dict)


def wilson_ci(wins: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Compute 95% Wilson score confidence interval."""
    if total == 0:
        return 0.0, 1.0
    p = wins / total
    z2 = z * z
    denom = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * total)) / total)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def unblind_votes(raw_votes: Iterable[dict], blinding_key: list[dict]) -> list[dict]:
    """Decode blind left/right judge choices into arm names using blinding_key."""
    by_id = {p["pair_id"]: p for p in blinding_key}
    out: list[dict] = []
    for v in raw_votes:
        pid = v["pair_id"]
        if pid not in by_id:
            raise ValueError(f"Unknown pair_id '{pid}' in votes.")
        meta = by_id[pid]
        choice = str(v["choice"]).lower()
        if choice not in {"left", "right"}:
            raise ValueError(f"Invalid blind choice '{choice}' for {pid}; expected 'left' or 'right'.")
        out.append(
            {
                "pair_id": pid,
                "task_id": meta["task_id"],
                "comparator": meta["comparator"],
                "winner": meta["key"][choice],
            }
        )
    return out


def _summarize_flat(vote_list: list[dict]) -> Summary:
    total = len(vote_list)
    for v in vote_list:
        w = v.get("winner")
        if not w or str(w).lower() in {"left", "right", "tie", ""}:
            raise ValueError(f"Invalid unblinded winner '{w}'; decode blind votes with unblind_votes() first.")
    wins = sum(1 for v in vote_list if v.get("winner") == "figurista")
    share = (wins / total) if total else 0.0
    ci_low, ci_high = wilson_ci(wins, total)
    by_task: dict[str, int] = {}
    for v in vote_list:
        tid = str(v["task_id"])
        by_task.setdefault(tid, 0)
        if v.get("winner") == "figurista":
            by_task[tid] += 1
    return Summary(wins=wins, total=total, share=share, ci_low=ci_low, ci_high=ci_high, wins_per_task=by_task)


def summarise(votes: Iterable[dict]) -> Summary:
    """Aggregate unblinded pair votes into overall and per-comparator summaries with 95% Wilson CI."""
    vote_list = list(votes)
    overall = _summarize_flat(vote_list)
    by_comp: dict[str, list[dict]] = {}
    for v in vote_list:
        comp = v.get("comparator")
        if comp:
            by_comp.setdefault(str(comp), []).append(v)
    per_comp = {c: _summarize_flat(sub) for c, sub in sorted(by_comp.items())}
    return Summary(
        wins=overall.wins,
        total=overall.total,
        share=overall.share,
        ci_low=overall.ci_low,
        ci_high=overall.ci_high,
        wins_per_task=overall.wins_per_task,
        per_comparator=per_comp,
    )
