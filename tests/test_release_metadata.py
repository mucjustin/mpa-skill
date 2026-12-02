"""Guard against stale GitHub release versions and unsafe publishing workflows."""
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
script = ROOT / "tools/check_release.py"
spec = importlib.util.spec_from_file_location("release_checker", script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReleaseContractTests(unittest.TestCase):
    def test_version_matches_release_docs(self):
        self.assertEqual(module.skill_version(), "2.4.0")
        self.assertEqual(module.validate(), "2.4.0")

    def test_different_changelog_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills/mpa-skill").mkdir(parents=True)
            (root / "skills/mpa-skill/SKILL.md").write_text(
                '---\nname: mpa-skill\nmetadata:\n  version: "2.3.0"\n---\n',
                encoding="utf-8",
            )
            (root / "CHANGELOG.md").write_text(
                "## [Unreleased]\n\n## [2.2.0] - 2026-10-26\n\n## [2.1.0] - 2026-08-25",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "CHANGELOG"):
                module.validate(root)

    def test_version_comes_only_from_metadata(self):
        fixtures = [
            ('metadata:\n  version: "2.3.0"\n', "2.3.0"),
            ('version: "2.3.0"\n', None),
            ('metadata:\n  author: "test"\nother:\n  version: "2.3.0"\n', None),
            ('metadata:\n  version: "2.3.0"\n  version: "2.4.0"\n', None),
            ('metadata:\n  version: "2.3.0"\n  version: "next"\n', None),
            ('metadata:\n  version: "2.3.0"\nmetadata:\n  author: "test"\n', None),
            ('metadata:\n  version: "next"\n', None),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "skills/mpa-skill/SKILL.md"
            skill.parent.mkdir(parents=True)
            for fields, expected in fixtures:
                with self.subTest(fields=fields):
                    skill.write_text('---\nname: mpa-skill\n' + fields + '---\n',
                                     encoding="utf-8")
                    if expected:
                        self.assertEqual(module.skill_version(root), expected)
                    else:
                        with self.assertRaises(ValueError):
                            module.skill_version(root)

    def test_packaging_version_matches_skill_version(self):
        self.assertEqual(module.project_version(), "2.4.0")
        self.assertEqual(module.project_version(), module.skill_version())

    def test_packaging_drift_is_rejected(self):
        version = module.skill_version()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "skills", root / "skills")
            for name in ("CHANGELOG.md", "README.md", "README.en.md",
                         "docs/install-and-compatibility.md", f"docs/releases/v{version}.md"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text((ROOT / name).read_text(encoding="utf-8"), encoding="utf-8")
            (root / "pyproject.toml").write_text('[project]\nversion = "0.1.0"\n',
                                                 encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"pyproject\.toml version 0\.1\.0"):
                module.validate(root)

    def test_ci_gates_release_after_all_tests(self):
        source = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for required in (
            "needs: test",
            "github.event_name == 'push' && github.ref == 'refs/heads/main'",
            "contents: write",
            "gh release create",
            "gh release view",
            "SHA256SUMS",
            "tools/check_release.py",
            "--notes-file",
            "--target",
        ):
            with self.subTest(required=required):
                self.assertIn(required, source)

    def test_release_notes_are_complete(self):
        version = module.skill_version()
        notes = (ROOT / f"docs/releases/v{version}.md").read_text(encoding="utf-8")
        for term in (f"v{version}", "mpa-skill.zip", "SHA256SUMS", "SQLite", "WorkBuddy"):
            with self.subTest(term=term):
                self.assertIn(term, notes)


if __name__ == "__main__":
    unittest.main()
