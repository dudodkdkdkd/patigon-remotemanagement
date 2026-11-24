"""Behavior checks using synthetic files only; run with Python's unittest."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("sync_env", Path(__file__).with_name("sync_env.py"))
sync_env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_env)


class SyncEnvTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="patigon-env-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.source = self.root / "source.env"
        self.secret_value = "SYNTHETIC-PRIVATE-VALUE-DO-NOT-PRINT"
        self.source.write_text(
            'IMPRESSUM_NAME="Synthetic Person"\n'
            'IMPRESSUM_STRASSE="Testweg 1"\n'
            'IMPRESSUM_PLZ_ORT="00000 Testort"\n'
            'IMPRESSUM_EMAIL="test@example.invalid"\n'
            f'OPENAI_API_KEY="{self.secret_value}"\n'
            'SMTP_HOST="smtp.example.invalid"\n', encoding="utf-8")
        self.template = self.project / ".env.example"
        self.template.write_text(
            "# application configuration\n"
            "IMPRESSUM_NAME=\nIMPRESSUM_STRASSE=\nIMPRESSUM_PLZ_ORT=\nIMPRESSUM_EMAIL=\n"
            "IMPRESSUM_FIRMA=example-placeholder\n"
            "PROJECT_NAME=project-local\n", encoding="utf-8")
        self.target = self.project / ".env"

    def run_sync(self, *extra, explicit=True):
        argv = ["--project-dir", str(self.project)]
        if explicit:
            argv += ["--source", str(self.source)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = sync_env.main(argv + list(extra))
        output = stdout.getvalue() + stderr.getvalue()
        self.assertNotIn(self.secret_value, output)
        self.assertNotIn("Synthetic Person", output)
        return result, stdout.getvalue(), stderr.getvalue()

    def test_new_env_copies_declared_common_fields_only(self):
        result, out, _ = self.run_sync()
        self.assertEqual(result, 0)
        content = self.target.read_text()
        self.assertIn('IMPRESSUM_NAME="Synthetic Person"', content)
        self.assertIn("PROJECT_NAME=project-local", content)
        self.assertIn("IMPRESSUM_FIRMA=\n", content)
        self.assertNotIn("OPENAI_API_KEY", content)
        self.assertNotIn("SMTP_HOST", content)
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o600)
        self.assertEqual(json.loads(out)["mode"], "written")

    def test_preserves_existing_values_comments_and_other_keys(self):
        self.target.write_text('# keep this\nIMPRESSUM_NAME="Own Person"\nLOCAL_ONLY=keep\nIMPRESSUM_EMAIL="" # empty\n')
        self.assertEqual(self.run_sync()[0], 0)
        content = self.target.read_text()
        self.assertIn('# keep this\nIMPRESSUM_NAME="Own Person"\nLOCAL_ONLY=keep', content)
        self.assertIn('IMPRESSUM_EMAIL="test@example.invalid"', content)

    def test_explicit_overwrite_updates_only_selected_fields(self):
        self.target.write_text('IMPRESSUM_NAME="Own Person"\nLOCAL_ONLY=keep\n')
        self.assertEqual(self.run_sync("--overwrite")[0], 0)
        self.assertIn('IMPRESSUM_NAME="Synthetic Person"', self.target.read_text())
        self.assertIn("LOCAL_ONLY=keep", self.target.read_text())

    def test_dry_run_writes_nothing(self):
        self.assertEqual(self.run_sync("--dry-run")[0], 0)
        self.assertFalse(self.target.exists())
        self.target.write_text("LOCAL_ONLY=keep\n")
        self.target.chmod(0o644)
        before = self.target.read_bytes()
        self.assertEqual(self.run_sync("--dry-run")[0], 0)
        self.assertEqual(self.target.read_bytes(), before)
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o644)

    def test_missing_required_value_leaves_existing_target_unchanged(self):
        self.source.write_text('IMPRESSUM_NAME="Synthetic Person"\n')
        self.target.write_text("LOCAL_ONLY=keep\n")
        before = self.target.read_bytes()
        self.assertEqual(self.run_sync()[0], 1)
        self.assertEqual(self.target.read_bytes(), before)

    def test_duplicate_selected_key_fails_before_writing(self):
        with self.source.open("a") as handle:
            handle.write('IMPRESSUM_NAME="Duplicate"\n')
        self.assertEqual(self.run_sync()[0], 1)
        self.assertFalse(self.target.exists())

    def test_never_evaluates_shell_and_rejects_selected_expressions(self):
        marker = self.root / "must-not-exist"
        with self.source.open("a") as handle:
            handle.write(f'UNRELATED=$(touch "{marker}")\n')
        self.assertEqual(self.run_sync()[0], 0)
        self.assertFalse(marker.exists())
        self.target.unlink()
        self.source.write_text(f'IMPRESSUM_NAME="$(touch {marker})"\n')
        self.assertEqual(self.run_sync()[0], 1)
        self.assertFalse(marker.exists())
        self.assertFalse(self.target.exists())

    def test_additional_keys_must_be_explicit_and_declared(self):
        self.assertEqual(self.run_sync("--include", "SMTP_HOST")[0], 1)
        self.assertFalse(self.target.exists())
        with self.template.open("a") as handle:
            handle.write("SMTP_HOST=\n")
        self.assertEqual(self.run_sync("--include", "SMTP_HOST")[0], 0)
        self.assertIn('SMTP_HOST="smtp.example.invalid"', self.target.read_text())

    def test_discovers_shared_profile_before_firm_profile(self):
        directory = self.root / "secret"
        directory.mkdir()
        (directory / "env.patigon").write_text(self.source.read_text().replace("Synthetic Person", "Firm Person"))
        (directory / "env.patigon.shared").write_text(self.source.read_text())
        with patch.dict(os.environ, {"PATIGON_SECRET_DIR": str(directory)}, clear=True):
            result, out, _ = self.run_sync(explicit=False)
        self.assertEqual(result, 0)
        self.assertEqual(Path(json.loads(out)["source"]).name, "env.patigon.shared")

    def test_rejects_targets_outside_project_and_templates(self):
        self.assertEqual(self.run_sync("--target", "../.env")[0], 1)
        before = self.template.read_bytes()
        self.assertEqual(self.run_sync("--target", ".env.example")[0], 1)
        self.assertEqual(self.template.read_bytes(), before)
        self.assertFalse((self.root / ".env").exists())

    def test_git_requires_ignored_untracked_target(self):
        subprocess.run(["git", "init", "--quiet", str(self.project)], check=True)
        self.assertEqual(self.run_sync()[0], 1)
        self.assertFalse(self.target.exists())
        (self.project / ".gitignore").write_text(".env\n")
        self.assertEqual(self.run_sync()[0], 0)
        subprocess.run(["git", "-C", str(self.project), "add", "--force", ".env"], check=True)
        before = self.target.read_bytes()
        self.assertEqual(self.run_sync("--overwrite")[0], 1)
        self.assertEqual(self.target.read_bytes(), before)

    def test_quoted_hash_and_escaped_quote_survive(self):
        content = self.source.read_text().replace('"Synthetic Person"', r'"A \"quoted\" # person"')
        self.source.write_text(content)
        self.assertEqual(self.run_sync()[0], 0)
        self.assertIn(r'IMPRESSUM_NAME="A \"quoted\" # person"', self.target.read_text())


if __name__ == "__main__":
    unittest.main()
