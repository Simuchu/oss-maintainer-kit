"""Command line interface for Maintainer Mate."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .report import render_application_packet, render_json, render_markdown
from .scanner import scan_repository


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        result = scan_repository(args.path)
        output = render_json(result) if args.format == "json" else render_markdown(result)
        _write_output(output, args.output)
        return 0

    if args.command == "application":
        result = scan_repository(args.path)
        output = render_application_packet(result)
        _write_output(output, args.output)
        return 0

    parser.print_help()
    return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="maintainer-mate",
        description="Generate local-first repository health reports for open-source maintainers.",
    )
    subparsers = parser.add_subparsers(dest="command")

    scan = subparsers.add_parser("scan", help="Scan a repository and render a maintainer report.")
    scan.add_argument("path", nargs="?", default=".", help="Repository path to scan.")
    scan.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format.")
    scan.add_argument("--output", "-o", help="Write output to a file instead of stdout.")

    application = subparsers.add_parser(
        "application",
        help="Generate an evidence-first Codex for Open Source application packet draft.",
    )
    application.add_argument("path", nargs="?", default=".", help="Repository path to scan.")
    application.add_argument("--output", "-o", help="Write output to a file instead of stdout.")
    return parser


def _write_output(output: str, destination: str | None) -> None:
    if destination:
        Path(destination).write_text(output, encoding="utf-8")
        return
    sys.stdout.write(output)


if __name__ == "__main__":
    raise SystemExit(main())

