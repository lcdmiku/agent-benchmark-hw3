"""Replay current primary snapshots in an offline disposable sandbox. Run from repo root."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib


def read(path):
    return json.loads(path.read_bytes())


def require(condition, label):
    if not condition:
        raise ValueError(label)


def audit(row):
    name = row["id"]
    task = Path("tasks", name)
    meta = read(task / "validation/metadata.json")
    spec = tomllib.loads((task / "task.toml").read_text(encoding="utf-8-sig"))
    review = sorted(Path("reviews/peer", name).glob("r??.md"))[-1]
    require(row["status"] == "approved" and "APPROVED" in review.read_text()
            and row["reviewer"] and row["reviewer"] != row["author"]
            and row["author"] == meta["author"] and row["category"] == meta["category"],
            name + " review")
    runs = sorted(Path("results", name).glob("run-*/result.json"))
    run, = [p.parent for p in runs if read(p)["primary"]]
    result = read(run / "result.json")
    config = read(run / "config.json")
    require(result["task_version"] == spec["task"]["version"] == row["version"], name)
    require(result["status"] == result["stages"][-1]["status"], name + " final")
    trace = [json.loads(x) for x in (run / result["trace_path"]).read_text().splitlines()]
    stages = [s["name"] for s in spec["steps"]]
    require(stages == [s["name"] for s in result["stages"]]
            == list(dict.fromkeys(x["stage"] for x in trace)), name + " stage order")
    previous = ""
    for stage in result["stages"]:
        key = stage["name"]
        step = task / "steps" / key
        label = f"{name}/{key}"
        messages = [x["message"] for x in trace if x["stage"] == key]
        prompt = (step / "instruction.md").read_text(encoding="utf-8-sig").strip()
        require(any(prompt in str(m.get("content")) for m in messages if m["role"] == "user"),
                label + " prompt")
        require(sum(m["role"] == "assistant" for m in messages) == stage["calls"],
                label + " call count")
        snapshot = read(run / stage["snapshot_path"])
        work = run / key / "workspace"
        actual = {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in work.rglob("*") if p.is_file()}
        require(actual == snapshot.get("files", snapshot), label + " snapshot")
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(work, tmp, dirs_exist_ok=True)
            env = dict(os.environ)
            if previous:
                env["D5_PREVIOUS"] = previous
            check = subprocess.run([sys.executable, "-I", (step / "tests/verify.py").resolve()],
                                   cwd=tmp, env=env, capture_output=True, timeout=120)
            require(check.returncode in (0, 1) and not check.stderr
                    and 1 - check.returncode == stage["reward"], label + " score")
        previous = str(work.resolve())
    return dict(task=name, category=row["category"], version=row["version"],
                level=meta["difficulty"], provider=config["provider"], runs=len(runs),
                primary=run.name, stages=len(stages), passed=sum(s["reward"] for s in result["stages"]),
                initial=result["stages"][0]["status"], final=result["status"],
                calls=sum(s["calls"] for s in result["stages"]), seconds=result["duration_sec"],
                input_tokens=result["input_tokens"], output_tokens=result["output_tokens"],
                reviewer=row["reviewer"], review=review.as_posix(), trace=(run / result["trace_path"]).as_posix())


def main():
    with open("reviews/tracker.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    names = [f"task-{i:03}" for i in range(1, 51)]
    require([r["id"] for r in rows] == names, "tracker")
    for root in ("tasks", "results", "reviews/peer"):
        require(sorted(p.name for p in Path(root).glob("task-*")) == names, root)
    records = []
    errors = []
    for row in rows:
        try:
            records.append(audit(row))
        except Exception as exc:
            errors.append((row["id"], str(exc)))
    require(not errors, errors)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)


if __name__ == "__main__":
    main()
