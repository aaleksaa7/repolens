import tempfile
import unittest
from pathlib import Path

from repolens.analyzer import analyze_project


class AnalyzeProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_counts_files_and_extensions(self):
        (self.root / "main.py").write_text("print('hello')\n", encoding="utf-8")
        (self.root / "README.md").write_text("# Demo\n", encoding="utf-8")

        report = analyze_project(self.root)

        self.assertEqual(report["summary"]["file_count"], 2)
        self.assertEqual(report["summary"]["extension_counts"], {".md": 1, ".py": 1})

    def test_finds_markers_with_line_numbers(self):
        (self.root / "app.py").write_text(
            "print('start')\n# TODO: improve this\n# FIXME handle edge case\n",
            encoding="utf-8",
        )

        report = analyze_project(self.root)

        self.assertEqual(report["summary"]["marker_count"], 2)
        self.assertEqual(report["markers"][0]["line"], 2)
        self.assertEqual(report["markers"][1]["marker"], "FIXME")

    def test_ignores_common_generated_directories(self):
        ignored = self.root / "node_modules"
        ignored.mkdir()
        (ignored / "dependency.js").write_text("TODO", encoding="utf-8")
        (self.root / "app.js").write_text("console.log('ok')", encoding="utf-8")

        report = analyze_project(self.root)

        self.assertEqual(report["summary"]["file_count"], 1)
        self.assertEqual(report["summary"]["marker_count"], 0)

    def test_skips_binary_files_for_marker_scanning(self):
        (self.root / "image.bin").write_bytes(b"\x00TODO\xff")

        report = analyze_project(self.root)

        self.assertEqual(report["summary"]["file_count"], 1)
        self.assertEqual(report["summary"]["scanned_text_files"], 0)

    def test_rejects_a_file_as_project_root(self):
        file_path = self.root / "file.txt"
        file_path.write_text("hello", encoding="utf-8")

        with self.assertRaises(NotADirectoryError):
            analyze_project(file_path)

    def test_rejects_negative_file_size_limit(self):
        with self.assertRaises(ValueError):
            analyze_project(self.root, max_file_size=-1)


if __name__ == "__main__":
    unittest.main()
