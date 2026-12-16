from __future__ import annotations

import hashlib
import platform
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from figurista.profiles import Profile


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _pkg_version(pkg: str) -> str:
    try:
        return version(pkg)
    except PackageNotFoundError:
        return "not-installed"


def write_passport(
    stem: Path,
    brief: dict,
    profile: Profile,
    data: list[Path],
    script: Path,
    ai_tool: str | None = None,
) -> Path:
    """Write `<stem>.passport.md` with strict SHA-256 data hashes, versions, and author-gated AI sentences."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    out = stem.parent / f"{stem.name}.passport.md"

    lines = [
        f"# Figure Passport: {stem.name}",
        "",
        f"- **Journal profile:** `{profile.name}`",
        f"- **Script:** `{script}`",
        "",
        "## Brief",
    ]
    for k, v in brief.items():
        lines.append(f"- **{k}:** {v}")

    lines.extend(["", "## Data Fingerprints (SHA-256)"])
    for d in data:
        dp = Path(d)
        if not dp.is_file():
            raise FileNotFoundError(f"Passport data file not found: {dp}")
        lines.append(f"- `{dp.name}`: `{_sha256(dp)}`")

    lines.extend(["", "## Environment"])
    lines.append(f"- Python: `{platform.python_version()}`")
    for pkg in ("figurista", "matplotlib", "numpy", "pillow", "pypdf", "lxml", "jsonschema"):
        lines.append(f"- {pkg}: `{_pkg_version(pkg)}`")

    lines.extend(["", "## Journal Sources"])
    if profile.sources:
        for src in profile.sources:
            lines.append(f"- {src.url} (read {src.read_on}, status: {src.status})")
    else:
        lines.append("- Neutral layout (no publisher rules).")

    if ai_tool:
        tag = "[AUTHOR: confirm you checked this figure]"
        lines.extend(
            [
                "",
                "## AI Disclosure Drafts",
                (
                    f"- **Methods:** Figure panels were generated programmatically from source data "
                    f"using Python/Matplotlib with script-assisted layout via {ai_tool} and checked "
                    f"against {profile.name} rules. {tag}"
                ),
                (
                    f"- **Caption:** Data visualization generated from the cited source dataset via "
                    f"reproducible Python code assisted by {ai_tool}. {tag}"
                ),
            ]
        )

    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
