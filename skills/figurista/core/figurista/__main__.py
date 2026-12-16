from __future__ import annotations

import argparse
import sys
from pathlib import Path

from figurista.advise import advise_dataset, format_advice
from figurista.palette import _hex_to_rgb
from figurista.preflight import check, format_report, match
from figurista.profiles import UnverifiedJournal, load_profile


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="figurista", description="Figurista data advisor, preflight checker, and matcher")
    sub = parser.add_subparsers(dest="cmd")

    p_advise = sub.add_parser("advise", help="Inspect dataset read-only and emit optimal figure blueprint")
    p_advise.add_argument("file", type=Path)
    p_advise.add_argument("--journal", default="neutral")
    p_advise.add_argument("--claim", default="")
    p_advise.add_argument("--json", action="store_true", dest="as_json")

    p_check = sub.add_parser("check", help="Check a figure against a verified journal profile")
    p_check.add_argument("file", type=Path)
    p_check.add_argument("--journal", required=True)
    p_check.add_argument("--width", default="single")
    p_check.add_argument("--colors", default="", help="Comma-separated hex colours")
    p_check.add_argument("--raster-kind", default="mixed", choices=["photo", "mixed", "line"])

    p_match = sub.add_parser("match", help="Check a figure against all verified journal profiles")
    p_match.add_argument("file", type=Path)
    p_match.add_argument("--colors", default="", help="Comma-separated hex colours")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2

    if not args.file.is_file():
        print(f"Input file not found (or is a directory): {args.file}", file=sys.stderr)
        return 2

    if args.cmd == "advise":
        import json as _json

        try:
            adv = advise_dataset(args.file, journal=args.journal, claim=args.claim)
        except (UnverifiedJournal, FileNotFoundError, ValueError, OSError) as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if args.as_json:
            print(_json.dumps(adv.to_dict(), indent=2))
        else:
            print(format_advice(adv))
        return 0

    colors = [c.strip() for c in args.colors.split(",") if c.strip()] or None
    if colors:
        for col in colors:
            try:
                _hex_to_rgb(col)
            except ValueError as exc:
                print(str(exc), file=sys.stderr)
                return 2

    if args.cmd == "check":
        try:
            profile = load_profile(args.journal)
        except UnverifiedJournal as exc:
            print(str(exc), file=sys.stderr)
            return 2
        valid_widths = set(profile.widths_mm)
        if profile.graphical_abstract_px is not None:
            valid_widths.add("graphical_abstract")
        if valid_widths and args.width not in valid_widths:
            print(
                f"Unknown width '{args.width}' for {args.journal}; choose from {sorted(valid_widths)}",
                file=sys.stderr,
            )
            return 2
        try:
            report = check(args.file, profile, width=args.width, colors=colors, raster_kind=args.raster_kind)
        except Exception as exc:
            print(f"Could not inspect '{args.file}': {exc}", file=sys.stderr)
            return 2
        print(format_report(report, args.file, args.journal, args.width))
        return 0 if report.passed else 1

    if args.cmd == "match":
        try:
            reports = match(args.file, colors=colors)
        except Exception as exc:
            print(f"Could not inspect '{args.file}': {exc}", file=sys.stderr)
            return 2
        print(f"{'Journal':18s} | {'Status':6s} | Failing rules")
        print("-" * 60)
        for name, rep in reports.items():
            fails = ", ".join(f.id for f in rep.findings if f.level == "fail") or "-"
            print(f"{name:18s} | {'PASS' if rep.passed else 'FAIL':6s} | {fails}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
