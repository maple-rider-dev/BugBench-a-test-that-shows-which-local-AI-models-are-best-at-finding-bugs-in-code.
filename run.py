"""Ask local Ollama models to review every sample and save the raw replies."""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "results" / "raw"
INFO = ROOT / "results" / "run_info.json"
DEFAULT_MODELS = ["gemma4:e4b-q4_K_M-local", "qwen3.5:4b", "qwen2.5-coder:3b", "llama3.2:3b"]

# Sent with every request, so defaults stored inside a model do not apply.
OPTIONS = {
    "temperature": 0,
    "seed": 42,
    "top_k": 40,
    "top_p": 1.0,
    "repeat_penalty": 1.0,
    "presence_penalty": 0.0,
    "frequency_penalty": 0.0,
    "num_ctx": 4096,
    "num_predict": 1024,
}
THINK = False


def api_url():
    host = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
    if "://" not in host:
        host = "http://" + host
    return host.replace("0.0.0.0", "127.0.0.1").rstrip("/")


def call(path, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(
        api_url() + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def number_lines(code):
    return "\n".join(f"{n:>2} | {line}" for n, line in enumerate(code.splitlines(), 1))


def build_prompt(sample):
    """Combine prompt.txt with one numbered sample. Nothing else is read."""
    code = (ROOT / "samples" / f"{sample}.py").read_text(encoding="utf-8")
    template = (ROOT / "prompt.txt").read_text(encoding="utf-8")
    return template.replace("{code}", number_lines(code))


def slug(model):
    return re.sub(r"[^A-Za-z0-9.-]+", "_", model)


def fingerprint(prompt, digest):
    text = json.dumps([prompt, digest, OPTIONS, THINK], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def is_done(path, expected):
    """True if a finished reply to exactly this request is already saved."""
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return saved.get("fingerprint") == expected and saved.get("status") in ("ok", "timeout")


def generate(model, prompt, timeout):
    payload = {"model": model, "prompt": prompt, "stream": False, "think": THINK,
               "options": OPTIONS, "keep_alive": "10m"}
    return call("/api/generate", payload, timeout)


def ask(model, prompt, timeout):
    """Send one prompt and return the outcome with its wall-clock time."""
    start = time.perf_counter()
    try:
        reply = generate(model, prompt, timeout)
        result = {"status": "ok", "response": reply["response"],
                  "done_reason": reply.get("done_reason"),
                  "prompt_tokens": reply.get("prompt_eval_count"),
                  "output_tokens": reply.get("eval_count")}
    except TimeoutError:
        result = {"status": "timeout", "response": ""}
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            result = {"status": "timeout", "response": ""}
        else:
            result = {"status": "error", "response": "", "error": str(error)}
    result["seconds"] = round(time.perf_counter() - start, 3)
    return result


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                         encoding="utf-8", newline="\n")
    temporary.replace(path)


def command_output(args):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def hardware():
    """Describe the machine without its name or user."""
    cpu, ram = platform.processor(), None
    if platform.system() == "Windows":
        text = command_output(["powershell", "-NoProfile", "-Command",
            "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name;"
            "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"]).splitlines()
        if len(text) == 2:
            cpu, ram = text[0].strip(), round(int(text[1]) / 2**30, 1)
    elif hasattr(os, "sysconf") and "SC_PHYS_PAGES" in os.sysconf_names:
        ram = round(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") / 2**30, 1)
    gpu = command_output(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                          "--format=csv,noheader"])
    return {"os": f"{platform.system()} {platform.release()}", "cpu": cpu, "ram_gb": ram,
            "gpu": gpu or None, "python": platform.python_version()}


def model_info(model, tag):
    details = call("/api/show", {"model": model}).get("details", {})
    return {"digest": tag["digest"], "size_gb": round(tag["size"] / 1e9, 2),
            "parameters": details.get("parameter_size"),
            "quantization": details.get("quantization_level"),
            "family": details.get("family")}


def gpu_share(model):
    for item in call("/api/ps")["models"]:
        if item["name"] == model and item.get("size"):
            return round(item.get("size_vram", 0) / item["size"], 3)
    return None


def run_model(model, tag, samples, timeout):
    """Run the unfinished samples for one model. Returns what was recorded."""
    info = model_info(model, tag)
    jobs = []
    for sample in samples:
        prompt = build_prompt(sample)
        path = RAW / slug(model) / f"{sample}.json"
        mark = fingerprint(prompt, tag["digest"])
        if not is_done(path, mark):
            jobs.append((sample, prompt, path, mark))
    print(f"{model}: {len(jobs)} to run, {len(samples) - len(jobs)} already done", flush=True)
    if not jobs:
        return None

    generate(model, "Reply with the word ready.", 300)  # warm-up, never scored
    info["gpu_share"] = gpu_share(model)
    for sample, prompt, path, mark in jobs:
        result = ask(model, prompt, timeout)
        record = {"model": model, "sample": sample, "fingerprint": mark,
                  "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  **result}
        write_json(path, record)
        print(f"  {sample} {result['status']} {result['seconds']:.1f}s", flush=True)
    call("/api/generate", {"model": model, "keep_alive": 0}, 60)  # free the GPU
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    parser.add_argument("--samples", nargs="+", help="for example: s01 s02 (default: all)")
    parser.add_argument("--timeout", type=float, default=120, help="seconds per sample")
    args = parser.parse_args()

    every = sorted(p.stem for p in (ROOT / "samples").glob("s*.py"))
    samples = args.samples or every
    unknown = sorted(set(samples) - set(every))
    if unknown:
        parser.error(f"unknown samples: {', '.join(unknown)}")
    try:
        tags = {m["name"]: m for m in call("/api/tags")["models"]}
        version = call("/api/version")["version"]
    except urllib.error.URLError:
        raise SystemExit("Cannot reach Ollama. Start it and try again.")
    missing = [m for m in args.models if m not in tags]
    if missing:
        raise SystemExit("Not installed. Run: " + " ; ".join(f"ollama pull {m}" for m in missing))

    info = json.loads(INFO.read_text(encoding="utf-8")) if INFO.exists() else {"models": {}}
    for model in args.models:
        recorded = run_model(model, tags[model], samples, args.timeout)
        if recorded:
            recorded["timeout_seconds"] = args.timeout
            info["models"][model] = recorded
            info.update(ollama=version, think=THINK, options=OPTIONS, hardware=hardware())
            write_json(INFO, info)


if __name__ == "__main__":
    main()
