import tempfile
import unittest
from pathlib import Path

from maintainer_mate.report import render_application_packet, render_json, render_markdown
from maintainer_mate.scanner import scan_repository


def write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class ScannerTests(unittest.TestCase):
    def test_scan_detects_maintainer_assets_and_python_hints(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / "README.md", "# Demo\n")
            write(root / "LICENSE", "MIT\n")
            write(root / "SECURITY.md", "# Security\n")
            write(root / "CONTRIBUTING.md", "# Contributing\n")
            write(root / "pyproject.toml", "[project]\nname = 'demo'\n")
            write(root / ".github" / "workflows" / "ci.yml", "name: CI\n")
            write(root / "tests" / "test_demo.py", "def test_ok():\n    assert True\n")

            result = scan_repository(root)

        self.assertTrue(result.maintainer_assets["readme"])
        self.assertTrue(result.maintainer_assets["license"])
        self.assertTrue(result.maintainer_assets["security"])
        self.assertTrue(result.maintainer_assets["contributing"])
        self.assertTrue(result.maintainer_assets["ci"])
        self.assertIn("Python", result.ecosystem_hints)
        self.assertIn("test directory", result.test_hints)
        self.assertGreaterEqual(result.score(), 80)

    def test_scan_reports_missing_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / "main.py", "print('hello')\n")
            result = scan_repository(root)

        messages = [finding.message for finding in result.findings]
        self.assertTrue(any("README" in message for message in messages))
        self.assertTrue(any("license" in message.lower() for message in messages))
        self.assertLess(result.score(), 60)

    def test_scan_detects_todo_and_secret_like_values(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            secret_name = "API_" + "TOKEN"
            secret_value = "abcdefghijkl" + "mnopqrstuvwxyz123456"
            write(root / "app.py", f"{secret_name} = '{secret_value}'\n# TODO: add tests\n")
            result = scan_repository(root)

        categories = {finding.category for finding in result.findings}
        self.assertIn("secret-signal", categories)
        self.assertIn("maintenance-debt", categories)

    def test_scan_flags_sensitive_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / "keys" / "id_ed25519", "-----BEGIN " "OPENSSH PRIVATE KEY-----\n")
            write(root / "clients" / "phone.conf", "[Interface]\nPrivateKey = abc\n")
            result = scan_repository(root)

        paths = {finding.path for finding in result.findings}
        self.assertIn("keys/id_ed25519", paths)
        self.assertIn("clients/phone.conf", paths)

    def test_renderers_produce_expected_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / "README.md", "# Demo\n")
            result = scan_repository(root)

        markdown = render_markdown(result)
        json_output = render_json(result)
        application = render_application_packet(result)

        self.assertIn("# Maintainer Report:", markdown)
        self.assertIn('"project_name"', json_output)
        self.assertIn("Codex for Open Source Application Packet", application)
        self.assertIn("TODO", application)


if __name__ == "__main__":
    unittest.main()
