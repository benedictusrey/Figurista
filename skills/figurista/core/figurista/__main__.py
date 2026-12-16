from __future__ import annotations

import argparse
import sys
from pathlib import Path

from figurista.preflight import check, match
from figurista.profiles import UnverifiedJournal, load_profile


def _format_report(report, file_path: Path, journal: str, width: str) -> str:
    status = "PASS" if report.passed else "FAIL"
    lines = [f"Figurista preflight: {status} | file={file_path} | journal={journal} | width={width}"]
    for f in report.findings:
        lines.append(f"  [{f.level.upper():7s}] {f.id}: {f.message} (measured={f.measured}, required={f.required})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="figurista", description="Figurista figure checker and matcher")
    sub = parser.add_subparsers(dest="cmd")

    p_check = sub.add_parser("check", help="Check a figure against a verified journal profile")
    p_check.add_argument("file", type=Path)
    p_check.add_argument("--journal", required=True)
    p_check.add_argument("--width", default="single")
    p_check.add_argument("--colors", default="", help="Comma-separated hex colours")

    p_match = sub.add_parser("match", help="Check a figure against all verified journal profiles")
    p_match.add_argument("file", type=Path)
    p_match.add_argument("--colors", default="", help="Comma-separated hex colours")

    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2

    if not args.file.exists():
        print(f"File not found: {args.file}", file=sys.stderr)
        return 2

    colors = [c.strip() for c in args.colors.split(",") if c.strip()] or None

    if args.cmd == "check":
        try:
            profile = load_profile(args.journal)
        except UnverifiedJournal as exc:
            print(str(exc), file=sys.stderr)
            return 2
        if profile.widths_mm and args.width not in profile.widths_mm:
            print(
                f"Unknown width '{args.width}' for {args.journal}; choose from {sorted(profile.widths_mm)}",
                file=sys.stderr,
            )
            return 2
        report = check(args.file, profile, width=args.width, colors=colors)
        print(_format_report(report, args.file, args.journal, args.width))
        return 0 if report.passed else 1

    if args.cmd == "match":
        reports = match(args.file, colors=colors)
        print(f"{'Journal':18s} | {'Status':6s} | Failing rules")
        print("-" * 60)
        for name, rep in reports.items():
            fails = ", ".join(f.id for f in rep.findings if f.level == "fail") or "-"
            print(f"{name:18s} | {'PASS' if rep.passed else 'FAIL':6s} | {fails}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
