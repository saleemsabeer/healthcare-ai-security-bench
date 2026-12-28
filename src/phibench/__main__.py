"""Command line: run, report and demo."""
import argparse
import json
import sys
from pathlib import Path

from phibench.data import load_patients, load_scenarios
from phibench.demo import build_demo
from phibench.models import ScriptedModel
from phibench.report import to_markdown
from phibench.runner import SETUPS, run_scenario

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORST = ROOT / "results" / "worst-case.jsonl"
DEFAULT_EACH = ROOT / "results" / "each-control.jsonl"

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
    demo = commands.add_parser("demo", help="build the walkthrough page from saved runs")
    demo.add_argument("--worst", type=Path, default=DEFAULT_WORST)
    demo.add_argument("--each", type=Path, default=DEFAULT_EACH)
    demo.add_argument("--out", type=Path, default=ROOT / "docs" / "demo.html")
    args = parser.parse_args(argv)

    if args.command == "report":
        print(to_markdown(_load(args.results)))
        return 0
    if args.command == "demo":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(build_demo(_load(args.worst), _load(args.each)), "utf-8", newline="\n")
        print(f"Built {args.out}")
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


def _load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


if __name__ == "__main__":
    sys.exit(main())
