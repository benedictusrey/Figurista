from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Summary:
    wins: int
    total: int
    share: float
    ci_low: float
    ci_high: float
    wins_per_task: dict[str, int]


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


def summarise(votes: Iterable[dict]) -> Summary:
    """Aggregate blind pair votes into share, 95% Wilson CI, and wins per task."""
    vote_list = list(votes)
    total = len(vote_list)
    wins = sum(1 for v in vote_list if v.get("winner") == "figurista")
    share = (wins / total) if total else 0.0
    ci_low, ci_high = wilson_ci(wins, total)

    by_task: dict[str, int] = {}
    for v in vote_list:
        tid = str(v["task_id"])
        by_task.setdefault(tid, 0)
        if v.get("winner") == "figurista":
            by_task[tid] += 1

    return Summary(
        wins=wins,
        total=total,
        share=share,
        ci_low=ci_low,
        ci_high=ci_high,
        wins_per_task=by_task,
    )
