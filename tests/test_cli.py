import tempfile
import unittest
from pathlib import Path

from maintainer_mate.cli import main


class CliTests(unittest.TestCase):
    def test_scan_command_writes_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            output = root / "report.md"

            exit_code = main(["scan", str(repo), "--output", str(output)])

            self.assertEqual(exit_code, 0)
            self.assertIn("Maintainer Report", output.read_text(encoding="utf-8"))

    def test_application_command_writes_packet(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            output = root / "application.md"

            exit_code = main(["application", str(repo), "--output", str(output)])

            self.assertEqual(exit_code, 0)
            self.assertIn("Application Packet", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

