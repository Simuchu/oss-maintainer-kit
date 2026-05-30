"""Local repository scanner."""

from __future__ import annotations

import os
import re
from pathlib import Path

from .models import Finding, ScanResult

IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "target",
    ".idea",
    ".vscode",
}

TEXT_EXTENSIONS = {
    "",
    ".bash",
    ".cfg",
    ".conf",
    ".css",
    ".env",
    ".go",
    ".html",
    ".ini",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".py",
    ".rb",
    ".rs",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"),
    re.compile(
        r"(?i)\b[A-Za-z0-9_-]*(api[_-]?key|secret|token|password)[A-Za-z0-9_-]*\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+=]{16,}"
    ),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
]

TODO_PATTERN = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b", re.IGNORECASE)


def scan_repository(root: str | Path) -> ScanResult:
    """Scan a local repository and return maintainer-readiness data."""
    root_path = Path(root).expanduser().resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Repository path does not exist: {root_path}")
    if not root_path.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root_path}")

    files = list(_iter_files(root_path))
    file_names = {path.name.lower() for path in files}
    rel_paths = {_rel(path, root_path).lower() for path in files}

    findings: list[Finding] = []
    for path in files:
        findings.extend(_scan_file(root_path, path))

    maintainer_assets = _detect_maintainer_assets(file_names, rel_paths)
    ecosystem_hints = _detect_ecosystems(file_names, rel_paths)
    test_hints = _detect_tests(file_names, rel_paths)
    release_hints = _detect_release_hints(file_names, rel_paths)

    findings.extend(_asset_findings(maintainer_assets))
    codex_tasks = _codex_tasks(maintainer_assets, findings, test_hints, release_hints)

    return ScanResult(
        root=root_path,
        project_name=root_path.name,
        files_scanned=len(files),
        maintainer_assets=maintainer_assets,
        ecosystem_hints=ecosystem_hints,
        test_hints=test_hints,
        release_hints=release_hints,
        findings=findings,
        codex_tasks=codex_tasks,
    )


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = [name for name in dirs if name not in IGNORE_DIRS]
        for name in names:
            path = Path(current) / name
            if path.is_file():
                files.append(path)
    return sorted(files)


def _scan_file(root: Path, path: Path) -> list[Finding]:
    findings: list[Finding] = []
    rel = _rel(path, root)
    lowered = rel.lower()

    if _looks_sensitive_path(lowered):
        findings.append(
            Finding(
                category="sensitive-artifact",
                severity="high",
                path=rel,
                message="Sensitive-looking local artifact should not be committed to a public repo.",
            )
        )

    try:
        size = path.stat().st_size
    except OSError:
        return findings

    if size > 2_000_000:
        findings.append(
            Finding(
                category="large-file",
                severity="medium",
                path=rel,
                message="Large file may be generated output or unsuitable for source control.",
            )
        )
        return findings

    if path.suffix.lower() not in TEXT_EXTENSIONS:
        return findings

    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return findings

    for index, line in enumerate(text.splitlines(), start=1):
        if _line_has_todo_signal(line):
            findings.append(
                Finding(
                    category="maintenance-debt",
                    severity="low",
                    path=rel,
                    line=index,
                    message="TODO/FIXME-style marker found.",
                )
            )
        if _line_has_secret_signal(line):
            findings.append(
                Finding(
                    category="secret-signal",
                    severity="high",
                    path=rel,
                    line=index,
                    message="Secret-like value found. Review before publishing.",
                )
            )
    return findings


def _line_has_secret_signal(line: str) -> bool:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return False
    if "maintainer-mate: allow-secret" in stripped:
        return False
    if "example" in stripped.lower() or "placeholder" in stripped.lower():
        return False
    return any(pattern.search(stripped) for pattern in SECRET_PATTERNS)


def _line_has_todo_signal(line: str) -> bool:
    stripped = line.strip()
    comment_markers = ("#", "//", "/*", "*", "<!--")
    return stripped.startswith(comment_markers) and TODO_PATTERN.search(stripped) is not None


def _looks_sensitive_path(path: str) -> bool:
    sensitive_names = (
        "/keys/",
        "/clients/",
        ".pem",
        ".p12",
        ".mobileconfig",
        "id_rsa",
        "id_ed25519",
        "known_hosts",
    )
    normalized = f"/{path}"
    return any(marker in normalized for marker in sensitive_names)


def _detect_maintainer_assets(file_names: set[str], rel_paths: set[str]) -> dict[str, bool]:
    return {
        "readme": any(name.startswith("readme") for name in file_names),
        "license": any(name in {"license", "license.md", "license.txt", "copying"} for name in file_names),
        "contributing": any(name.startswith("contributing") for name in file_names),
        "security": any(name.startswith("security") for name in file_names),
        "code_of_conduct": any("code_of_conduct" in name or "code-of-conduct" in name for name in file_names),
        "changelog": any(name.startswith("changelog") or name == "changes.md" for name in file_names),
        "ci": any(path.startswith(".github/workflows/") for path in rel_paths),
        "issue_templates": any(path.startswith(".github/issue_template") for path in rel_paths),
        "pull_request_template": any("pull_request_template" in path for path in rel_paths),
        "dependabot": ".github/dependabot.yml" in rel_paths or ".github/dependabot.yaml" in rel_paths,
    }


def _detect_ecosystems(file_names: set[str], rel_paths: set[str]) -> list[str]:
    hints: list[str] = []
    checks = [
        ("Python", {"pyproject.toml", "requirements.txt", "setup.py", "poetry.lock"}),
        ("Node.js", {"package.json", "pnpm-lock.yaml", "yarn.lock", "package-lock.json"}),
        ("Go", {"go.mod", "go.sum"}),
        ("Rust", {"cargo.toml", "cargo.lock"}),
        ("Java", {"pom.xml", "build.gradle", "settings.gradle"}),
        ("Docker", {"dockerfile", "docker-compose.yml", "compose.yml"}),
        ("Shell", set()),
    ]
    for name, markers in checks:
        if markers and file_names.intersection(markers):
            hints.append(name)
    if any(path.endswith(".sh") for path in rel_paths):
        hints.append("Shell")
    return sorted(set(hints))


def _detect_tests(file_names: set[str], rel_paths: set[str]) -> list[str]:
    hints: list[str] = []
    if any(path.startswith("tests/") or path.startswith("test/") for path in rel_paths):
        hints.append("test directory")
    if "pytest.ini" in file_names or "tox.ini" in file_names:
        hints.append("Python test config")
    if any(path.endswith(".test.js") or path.endswith(".spec.ts") for path in rel_paths):
        hints.append("JavaScript/TypeScript tests")
    if any(path.endswith("_test.go") for path in rel_paths):
        hints.append("Go tests")
    if any(path.endswith(".rs") for path in rel_paths) and "cargo.toml" in file_names:
        hints.append("Rust testable crate")
    return sorted(set(hints))


def _detect_release_hints(file_names: set[str], rel_paths: set[str]) -> list[str]:
    hints: list[str] = []
    if any(name.startswith("changelog") for name in file_names):
        hints.append("changelog")
    if "pyproject.toml" in file_names or "package.json" in file_names or "cargo.toml" in file_names:
        hints.append("package metadata")
    if any(path.startswith(".github/workflows/") and "release" in path for path in rel_paths):
        hints.append("release workflow")
    return sorted(set(hints))


def _asset_findings(assets: dict[str, bool]) -> list[Finding]:
    findings: list[Finding] = []
    recommendations = {
        "readme": "Add a README that explains the project, install path, and first successful command.",
        "license": "Add an OSI-approved license before asking others to use or contribute.",
        "security": "Add SECURITY.md with private vulnerability reporting instructions.",
        "contributing": "Add CONTRIBUTING.md with local setup and pull request expectations.",
        "ci": "Add CI so contributors can see whether tests pass.",
    }
    for key, message in recommendations.items():
        if not assets.get(key):
            findings.append(
                Finding(
                    category="missing-maintainer-asset",
                    severity="medium",
                    path=key,
                    message=message,
                )
            )
    return findings


def _codex_tasks(
    assets: dict[str, bool],
    findings: list[Finding],
    test_hints: list[str],
    release_hints: list[str],
) -> list[str]:
    tasks = [
        "Review the highest-severity findings and propose the smallest safe fixes.",
        "Draft issue triage labels and first responses for reproducible bug reports.",
        "Review open pull requests for tests, docs, security-sensitive changes, and release impact.",
    ]
    if not test_hints:
        tasks.append("Generate a minimal regression test plan based on the public CLI/API surface.")
    if not release_hints:
        tasks.append("Draft a release checklist and changelog structure from current project files.")
    if not assets.get("security"):
        tasks.append("Draft SECURITY.md with private reporting guidance and supported versions.")
    if any(item.severity == "high" for item in findings):
        tasks.append("Perform a security-focused review before publishing this repository.")
    return tasks


def _rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()
