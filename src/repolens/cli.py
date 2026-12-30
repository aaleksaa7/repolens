"""Command-line interface for RepoLens."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from repolens.analyzer import analyze_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repolens",
        description="Inspect a project directory and summarize its codebase.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Project directory (default: current directory)")
    parser.add_argument("--json", dest="json_path", help="Write the full JSON report to this file")
    parser.add_argument("--max-file-size", type=int, default=1_000_000,
                        help="Maximum file size in bytes to scan for text markers (default: 1000000)")
    parser.add_argument("--ignore", action="append", default=[],
                        help="Directory or file name to ignore; may be supplied more than once")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = analyze_project(
            args.path,
            max_file_size=args.max_file_size,
            ignore=set(args.ignore),
        )
    except (OSError, ValueError) as exc:
        print(f"repolens: error: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(f"RepoLens report: {report['root']}")
    print(f"Files: {summary['file_count']}")
    print(f"Text files scanned: {summary['scanned_text_files']}")
    print(f"Total size: {summary['total_size_bytes']:,} bytes")
    print(f"TODO/FIXME/XXX markers: {summary['marker_count']}")
    print("\nFile types:")
    for extension, count in summary["extension_counts"].items():
        print(f"  {extension}: {count}")

    if report["markers"]:
        print("\nMarkers:")
        for item in report["markers"]:
            print(f"  {item['path']}:{item['line']} [{item['marker']}] {item['text']}")

    if args.json_path:
        destination = Path(args.json_path).expanduser()
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"repolens: could not write JSON report: {exc}", file=sys.stderr)
            return 2
        print(f"\nJSON report written to: {destination}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
