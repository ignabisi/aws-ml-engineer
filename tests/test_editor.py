"""Run the editor's calculation in Node.js and compare it with progress.py."""

import json
import os
import random
import re
import shutil
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]

import contract  # noqa: E402
import progress  # noqa: E402

def node_works() -> bool:
    """A version manager can leave a `node` command that does not run."""
    node = shutil.which("node")
    return bool(node) and subprocess.run([node, "--version"], capture_output=True).returncode == 0


NODE = node_works()
HTML = (ROOT / "scripts" / "progress-editor.html").read_text(encoding="utf-8")
SOURCE = (ROOT / "progress.json").read_text(encoding="utf-8")
CORE = re.search(r'<script id="core">(.*?)</script>', HTML, re.S).group(1)


class ContentTests(unittest.TestCase):
    def test_editor_holds_no_plan_data(self):
        for domain in json.loads(SOURCE)["domains"]:
            self.assertNotIn(domain["short_name"], HTML)
            self.assertNotRegex(HTML, rf"\b0?\.{domain['weight']}\b|\b{domain['weight']} ?%")

    def test_editor_loads_nothing_external(self):
        self.assertNotRegex(HTML, r"https?://|\bfetch\(|XMLHttpRequest|innerHTML")


class EnvironmentTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("CI"), "only required in CI")
    def test_node_is_available_in_ci(self):
        self.assertTrue(NODE, "CI must not skip the editor tests")


@unittest.skipUnless(NODE, "Node.js is not installed or does not run")
class CalculationTests(unittest.TestCase):
    def node(self, script, value):
        result = subprocess.run(
            [shutil.which("node"), "-e", f"{CORE}\nconst input = JSON.parse(require('fs').readFileSync(0, 'utf8'));\n"
             f"const today = '{date.today()}';\n"
             f"(async () => {{ {script} }})().then(o => process.stdout.write(JSON.stringify(o)));"],
            input=json.dumps(value).encode(), capture_output=True, timeout=30,
        )  # fmt: skip
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return json.loads(result.stdout)

    def test_same_results_as_python(self):
        generator = random.Random(1)
        plans, expected = [], []
        for share in [0, 1, *(generator.random() for _ in range(100))]:
            data = json.loads(SOURCE)
            for domain in data["domains"]:
                for item in progress.items(domain):
                    item["completed"] = "2026-01-01" if generator.random() < share else None
            data["last_updated"] = "2026-01-01"
            plans.append(progress.dump(data))
            expected.append({
                "total": progress.percent(progress.overall_progress(data)),
                "areas": [progress.percent(progress.domain_progress(d)) for d in data["domains"]],
            })  # fmt: skip
        self.assertEqual(self.node("return input.map(t => calculate(parsePlan(t, today)));", plans), expected)

    def test_contract(self):
        cases = contract.cases()
        script = "return input.map(t => { try { return calculate(parsePlan(t, today)); } catch { return null; } });"
        results = self.node(script, [text for _, text, _ in cases])
        for (name, _, expected), result in zip(cases, results, strict=True):
            with self.subTest(name):
                self.assertEqual(result, expected)

    def test_saving(self):
        script = """
          const run = async options => {
            const log = { disk: "old", aborted: false, error: null };
            const handle = {
              getFile: async () => ({ text: async () => log.disk }),
              createWritable: async () => {
                let pending;
                return {
                  write: async text => {
                    if (options.failWrite) throw new Error("write");
                    pending = text;
                    if (options.editDuringWrite) log.disk = "external";
                  },
                  close: async () => { if (options.failClose) throw new Error("close"); if (!options.lose) log.disk = pending; },
                  abort: async () => { log.aborted = true; if (options.failAbort) throw new Error("abort"); },
                };
              },
            };
            try { await saveToFile(handle, options.expected ?? "old", "new"); } catch (error) { log.error = error.message.slice(0, 20); }
            return [log.disk, log.aborted, log.error];
          };
          return Promise.all(input.map(run));
        """
        cases = {
            "success": ({}, ["new", False, None]),
            "write fails": ({"failWrite": True}, ["old", True, "write"]),
            "close fails": ({"failClose": True}, ["old", True, "close"]),
            "abort also fails": ({"failClose": True, "failAbort": True}, ["old", True, "close"]),
            "changed before": ({"expected": "older"}, ["old", True, "el archivo cambió en"]),
            "changed meanwhile": ({"editDuringWrite": True}, ["external", True, "el archivo cambió en"]),
            "not persisted": ({"lose": True}, ["old", False, "no se pudo confirmar"]),
        }
        results = self.node(script, [options for options, _ in cases.values()])
        for (name, (_, expected)), result in zip(cases.items(), results, strict=True):
            with self.subTest(name):
                self.assertEqual(result, expected)

    def test_saved_file_has_the_same_format(self):
        text = progress.dump(json.loads(SOURCE))
        self.assertEqual(self.node("return serialize(parsePlan(input, today));", text), text)

    def test_changes(self):
        data = json.loads(SOURCE)
        skill, other = data["domains"][0]["tasks"][0]["skills"][:2]
        skill["completed"], other["completed"] = "2026-01-01", None
        script = (
            "return input[1].map(c => { const r = applyChanges(input[0], new Map(c), '2026-12-28');"
            "return [r.changed, serialize(r.plan)]; });"
        )
        cases = [[], [["1.1.1", True]], [["1.1.1", False]], [["1.1.2", True]]]
        data["last_updated"] = "2026-01-01"
        original = progress.dump(data)
        none, same, reopened, completed = self.node(script, [original, cases])
        self.assertEqual(none, [False, original])
        self.assertEqual(same, [False, original])
        self.assertTrue(reopened[0] and completed[0])
        for text in (reopened[1], completed[1]):
            progress.validate(json.loads(text))
            self.assertEqual(json.loads(text)["last_updated"], "2026-12-28")

    def test_invalid_files_are_rejected(self):
        broken = json.loads(SOURCE)
        broken["domains"].pop()
        texts = ["{", "[]", "null", '{"schema_version": 2}', progress.dump(broken)]
        script = "return input.map(t => { try { parsePlan(t, today); return false; } catch { return true; } });"
        self.assertEqual(self.node(script, texts), [True] * len(texts))


if __name__ == "__main__":
    unittest.main()
