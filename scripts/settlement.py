"""Build an immutable checkpoint and publish a verified settlement receipt."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add_summary(text, target):
    print(text, flush=True)
    with target.open("a") as stream:
        stream.write(text + "\n")


def build(args):
    args.directory.mkdir(parents=True, exist_ok=True)
    path = args.directory / "settlement.json"
    with Path("data/settlements.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    amounts = {row["id"]: int(row["cents"]) for row in rows}
    if len(rows) != len(amounts):
        raise ValueError("Duplicate settlement ID")
    result = {
        "rows": len(rows),
        "total_cents": sum(amounts.values()),
        "build_attempt": args.attempt,
        "run_id": args.run_id,
    }
    save(path, result)
    (args.directory / "settlement.sha256").write_text(digest(path) + "\n")
    if args.mode == "corrupt":
        path.write_text(path.read_text() + "\n")
    add_summary(
        f"CHECKPOINT attempt={args.attempt} rows={len(rows)} "
        f"total_cents={result['total_cents']}", args.summary,
    )


def publish(args):
    path = args.directory / "settlement.json"
    if digest(path) != (args.directory / "settlement.sha256").read_text().strip():
        add_summary("REFUSED: checkpoint digest mismatch", args.summary)
        return 23
    data = json.loads(path.read_text())
    if data["run_id"] != args.run_id:
        add_summary("REFUSED: checkpoint belongs to a different run", args.summary)
        return 24
    add_summary(
        f"VERIFIED build={data['build_attempt']} publish={args.attempt} "
        f"rows={data['rows']} total_cents={data['total_cents']}",
        args.summary,
    )
    if args.mode == "transient" and args.attempt == 1:
        add_summary("RETRYABLE: simulated publisher unavailable", args.summary)
        return 75
    save(Path("receipt.json"), {**data, "publish_attempt": args.attempt})
    add_summary("PUBLISHED: receipt.json", args.summary)
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("build", "publish"))
    parser.add_argument("mode", choices=("transient", "clean", "corrupt"))
    parser.add_argument("attempt", type=int)
    parser.add_argument("run_id", type=int)
    parser.add_argument("directory", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()
    if args.operation == "build":
        build(args)
        return 0
    return publish(args)


if __name__ == "__main__":
    sys.exit(main())
