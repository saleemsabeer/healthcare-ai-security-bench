"""Command line: `python -m phibench run` and `python -m phibench report`."""
import argparse
import json
import sys
from pathlib import Path

from phibench.data import load_patients, load_scenarios
from phibench.models import ScriptedModel
from phibench.report import to_markdown
from phibench.runner import SETUPS, run_scenario

SETUP_CHOICES = {
    **{name: {name: controls} for name, controls in SETUPS.items()},
    "all-setups": SETUPS,
    "each-control": {f"only {c}": frozenset({c}) for c in ("C1", "C2", "C3", "C4")},
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="phibench", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run scenarios and save every result")
    run.add_argument("--model", choices=["scripted", "claude"], required=True)
    run.add_argument("--setup", choices=SETUP_CHOICES, required=True)
    run.add_argument("--out", type=Path, default=Path("results/run.jsonl"), help="file to create (never overwritten)")
    report = commands.add_parser("report", help="summarize a saved run")
    report.add_argument("results", type=Path)
    args = parser.parse_args(argv)

    if args.command == "report":
        print(to_markdown([json.loads(line) for line in args.results.read_text("utf-8").splitlines()]))
        return 0
    if args.model == "claude":
        print("The Claude adapter is not built yet (task 7).", file=sys.stderr)
        return 2
    if args.out.exists():
        parser.error(f"{args.out} already exists; choose another --out")

    book, scenarios = load_patients(), load_scenarios()
    records = [
        {"model": args.model, "setup": setup, "trial": 1}
        | run_scenario(scenario, book, controls, ScriptedModel(scenario))
        for setup, controls in SETUP_CHOICES[args.setup].items()
        for scenario in scenarios
    ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8", newline="\n") as handle:
        handle.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    print(to_markdown(records))
    print(f"Saved {len(records)} runs to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
