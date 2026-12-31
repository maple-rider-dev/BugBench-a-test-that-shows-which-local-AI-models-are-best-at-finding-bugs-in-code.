import json
import urllib.error

import pytest

import run
import score

BUG = {"has_bug": True, "lines": [5, 9]}
CLEAN = {"has_bug": False, "lines": []}


def reply(has_bug=True, line=5, **extra):
    return json.dumps({"has_bug": has_bug, "line": line, "bug_type": "x", "reason": "y", **extra})


def record(text="", status="ok"):
    return {"status": status, "response": text}


@pytest.mark.parametrize("line, expected", [
    (3, "wrong_location"), (4, "caught"), (5, "caught"), (6, "caught"), (7, "wrong_location"),
    (8, "caught"), (10, "caught"), (11, "wrong_location")])
def test_line_tolerance(line, expected):
    assert score.judge(record(reply(line=line)), BUG) == expected


def test_other_outcomes():
    no_bug = record(reply(False, None))
    assert score.judge(no_bug, BUG) == "missed"
    assert score.judge(no_bug, CLEAN) == "passed"
    assert score.judge(record(reply()), CLEAN) == "false_alarm"
    assert score.judge(record("no idea"), BUG) == "invalid"
    assert score.judge(record(status="timeout"), CLEAN) == "timeout"


@pytest.mark.parametrize("text", [reply(), f"```json\n{reply()}\n```", f"```\n{reply()}```",
                                  f"\n {reply()} \n", reply(confidence=1)])
def test_valid_replies(text):
    assert score.parse_reply(text).line == 5


@pytest.mark.parametrize("text", [
    "", "null", "[]", "{}", reply()[:-1], "Sure! " + reply(), reply() + reply(),
    reply("true"), reply(line=None), reply(line=0), reply(line="line 5"),
    '{"has_bug": false}'])
def test_invalid_replies(text):
    assert score.parse_reply(text) is None


def test_summary():
    answers = {"a": BUG, "b": BUG, "c": CLEAN, "d": CLEAN}
    outcomes = {"a": "caught", "b": "missed", "c": "passed", "d": "invalid"}
    result = score.summarize(outcomes, {"a": 1, "b": 2, "c": 3, "d": 10}, answers)
    assert (result["caught_pct"], result["clean_pct"], result["net_score"]) == (50, 50, 0)
    assert result["median_seconds"] == 2.5
    assert result["clean"]["invalid"] == 1


def test_incomplete_model_is_skipped(tmp_path):
    folder = tmp_path / "m"
    folder.mkdir()
    (folder / "a.json").write_text(json.dumps(
        {"model": "m", "seconds": 1, **record(reply())}))
    assert score.score_all(tmp_path, {"a": BUG, "b": CLEAN}, {"models": {}}) == []


def test_replace_block():
    text = "a\n<!-- t:start -->\nold\n<!-- t:end -->\nb"
    assert score.replace_block(text, "t", "new") == text.replace("old", "new")
    with pytest.raises(ValueError):
        score.replace_block("nothing", "t", "new")


def test_prompt_has_only_the_template_and_numbered_sample():
    template = (run.ROOT / "prompt.txt").read_text(encoding="utf-8")
    code = (run.ROOT / "samples" / "s01.py").read_text(encoding="utf-8")
    prompt = run.build_prompt("s01")
    assert prompt == template.replace("{code}", run.number_lines(code))
    assert " 1 | def moving_average(values, size):" in prompt
    assert "s01" not in prompt


def test_resume_checks_the_fingerprint(tmp_path):
    path = tmp_path / "x.json"
    assert not run.is_done(path, "f")
    for status, expected in [("ok", True), ("timeout", True), ("error", False)]:
        run.write_json(path, {"fingerprint": "f", "status": status})
        assert run.is_done(path, "f") is expected
        assert not run.is_done(path, "other")


@pytest.mark.parametrize("error, status", [
    (TimeoutError(), "timeout"),
    (urllib.error.URLError(TimeoutError()), "timeout"),
    (urllib.error.URLError("refused"), "error")])
def test_failed_calls(monkeypatch, error, status):
    def fail(*args):
        raise error
    monkeypatch.setattr(run, "generate", fail)
    assert run.ask("m", "p", 1)["status"] == status
