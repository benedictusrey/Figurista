from __future__ import annotations

import importlib.resources
import json
import warnings
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import jsonschema

PROFILES_DIR = Path(str(importlib.resources.files("figurista") / "profiles"))
SCHEMA_PATH = PROFILES_DIR / "schema.json"
STALE_DAYS = 365


class UnverifiedJournal(Exception):
    """Raised when a requested journal has no verified profile."""


@dataclass(frozen=True)
class Source:
    url: str
    read_on: str
    status: str


@dataclass(frozen=True)
class PanelLabel:
    case: str
    pt: float
    weight: str


@dataclass(frozen=True)
class Profile:
    name: str
    widths_mm: dict[str, float]
    max_height_mm: float | None
    fonts: list[str]
    text_pt: tuple[float, float | None]
    panel_label: PanelLabel | None
    min_line_pt: float | None
    formats: list[str]
    rejected_formats: list[str]
    raster_dpi: dict[str, int]
    max_mb: float | None
    grayscale_required: bool
    alt_text_required: bool
    command: bool
    forbids: list[str]
    sources: list[Source]
    status: str = "read"
    graphical_abstract_px: tuple[int, int] | None = None


def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def list_profiles(
    status: str | None = None,
    profiles_dir: Path | None = None,
) -> list[str]:
    """Return sorted profile names, optionally filtered by top-level status."""
    root = profiles_dir or PROFILES_DIR
    names: list[str] = []
    for path in sorted(root.glob("*.json")):
        if path.name == "schema.json":
            continue
        if status is not None:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("status") != status:
                continue
        names.append(path.stem)
    return names


def load_profile(name: str, profiles_dir: Path | None = None) -> Profile:
    """Load, schema-validate, and check freshness of a named journal profile."""
    root = profiles_dir or PROFILES_DIR
    path = root / f"{name}.json"
    if not path.exists():
        available = ", ".join(list_profiles(profiles_dir=root))
        raise UnverifiedJournal(f"{name}: no verified profile (available: {available})")

    raw = json.loads(path.read_text(encoding="utf-8"))
    jsonschema.validate(instance=raw, schema=_schema())

    today = date.today()
    sources: list[Source] = []
    for item in raw["sources"]:
        src = Source(url=item["url"], read_on=item["read_on"], status=item["status"])
        if (today - date.fromisoformat(src.read_on)).days > STALE_DAYS:
            warnings.warn(
                f"Profile '{name}' source {src.url} was read on {src.read_on} (> {STALE_DAYS} days old).",
                UserWarning,
                stacklevel=2,
            )
        sources.append(src)

    pl_raw = raw["panel_label"]
    panel_label = (
        PanelLabel(case=pl_raw["case"], pt=float(pl_raw["pt"]), weight=pl_raw["weight"])
        if pl_raw is not None
        else None
    )
    ga_raw = raw.get("graphical_abstract_px")
    ga_px = (int(ga_raw[0]), int(ga_raw[1])) if ga_raw is not None else None

    return Profile(
        name=raw["name"],
        widths_mm={k: float(v) for k, v in raw["widths_mm"].items()},
        max_height_mm=float(raw["max_height_mm"]) if raw["max_height_mm"] is not None else None,
        fonts=list(raw["fonts"]),
        text_pt=(float(raw["text_pt"][0]), float(raw["text_pt"][1]) if raw["text_pt"][1] is not None else None),
        panel_label=panel_label,
        min_line_pt=float(raw["min_line_pt"]) if raw["min_line_pt"] is not None else None,
        formats=list(raw["formats"]),
        rejected_formats=list(raw["rejected_formats"]),
        raster_dpi={k: int(v) for k, v in raw["raster_dpi"].items()},
        max_mb=float(raw["max_mb"]) if raw["max_mb"] is not None else None,
        grayscale_required=bool(raw["grayscale_required"]),
        alt_text_required=bool(raw["alt_text_required"]),
        command=bool(raw["command"]),
        forbids=list(raw["forbids"]),
        sources=sources,
        status=raw["status"],
        graphical_abstract_px=ga_px,
    )
