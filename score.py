"""Score the raw replies, then write the tables, charts and README leaderboard."""

import argparse
import csv
import json
import re
from pathlib import Path
from statistics import median
from typing import Optional

from pydantic import BaseModel, Field, StrictBool, ValidationError, model_validator

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
TOLERANCE = 1
BUG_OUTCOMES = ["caught", "wrong_location", "missed", "invalid", "timeout"]
CLEAN_OUTCOMES = ["passed", "false_alarm", "invalid", "timeout"]


class Reply(BaseModel):
    has_bug: StrictBool
    line: Optional[int] = Field(ge=1)
    bug_type: Optional[str]
    reason: str

    @model_validator(mode="after")
    def bug_needs_line(self):
        if self.has_bug and self.line is None:
            raise ValueError("a reported bug needs a line")
        return self


def parse_reply(text):
    """Return a Reply, or None if the text is not one valid JSON object.

    A Markdown code fence around the object is accepted; other text is not.
    """
    text = text.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1)
    try:
        return Reply.model_validate(json.loads(text))
    except (ValueError, ValidationError):
        return None


def judge(record, answer):
    """Turn one saved record into an outcome name."""
    if record["status"] == "timeout":
        return "timeout"
    reply = parse_reply(record["response"])
    if reply is None:
        return "invalid"
    if not answer["has_bug"]:
        return "false_alarm" if reply.has_bug else "passed"
    if not reply.has_bug:
        return "missed"
    near = any(abs(reply.line - line) <= TOLERANCE for line in answer["lines"])
    return "caught" if near else "wrong_location"


def summarize(outcomes, seconds, answers):
    """Count outcomes for one model and compute its rates."""
    bugs = [outcomes[s] for s in answers if answers[s]["has_bug"]]
    clean = [outcomes[s] for s in answers if not answers[s]["has_bug"]]
    caught_rate = bugs.count("caught") / len(bugs)
    clean_rate = clean.count("passed") / len(clean)
    return {
        "bugs": {name: bugs.count(name) for name in BUG_OUTCOMES},
        "clean": {name: clean.count(name) for name in CLEAN_OUTCOMES},
        "caught_pct": round(100 * caught_rate, 1),
        "clean_pct": round(100 * clean_rate, 1),
        "net_score": round(100 * (caught_rate + clean_rate - 1), 1),
        "median_seconds": round(median(seconds.values()), 2),
    }


def load_records(folder, answers):
    records = {}
    for sample in answers:
        path = folder / f"{sample}.json"
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            if record["status"] in ("ok", "timeout"):
                records[sample] = record
    return records


def score_all(raw, answers, info):
    """Score every complete model, best first. Incomplete ones are skipped."""
    models = []
    for folder in sorted(p for p in raw.iterdir() if p.is_dir()):
        records = load_records(folder, answers)
        if len(records) < len(answers):
            print(f"skipping {folder.name}: {len(records)}/{len(answers)} samples finished")
            continue
        name = next(iter(records.values()))["model"]
        outcomes = {s: judge(r, answers[s]) for s, r in records.items()}
        seconds = {s: r["seconds"] for s, r in records.items()}
        details = info["models"].get(name, {})
        models.append({"model": name, "size_gb": details.get("size_gb"),
                       "parameters": details.get("parameters"),
                       "quantization": details.get("quantization"),
                       **summarize(outcomes, seconds, answers), "outcomes": outcomes})
    models.sort(key=lambda m: (-m["net_score"], -m["caught_pct"], m["median_seconds"]))
    return models


def guess_rate(answers, samples_dir):
    """Chance, in percent, that a random line on a buggy sample counts as caught."""
    rates = []
    for sample, answer in answers.items():
        if answer["has_bug"]:
            count = len((samples_dir / f"{sample}.py").read_text(encoding="utf-8").splitlines())
            near = {n for line in answer["lines"]
                    for n in range(line - TOLERANCE, line + TOLERANCE + 1) if 1 <= n <= count}
            rates.append(len(near) / count)
    return round(100 * sum(rates) / len(rates), 1)


def leaderboard(models):
    rows = ["| # | Model | Net score | Bugs caught | Wrong line | Missed | False alarms "
            "| Invalid | Timeouts | Median time |",
            "|--:|:--|--:|--:|--:|--:|--:|--:|--:|--:|"]
    for rank, m in enumerate(models, 1):
        bugs, clean = m["bugs"], m["clean"]
        rows.append(
            f"| {rank} | `{m['model']}` | **{m['net_score']:+.0f}** "
            f"| {bugs['caught']}/{sum(bugs.values())} | {bugs['wrong_location']} "
            f"| {bugs['missed']} | {clean['false_alarm']}/{sum(clean.values())} "
            f"| {bugs['invalid'] + clean['invalid']} | {bugs['timeout'] + clean['timeout']} "
            f"| {m['median_seconds']:.2f} s |")
    return "\n".join(rows)


def replace_block(text, name, content):
    """Replace the text between <!-- name:start --> and <!-- name:end -->."""
    pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
    updated, count = re.subn(pattern, lambda m: m[1] + content + "\n" + m[2], text,
                             flags=re.DOTALL)
    if count != 1:
        raise ValueError(f"expected one {name} block, found {count}")
    return updated


def write_text(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-readme", action="store_true", help="leave README.md alone")
    args = parser.parse_args()

    answers = json.loads((ROOT / "answers.json").read_text(encoding="utf-8"))
    info = json.loads((RESULTS / "run_info.json").read_text(encoding="utf-8"))
    models = score_all(RESULTS / "raw", answers, info)
    if not models:
        raise SystemExit("No complete results. Run: python run.py")

    table = leaderboard(models)
    write_text(RESULTS / "scores.json", json.dumps(
        {"random_line_caught_pct": guess_rate(answers, ROOT / "samples"), "models": models},
        indent=2) + "\n")
    write_text(RESULTS / "leaderboard.md", table + "\n")
    with open(RESULTS / "per_sample.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["sample", "bug_type", "difficulty"] + [m["model"] for m in models])
        for sample, answer in answers.items():
            writer.writerow([sample, answer["bug_type"] or "clean", answer["difficulty"] or ""]
                            + [m["outcomes"][sample] for m in models])

    from charts import draw_all
    draw_all(models, answers, RESULTS)
    if not args.no_readme:
        readme = ROOT / "README.md"
        write_text(readme, replace_block(readme.read_text(encoding="utf-8"),
                                         "leaderboard", table))
    print(table)


if __name__ == "__main__":
    main()
