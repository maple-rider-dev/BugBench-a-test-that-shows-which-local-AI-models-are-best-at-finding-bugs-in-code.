import json
import re
import types
from pathlib import Path

import pytest

import cases

ROOT = Path(__file__).resolve().parent.parent
ANSWERS = json.loads((ROOT / "answers.json").read_text(encoding="utf-8"))
FIXES = json.loads((ROOT / "tests" / "fixes.json").read_text(encoding="utf-8"))
IDS = [f"s{i:02d}" for i in range(1, 31)]
BUGGY = [s for s in IDS if ANSWERS[s]["has_bug"]]
CLEAN = [s for s in IDS if not ANSWERS[s]["has_bug"]]


def source(sample):
    return (ROOT / "samples" / f"{sample}.py").read_text(encoding="utf-8")


def load(code, name):
    module = types.ModuleType(name)
    exec(compile(code, name, "exec"), module.__dict__)
    return module


def apply_fix(sample):
    lines = source(sample).splitlines()
    for edit in sorted(FIXES[sample], key=lambda e: e["line"], reverse=True):
        lines[edit["line"] - 1:edit["line"]] = edit["replacement"]
    return "\n".join(lines) + "\n"


def test_counts():
    assert sorted(ANSWERS) == IDS
    assert sorted(p.stem for p in (ROOT / "samples").glob("*.py")) == IDS
    assert (len(BUGGY), len(CLEAN)) == (20, 10)
    assert sorted(FIXES) == BUGGY


@pytest.mark.parametrize("sample", BUGGY)
def test_check_fails_on_buggy_code(sample):
    module = load(source(sample), sample)
    with pytest.raises(Exception):
        getattr(cases, sample)(module)


@pytest.mark.parametrize("sample", BUGGY)
def test_check_passes_on_fixed_code(sample):
    getattr(cases, sample)(load(apply_fix(sample), sample))


@pytest.mark.parametrize("sample", CLEAN)
def test_check_passes_on_clean_code(sample):
    getattr(cases, sample)(load(source(sample), sample))


@pytest.mark.parametrize("sample", BUGGY)
def test_answer_points_at_the_fixed_line(sample):
    assert FIXES[sample][0]["line"] in ANSWERS[sample]["lines"]
    assert ANSWERS[sample]["bug_type"] and ANSWERS[sample]["explanation"]


@pytest.mark.parametrize("sample", IDS)
def test_length_and_no_hints(sample):
    code = source(sample)
    assert 10 <= len(code.splitlines()) <= 40
    assert "#" not in code
    assert not re.search(r"\b(bugs?|buggy|fix\w*|broken|wrong|incorrect|todo|clean)\b",
                         code, re.IGNORECASE)
