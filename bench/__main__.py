"""Command line: run a prompt live, or report on saved runs.

    python -m bench run v2            asks Claude about every order and saves runs/v2.jsonl
    python -m bench report v1 v2      grades saved runs and writes report.html
"""
import json
import sys
from pathlib import Path

from bench.report import build_report

ROOT = Path(__file__).resolve().parent.parent


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def load_cases():
    return {case["order"]["id"]: case for case in read_jsonl(ROOT / "cases" / "orders.jsonl")}


def run(version):
    # Only live runs need the SDK, so reports and tests work on a bare Python install.
    import anthropic

    from bench.agent import triage

    client = anthropic.Anthropic()
    prompt = (ROOT / "prompts" / f"{version}.md").read_text()
    # Write each answer as it arrives, so a failure halfway keeps the answers already paid for.
    with open(ROOT / "runs" / f"{version}.jsonl", "w") as run_file:
        for order_id, case in load_cases().items():
            run_file.write(json.dumps({"id": order_id, "answer": triage(client, prompt, case["order"])}) + "\n")


def report(versions):
    runs = {
        version: {row["id"]: row["answer"] for row in read_jsonl(ROOT / "runs" / f"{version}.jsonl")}
        for version in versions
    }
    cases = load_cases()
    for version, answers in runs.items():
        if answers.keys() != cases.keys():
            sys.exit(f"runs/{version}.jsonl does not answer exactly the orders in cases/orders.jsonl")
    (ROOT / "report.html").write_text(build_report(cases, runs))
    print(f"Wrote {ROOT / 'report.html'}")


if __name__ == "__main__":
    command, *versions = sys.argv[1:] or ["help"]
    if command == "run" and len(versions) == 1:
        run(versions[0])
    elif command == "report" and len(versions) >= 2:
        report(versions)
    else:
        sys.exit(__doc__)
