"""Report rendering for scan results."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from .models import ScanResult


def render_json(result: ScanResult) -> str:
    """Render a scan result as stable JSON."""
    return json.dumps(result.to_dict(), ensure_ascii=False, indent=2, sort_keys=True)


def render_markdown(result: ScanResult) -> str:
    """Render a scan result as a concise Markdown maintainer report."""
    lines: list[str] = [
        f"# Maintainer Report: {result.project_name}",
        "",
        f"- Generated: {datetime.now(timezone.utc).date().isoformat()}",
        f"- Repository: `{result.root}`",
        f"- Files scanned: {result.files_scanned}",
        f"- Maintainer readiness score: **{result.score()}/100**",
        "",
        "## Maintainer Assets",
        "",
    ]

    for name, present in sorted(result.maintainer_assets.items()):
        marker = "yes" if present else "no"
        lines.append(f"- {name}: {marker}")

    lines.extend(["", "## Ecosystem Hints", ""])
    lines.extend(_list_or_empty(result.ecosystem_hints, "No ecosystem markers detected."))

    lines.extend(["", "## Test Hints", ""])
    lines.extend(_list_or_empty(result.test_hints, "No test markers detected."))

    lines.extend(["", "## Release Hints", ""])
    lines.extend(_list_or_empty(result.release_hints, "No release markers detected."))

    lines.extend(["", "## Findings", ""])
    if result.findings:
        for finding in sorted(result.findings, key=lambda item: (_severity_rank(item.severity), item.path)):
            location = finding.path
            if finding.line is not None:
                location = f"{location}:{finding.line}"
            lines.append(f"- **{finding.severity}** `{finding.category}` at `{location}`: {finding.message}")
    else:
        lines.append("- No findings.")

    lines.extend(["", "## Codex-Ready Maintenance Tasks", ""])
    for task in result.codex_tasks:
        lines.append(f"- {task}")

    lines.append("")
    return "\n".join(lines)


def render_application_packet(result: ScanResult) -> str:
    """Render an evidence-first Codex for Open Source application packet."""
    lines = [
        f"# Codex for Open Source Application Packet: {result.project_name}",
        "",
        "This draft is designed to be edited with real public evidence before submission.",
        "",
        "## Repository",
        "",
        "- GitHub URL: TODO",
        "- Maintainer role: TODO",
        f"- Local scan score: {result.score()}/100",
        f"- Files scanned locally: {result.files_scanned}",
        "",
        "## Evidence To Fill In",
        "",
        "- Stars/forks/watchers: TODO",
        "- Package downloads or downstream users: TODO",
        "- Recent releases: TODO",
        "- Recent issues/PRs handled: TODO",
        "- Ecosystem importance or niche served: TODO",
        "",
        "## Project Summary Draft",
        "",
        (
            f"{result.project_name} is an open-source maintainer tool that helps repository owners "
            "produce repeatable health reports, identify missing maintainer assets, review local "
            "risk signals, and prepare focused Codex tasks for issue triage, PR review, release "
            "work, documentation, and security review."
        ),
        "",
        "## How Codex/API Credits Would Be Used",
        "",
    ]
    for task in result.codex_tasks:
        lines.append(f"- {task}")

    lines.extend(
        [
            "",
            "## Current Readiness Signals",
            "",
            f"- Ecosystems detected: {', '.join(result.ecosystem_hints) if result.ecosystem_hints else 'TODO'}",
            f"- Test signals: {', '.join(result.test_hints) if result.test_hints else 'TODO'}",
            f"- Release signals: {', '.join(result.release_hints) if result.release_hints else 'TODO'}",
            "",
            "## Gaps To Fix Before Applying",
            "",
        ]
    )

    gaps = [finding for finding in result.findings if finding.severity in {"high", "medium"}]
    if gaps:
        for finding in gaps[:12]:
            lines.append(f"- `{finding.path}`: {finding.message}")
    else:
        lines.append("- No high or medium gaps from the local scan.")

    lines.extend(
        [
            "",
            "## Submission Notes",
            "",
            "- Replace every TODO with public, verifiable evidence.",
            "- Do not include private keys, private configs, tokens, or private infrastructure details.",
            "- Do not claim adoption metrics that are not visible or independently verifiable.",
            "",
        ]
    )
    return "\n".join(lines)


def _list_or_empty(items: list[str], empty: str) -> list[str]:
    if not items:
        return [f"- {empty}"]
    return [f"- {item}" for item in items]


def _severity_rank(severity: str) -> int:
    return {"high": 0, "medium": 1, "low": 2}.get(severity, 3)
