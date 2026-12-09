"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from core import analyze, render

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

assert [row["fronds"] for row in report["tiers"]] == [1, 3, 9, 19, 9], report
assert [report["total_fronds"], report["total_tips"], report["taper_tips"], report["depth_tips"]] == [41, 21, 20, 1]
edge = {"initial_length_mm": 10, "minimum_length_mm": Decimal("2.5"), "maximum_depth": 10,
        "children": [{"copies": 2, "ratio": Decimal(".5")}]}
assert [tier["fronds"] for tier in analyze(edge)["tiers"]] == [1, 2, 4]
top = analyze(dict(edge, maximum_depth=0))
assert top["total_tips"] == top["depth_tips"] == 1
assert analyze(dict(edge, minimum_length_mm=10, maximum_depth=0))["taper_tips"] == 1
assert analyze(edge)["taper_pruned_children"] == 8
assert top["depth_pruned_children"] == 2
assert analyze(dict(edge, minimum_length_mm=10, maximum_depth=0))["depth_pruned_children"] == 0
assert report["total_fronds"] - 1 + report["taper_pruned_children"] + report["depth_pruned_children"] == 3 * report["total_fronds"]
precise = analyze(dict(edge, initial_length_mm=Decimal("999999.123456")))
assert "999999.123456 to 999999.123456" in render(precise)
assert "candidate children below taper cutoff" in render(report, show_pruning=True)
rejects({"initial_length_mm": 10, "minimum_length_mm": 1, "maximum_depth": 25,
         "children": [{"copies": 2, "ratio": 0.5}]})
rejects({"initial_length_mm": 10, "minimum_length_mm": 1, "maximum_depth": 3,
         "children": [{"copies": 1, "ratio": 1}]})

print("Synthetic sample and edge cases passed.")
