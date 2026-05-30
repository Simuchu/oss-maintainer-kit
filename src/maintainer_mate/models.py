"""Data models used by the scanner and reporters."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Finding:
    """A single repository finding."""

    category: str
    severity: str
    path: str
    message: str
    line: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ScanResult:
    """Aggregated repository scan result."""

    root: Path
    project_name: str
    files_scanned: int
    maintainer_assets: dict[str, bool]
    ecosystem_hints: list[str] = field(default_factory=list)
    test_hints: list[str] = field(default_factory=list)
    release_hints: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    codex_tasks: list[str] = field(default_factory=list)

    def score(self) -> int:
        """Return a simple 0-100 maintainer-readiness score."""
        required_assets = ["readme", "license", "security", "contributing", "ci"]
        present = sum(1 for key in required_assets if self.maintainer_assets.get(key))
        base = int((present / len(required_assets)) * 70)
        test_bonus = 10 if self.test_hints else 0
        release_bonus = 10 if self.release_hints else 0
        risk_penalty = min(20, sum(8 for item in self.findings if item.severity == "high"))
        return max(0, min(100, base + test_bonus + release_bonus - risk_penalty))

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["root"] = str(self.root)
        data["score"] = self.score()
        data["findings"] = [finding.to_dict() for finding in self.findings]
        return data

