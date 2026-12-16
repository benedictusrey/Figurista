#!/usr/bin/env python3
"""Zero-install CLI shim for Figurista across Claude Code, Codex, and Antigravity."""
from __future__ import annotations

import sys
from pathlib import Path

_CORE_DIR = str(Path(__file__).resolve().parents[1] / "core")
if _CORE_DIR not in sys.path:
    sys.path.insert(0, _CORE_DIR)

from figurista.__main__ import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
