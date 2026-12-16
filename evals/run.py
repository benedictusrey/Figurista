from __future__ import annotations

import itertools
import json
import random
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, PngImagePlugin
from pypdf import PdfReader, PdfWriter

from figurista.export import _to_rgb


@dataclass(frozen=True)
class Run:
    task_id: str
    arm: str
    run_index: int
    output_path: Path | None = None


def plan(tasks: list[str], arms: list[str], runs: int) -> list[Run]:
    """Build the full experimental run matrix: len(tasks) * len(arms) * runs."""
    return [Run(task_id=t, arm=arm, run_index=r) for t in tasks for arm in arms for r in range(1, runs + 1)]


def _strip_metadata(src: Path, dest: Path) -> None:
    ext = src.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".tiff", ".tif"}:
        with Image.open(src) as im:
            dpi = im.info.get("dpi")
            rgb = _to_rgb(im)
            save_kw = {"dpi": dpi} if dpi else {}
            if ext == ".png":
                rgb.save(dest, format="PNG", pnginfo=PngImagePlugin.PngInfo(), **save_kw)
            elif ext in {".jpg", ".jpeg"}:
                rgb.save(dest, format="JPEG", quality=95, **save_kw)
            else:
                rgb.save(dest, format="TIFF", **save_kw)
        return
    if ext == ".pdf":
        reader = PdfReader(str(src))
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.add_metadata({})
        writer._root_object.pop("/Metadata", None)
        with dest.open("wb") as fh:
            writer.write(fh)
        return
    if ext == ".svg":
        txt = src.read_text(encoding="utf-8", errors="ignore")
        txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
        txt = re.sub(r"<metadata\b[^>]*>.*?</metadata>", "", txt, flags=re.S | re.I)
        dest.write_text(txt, encoding="utf-8")
        return
    shutil.copy2(src, dest)


def blind(runs: list[Run], seed: int, out_dir: Path | None = None, focal_arm: str = "figurista") -> list[dict]:
    """Pair focal_arm against every comparator arm (or all pairs), randomize sides, and strip metadata."""
    rng = random.Random(seed)
    by_slot: dict[tuple[str, int], list[Run]] = {}
    for r in runs:
        by_slot.setdefault((r.task_id, r.run_index), []).append(r)

    pairs: list[dict] = []
    idx = 0
    for (task_id, run_idx), group in sorted(by_slot.items()):
        if len(group) < 2:
            continue
        focal = next((g for g in group if g.arm == focal_arm), None)
        if focal is not None:
            raw_pairs = [(focal, other) for other in sorted((g for g in group if g.arm != focal_arm), key=lambda x: x.arm)]
        else:
            raw_pairs = list(itertools.combinations(sorted(group, key=lambda x: x.arm), 2))

        for arm_a, arm_b in raw_pairs:
            pair = [arm_a, arm_b]
            rng.shuffle(pair)
            left, right = pair[0], pair[1]
            idx += 1
            pair_id = f"pair_{idx:04d}"
            left_out = None
            right_out = None
            if out_dir is not None and (
                (left.output_path and left.output_path.exists()) or (right.output_path and right.output_path.exists())
            ):
                pdir = Path(out_dir) / pair_id
                pdir.mkdir(parents=True, exist_ok=True)
                raster_exts = {".png", ".jpg", ".jpeg", ".tiff", ".tif"}
                lext = left.output_path.suffix.lower() if left.output_path else ""
                rext = right.output_path.suffix.lower() if right.output_path else ""
                norm_raster = bool(lext != rext and lext in raster_exts and rext in raster_exts)
                if left.output_path and left.output_path.exists():
                    out_ext = ".png" if norm_raster else left.output_path.suffix
                    left_out = pdir / f"left{out_ext}"
                    if norm_raster and lext != ".png":
                        with Image.open(left.output_path) as im:
                            _to_rgb(im).save(left_out, format="PNG")
                    else:
                        _strip_metadata(left.output_path, left_out)
                if right.output_path and right.output_path.exists():
                    out_ext = ".png" if norm_raster else right.output_path.suffix
                    right_out = pdir / f"right{out_ext}"
                    if norm_raster and rext != ".png":
                        with Image.open(right.output_path) as im:
                            _to_rgb(im).save(right_out, format="PNG")
                    else:
                        _strip_metadata(right.output_path, right_out)
            comp = arm_b.arm if arm_a.arm == focal_arm else (arm_a.arm if arm_b.arm == focal_arm else arm_b.arm)
            pairs.append(
                {
                    "pair_id": pair_id,
                    "task_id": task_id,
                    "run_index": run_idx,
                    "comparator": comp,
                    "left_path": str(left_out) if left_out else None,
                    "right_path": str(right_out) if right_out else None,
                    "key": {"left": left.arm, "right": right.arm},
                }
            )
    if out_dir is not None:
        out_path = Path(out_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        (out_path / "blinding_key.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")
    return pairs
