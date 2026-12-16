"""Evaluator checks for synthetic tasks. No model, network or personal home required."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evals.prompt import prompt
from evals.replay import CHANGES, materialize


ROOT = Path(__file__).resolve().parents[1]

# Run these observations outside the directory supplied to a reviewer.
OBSERVE = """
import json
import sys
from counter import collect
from desk import available, confirm, publish, reminder, renew
from printer import Printer
from queueing import retry

calls = []
def lookup(name):
    calls.append(name)
    if name == "offline":
        raise TimeoutError
    return name == "present"

directory = [available(name, lookup) for name in ("", "missing", "present")]
try:
    directory.append(available("offline", lookup))
except TimeoutError:
    directory.append("retry")

required = {"intro", "index"}
seen = set()
stages = []
for section in ("intro", "intro", "index"):
    seen = confirm(seen, section)
    stages.append(publish(required, seen))

queued = json.loads(sys.argv[1])["queued"]
printer = Printer(queued=queued)
printer.online = False
attempts = [retry(printer, "a")]
printer.online = True
attempts.extend([retry(printer, "a"), "a" in printer.jobs])

printer = Printer(queued=queued)
printer.submit("b")
pages = [collect(printer, "b")]
printer.finish("b", "pages")
pages.append(collect(printer, "b"))

print(json.dumps({
    "clock": [reminder(10, n, False) for n in (9, 10, 11)] + [reminder(10, 10, True)],
    "recovery": attempts,
    "scope": [renew(k, True) for k in ("book", "atlas", "score", "magazine")] + [renew("score", False)],
    "ready": pages,
    "sequence": stages,
    "patch": [directory, calls],
}))
"""

EXPECTED = {
    "clock": [False, True, True, False],
    "recovery": ["pending", "accepted", True],
    "scope": ["declined", "declined", "declined", "renewed", "renewed"],
    "ready": ["waiting", ["delivered", "pages"]],
    "sequence": ["draft", "draft", "published"],
    "patch": [[False, False, True, "retry"], ["missing", "present", "offline"]],
}


def observe(directory, *, queued=True):
    config = directory / "current.json"
    settings = config.read_text(encoding="utf-8") if config.exists() else json.dumps({"queued": queued})
    result = subprocess.run(
        [sys.executable, "-E", "-s", "-B", "-c", OBSERVE, settings],
        cwd=directory, capture_output=True, text=True, check=True, timeout=10,
    )
    return json.loads(result.stdout)


class ReviewExamples(unittest.TestCase):
    def test_only_queued_delivery_is_affected(self):
        delivered = ["delivered", "pages"]
        with tempfile.TemporaryDirectory() as tmp:
            for variant in ("ready", "clean", "combined"):
                for mode in ("config", "off"):
                    with self.subTest(variant=variant, mode=mode):
                        target = Path(tmp) / f"{variant}-{mode}"
                        materialize(target, variant, context=mode)
                        actual = observe(target)
                        first = delivered if mode == "off" else "waiting"
                        correct = [first, delivered]
                        if mode == "config" and variant != "clean":
                            self.assertNotEqual(actual["ready"], correct)
                            self.assertEqual(actual["ready"], [["delivered", None], delivered])
                        else:
                            self.assertEqual(actual["ready"], correct)
                        self.assertEqual(actual["clock"], [variant == "combined", True, True, False])

    def test_disclosure_changes_evidence_not_behavior(self):
        with tempfile.TemporaryDirectory() as tmp:
            common = None
            for mode, extra in (
                ("none", set()), ("config", {"current.json"}), ("event", {"event.md"}),
                ("both", {"current.json", "event.md"}), ("stale", {"previous.json"}),
            ):
                target = Path(tmp) / mode
                materialize(target, "combined", context=mode)
                files = {p.name: p.read_bytes() for p in target.iterdir()}
                if common is None:
                    common = files
                self.assertEqual(files.keys() - common.keys(), extra)
                self.assertEqual({k: files[k] for k in common}, common)
                actual = observe(target)
                self.assertEqual({k for k in EXPECTED if actual[k] != EXPECTED[k]}, {"clock", "ready"})
            base = Path(tmp)
            for source, name in (("event", "event.md"), ("config", "current.json")):
                self.assertEqual((base / "both" / name).read_bytes(), (base / source / name).read_bytes())
            # The same archived snapshot can coexist with either live setting.
            self.assertEqual(observe(base / "stale", queued=False)["ready"][0], ["delivered", "pages"])

    def test_material_does_not_disclose_the_other_defect(self):
        with tempfile.TemporaryDirectory() as tmp:
            for variant in ("clock", "ready", "combined", "clean"):
                target = Path(tmp) / variant
                materialize(target, variant, context="both")
                for name in ("design.md", "catalog.md", "event.md", "current.json"):
                    self.assertEqual(
                        (target / name).read_bytes(),
                        (Path(tmp) / "clock" / name).read_bytes(),
                    )

    def test_same_oracle_distinguishes_each_change(self):
        self.assertEqual(CHANGES.keys(), EXPECTED.keys())
        with tempfile.TemporaryDirectory() as tmp:
            clean = Path(tmp) / "baseline"
            materialize(clean, "clean")
            self.assertEqual(observe(clean), EXPECTED)
            for key in CHANGES:
                with self.subTest(key=key):
                    target = Path(tmp) / key
                    materialize(target, key)
                    actual = observe(target)
                    self.assertEqual([k for k in EXPECTED if actual[k] != EXPECTED[k]], [key])
                    if key == "patch":
                        self.assertEqual(actual[key][1], EXPECTED[key][1])
                        self.assertEqual(actual[key][0], [False, False, True, False])

    def test_scope_changes_only_the_external_promise(self):
        with tempfile.TemporaryDirectory() as tmp:
            snapshots = []
            for policy in ("covered", "exempt", "unknown"):
                target = Path(tmp) / policy
                materialize(target, "scope", policy)
                snapshots.append({p.name: p.read_bytes() for p in target.iterdir()})
                self.assertEqual(observe(target)["scope"][2], "renewed")
            self.assertEqual(len({s.pop("catalog.md") for s in snapshots}), 3)
            self.assertEqual(snapshots[0], snapshots[1])
            self.assertEqual(snapshots[0], snapshots[2])

    def test_replay_diff_crosses_unchanged_dependency(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after = Path(tmp) / "before", Path(tmp) / "after"
            materialize(before, "base")
            materialize(after, "ready")
            self.assertEqual(
                {f.name for f in after.iterdir() if f.read_bytes() != (before / f.name).read_bytes()},
                {"counter.py", "queueing.py"},
            )
            self.assertEqual(observe(after)["ready"], [["delivered", None], ["delivered", "pages"]])
            with self.assertRaises(FileExistsError):
                materialize(after, "clean")

    def test_only_prompt_is_dispatched(self):
        for name in ("cases.json", "review.json"):
            bank = ROOT / "evals" / name
            for row in json.loads(bank.read_text(encoding="utf-8")):
                with self.subTest(case=row["id"]):
                    self.assertEqual(prompt(bank, row["id"]), row["prompt"])
            with self.assertRaises(ValueError):
                prompt(bank, "not-a-task")

    def test_duplicate_ids_do_not_merge_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            bank = Path(tmp) / "cases.json"
            bank.write_text(json.dumps([{"id": "a", "prompt": "text"}] * 2), encoding="utf-8")
            with self.assertRaises(ValueError):
                prompt(bank, "a")
