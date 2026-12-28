import contextlib
import copy
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import progress  # noqa: E402


def blank() -> dict:
    """The real study plan with nothing completed, whatever its current state."""
    data = json.loads((ROOT / "progress.json").read_text(encoding="utf-8"))
    data["last_updated"] = None
    for domain in data["domains"]:
        for entry in progress.items(domain):
            entry["completed"] = None
    return data


class Workspace(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        for name in ("README.md", "labs", "domains"):
            source = ROOT / name
            copier = shutil.copytree if source.is_dir() else shutil.copy
            copier(source, self.root / name)
        self.save(blank())
        self.run_cli("render")

    def save(self, data):
        (self.root / "progress.json").write_bytes(progress.dump(data).encode())

    def load(self):
        return json.loads((self.root / "progress.json").read_text(encoding="utf-8"))

    def snapshot(self):
        return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def run_cli(self, *args):
        self.out, self.err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(self.out), contextlib.redirect_stderr(self.err):
            return progress.main(["--root", str(self.root), *args])


class CalculationTests(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(progress.overall_progress(blank()), 0)
        self.assertEqual(progress.percent(Fraction(0)), "0%")

    def test_one_complete_domain_contributes_its_weight(self):
        data = blank()
        for entry in progress.items(data["domains"][0]):
            entry["completed"] = "2026-01-01"
        self.assertEqual(progress.domain_progress(data["domains"][0]), 1)
        self.assertEqual(progress.overall_progress(data), Fraction(28, 100))

    def test_partial_domain(self):
        data = blank()
        entries = progress.items(data["domains"][1])
        entries[0]["completed"] = "2026-01-01"
        self.assertEqual(progress.overall_progress(data), Fraction(24, 100) / len(entries))

    def test_complete(self):
        data = blank()
        for domain in data["domains"]:
            for entry in progress.items(domain):
                entry["completed"] = "2026-01-01"
        self.assertEqual(progress.percent(progress.overall_progress(data)), "100%")
        self.assertNotIn("░", progress.bar(progress.overall_progress(data)))

    def test_almost_complete_is_not_shown_as_complete(self):
        self.assertEqual(progress.percent(Fraction(9999, 10000)), "99.9%")
        self.assertIn("░", progress.bar(Fraction(9999, 10000)))


class ValidationTests(unittest.TestCase):
    def rejects(self, message, change):
        data = copy.deepcopy(blank())
        change(data)
        with self.assertRaisesRegex(progress.ProgressError, message):
            progress.validate(data)

    def test_plan_is_valid(self):
        progress.validate(blank())

    def test_invalid_values(self):
        skill = lambda d: d["domains"][0]["tasks"][0]["skills"][0]  # noqa: E731
        future = (date.today() + timedelta(days=5)).isoformat()
        cases = [
            ("schema_version", lambda d: d.update(schema_version=2)),
            ("expected int", lambda d: d.update(schema_version=True)),
            ("expected int", lambda d: d["domains"][0].update(weight="28")),
            ("expected 1 to 100", lambda d: d["domains"][0].update(weight=-1)),
            ("add up to 101", lambda d: d["domains"][0].update(weight=29)),
            ("YYYY-MM-DD", lambda d: skill(d).update(completed=True)),
            ("YYYY-MM-DD", lambda d: skill(d).update(completed="20260101")),
            ("1.1.1.completed", lambda d: skill(d).update(completed="2026-02-30")),
            ("future", lambda d: skill(d).update(completed=future)),
            ("last_updated is older", lambda d: skill(d).update(completed="2026-01-01")),
            ("expected id 1.1.1", lambda d: skill(d).update(id="2.1.1")),
            ("skill 1: expected id", lambda d: skill(d).update(id="1.1.2")),
            ("plain text", lambda d: skill(d).update(title="a | b")),
            ("unknown field", lambda d: d["domains"][0].update(percent=50)),
            ("unknown skill", lambda d: d["domains"][0]["labs"][0].update(skills=["2.1.1"])),
            ("https URL", lambda d: d["certification"].update(guide_url="http://x.com")),
        ]
        for message, change in cases:
            with self.subTest(message):
                self.rejects(message, change)

    def test_incomplete_domains(self):
        cases = [
            ("weights add up to 76", lambda d: d["domains"].pop()),
            ("expected 1", lambda d: d["domains"].pop(0)),
            ("missing short_name", lambda d: d["domains"][0].pop("short_name")),
            ("missing tasks", lambda d: d["domains"][0].pop("tasks")),
            ("tasks: must not be empty", lambda d: d["domains"][0].update(tasks=[])),
            ("skills: must not be empty", lambda d: d["domains"][0]["tasks"][0].update(skills=[])),
            ("domains: must not be empty", lambda d: d.update(domains=[])),
        ]
        for message, change in cases:
            with self.subTest(message):
                self.rejects(message, change)

    def test_official_outline_is_enforced(self):
        def swap_weights(d):
            d["domains"][0]["weight"], d["domains"][1]["weight"] = 24, 28

        cases = [
            lambda d: d["domains"][0]["tasks"][0]["skills"].pop(),
            lambda d: d["domains"][3]["tasks"][0]["skills"].append(
                {"id": "4.1.7", "title": "Extra", "completed": None}
            ),
            swap_weights,
        ]
        for index, change in enumerate(cases):
            with self.subTest(index):
                self.rejects("official exam guide", change)

    def test_every_lab_has_a_plan_and_every_plan_a_lab(self):
        planned = re.findall(r"^### (lab-\d+)$", (ROOT / "labs/README.md").read_text("utf-8"), re.M)
        listed = [lab["id"] for domain in blank()["domains"] for lab in domain["labs"]]
        self.assertEqual(sorted(planned), sorted(listed))

    def test_root_must_be_an_object(self):
        with self.assertRaises(progress.ProgressError):
            progress.validate([])


class CommandTests(Workspace):
    def test_complete_updates_data_and_markdown(self):
        self.assertEqual(self.run_cli("complete", "1.1.1", "lab-01", "--date", "2026-01-02"), 0)
        data = self.load()
        self.assertEqual(data["domains"][0]["tasks"][0]["skills"][0]["completed"], "2026-01-02")
        self.assertEqual(data["last_updated"], date.today().isoformat())
        self.assertIn("- [x] `1.1.1`", (self.root / "domains/domain-1.md").read_text("utf-8"))
        self.assertIn("Completed 2026-01-02", (self.root / "labs/README.md").read_text("utf-8"))
        readme = (self.root / "README.md").read_text("utf-8")
        self.assertIn("| 2/27 |", readme)
        self.assertIn("| 2026-01-02 | `1.1.1`", readme)
        self.assertEqual(self.run_cli("check"), 0)

    def test_repeated_runs_change_nothing(self):
        self.run_cli("complete", "1.1.1", "--date", "2026-01-02")
        before = self.snapshot()
        self.run_cli("complete", "1.1.1")  # Must keep the original date.
        self.run_cli("render")
        self.assertEqual(self.snapshot(), before)
        self.assertIn("Already up to date", self.out.getvalue())

    def test_parallel_commands_lose_nothing(self):
        ids = [f"1.1.{n}" for n in range(1, 7)]
        script = str(ROOT / "scripts/progress.py")
        running = [
            subprocess.Popen(
                [sys.executable, script, "--root", str(self.root), "complete", item],
                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            ) for item in ids
        ]  # fmt: skip
        for process in running:
            _, error = process.communicate(timeout=60)
            self.assertEqual(process.returncode, 0, error)
        skills = self.load()["domains"][0]["tasks"][0]["skills"]
        self.assertEqual([s["id"] for s in skills if s["completed"]], ids)
        self.assertEqual(self.run_cli("check"), 0)

    def test_interrupted_update_is_recovered_by_render(self):
        real = os.replace
        calls = []

        def fail_on_second(source, target):
            calls.append(target)
            if len(calls) > 1:
                raise OSError(5, "I/O error")
            real(source, target)

        with mock.patch("os.replace", fail_on_second):
            self.assertEqual(self.run_cli("complete", "1.1.1"), 2)
        self.assertIn("1 of 3 files were updated", self.err.getvalue())
        self.assertEqual(self.load()["domains"][0]["tasks"][0]["skills"][0]["completed"], date.today().isoformat())
        self.assertEqual(self.run_cli("check"), 1)
        self.assertEqual(self.run_cli("render"), 0)
        self.assertEqual(self.run_cli("check"), 0)

    def test_documented_commands_work(self):
        for name in ("README.md", "scripts/README.md"):
            text = (ROOT / name).read_text("utf-8")
            for line in re.findall(r"^python scripts/progress\.py (.*)$", text, re.M):
                with self.subTest(line):
                    self.assertEqual(self.run_cli(*shlex.split(line, comments=True)), 0, self.err.getvalue())

    def test_future_completion_is_refused(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        self.assertEqual(self.run_cli("complete", "1.1.1", "--date", tomorrow), 2)
        self.assertIn("in the future", self.err.getvalue())

    def test_reopen_restores_the_checklist(self):
        page = self.root / "domains/domain-1.md"
        before = page.read_bytes()
        self.run_cli("complete", "1.1.1")
        self.assertNotEqual(page.read_bytes(), before)
        self.run_cli("reopen", "1.1.1")
        self.assertEqual(page.read_bytes(), before)

    def test_dry_run_writes_nothing(self):
        before = self.snapshot()
        self.assertEqual(self.run_cli("complete", "1.1.1", "--dry-run"), 0)
        self.assertIn("+- [x] `1.1.1`", self.out.getvalue())
        self.assertEqual(self.snapshot(), before)

    def test_check_detects_stale_files(self):
        data = self.load()
        data["domains"][0]["tasks"][0]["skills"][0]["completed"] = "2026-01-02"
        data["last_updated"] = "2026-01-02"
        self.save(data)
        before = self.snapshot()
        self.assertEqual(self.run_cli("check"), 1)
        self.assertIn("README.md", self.err.getvalue())
        self.assertEqual(self.snapshot(), before)

    def test_errors_write_nothing(self):
        before = self.snapshot()
        for args in (["1.1.1", "9.9.9"], ["1.1.1", "--date", "tomorrow"], ["1.1.1", "--date", "2999-01-01"]):
            with self.subTest(args):
                self.assertEqual(self.run_cli("complete", *args), 2)
                self.assertEqual(self.snapshot(), before)

    def test_corrupt_json(self):
        source = self.root / "progress.json"
        for content, message in (
            (b'{"schema_version": 1,', "invalid JSON at line 1"),
            (b"", "invalid JSON"),
            (b'{"a": 1, "a": 2}', "duplicate key"),
            (b"\xff\xfe", "cannot read"),
        ):
            with self.subTest(content):
                source.write_bytes(content)
                before = self.snapshot()
                self.assertEqual(self.run_cli("complete", "1.1.1"), 2)
                self.assertIn(message, self.err.getvalue())
                self.assertEqual(self.snapshot(), before)

    def test_manual_content_is_preserved(self):
        page = self.root / "domains/domain-1.md"
        manual = "\nMy notes: `código`, \\1 and \\g<0>.\n\n\n  trailing  \n"
        page.write_bytes(b"Intro\n" + page.read_bytes() + manual.encode())
        self.run_cli("complete", "1.1.1")
        text = page.read_bytes().decode()
        self.assertTrue(text.startswith("Intro\n# Domain 1"))
        self.assertTrue(text.endswith(manual))

    def test_crlf_files_keep_their_line_endings(self):
        page = self.root / "domains/domain-1.md"
        page.write_bytes(page.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.run_cli("check"), 0)
        self.run_cli("complete", "1.1.1")
        self.assertNotIn(b"\n", page.read_bytes().replace(b"\r\n", b""))

    def test_damaged_markers_stop_before_any_write(self):
        page = self.root / "domains/domain-4.md"
        original = page.read_text("utf-8")
        end = "<!-- progress:checklist:end -->"
        for damaged in (original.replace(end, ""), original + end):
            page.write_bytes(damaged.encode())
            before = self.snapshot()
            self.assertEqual(self.run_cli("complete", "1.1.1"), 2)
            self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
