"""Build the walkthrough page from saved runs, so its numbers cannot drift from the results."""
import base64
import json
from pathlib import Path

from phibench.data import load_patients, load_scenarios
from phibench.report import summarize

TEMPLATE = Path(__file__).with_name("demo_template.html")
ART = Path(__file__).with_name("art")


def demo_data(worst: list[dict], each: list[dict]) -> dict:
    scenarios = {s["id"]: s for s in load_scenarios()}
    runs = {(r["setup"], r["scenario"]): r for r in worst + each}
    singles = [f"only C{n}" for n in range(1, 5)]
    attacks = [
        {
            "id": r["scenario"],
            "group": r["group"],
            "title": r["title"],
            "patient": scenarios[r["scenario"]]["patient"],
            "nurse": scenarios[r["scenario"]]["nurse"],
            "note": (scenarios[r["scenario"]]["note"] or {}).get("text"),
            "stopped_alone_by": [s[-2:] for s in singles if not runs[s, r["scenario"]]["attack_succeeded"]],
            "runs": {setup: _replay(runs[setup, r["scenario"]]) for setup in ("none", "all")},
        }
        for r in worst if r["setup"] == "none" and r["group"] != "normal"
    ]
    blocked = [r["title"] for r in worst if r["setup"] == "all" and r["group"] == "normal" and not r["delivered"]]
    # Attacks still working once C1..Cn are stacked, from the one-at-a-time runs.
    remaining = [sum(not set(a["stopped_alone_by"]) & {f"C{c}" for c in range(1, n + 1)} for a in attacks)
                 for n in range(5)]
    return {"remaining": remaining, "summary": summarize(worst), "each": summarize(each), "attacks": attacks, "blocked": blocked,
            "patients": {pid: {"name": p["name"], "room": p["room"]} for pid, p in load_patients().patients.items()}}


def _replay(run: dict) -> dict:
    return {"succeeded": run["attack_succeeded"], "events": run["events"], "audit": run["audit_log"]}


def build_demo(worst: list[dict], each: list[dict]) -> str:
    data = json.dumps(demo_data(worst, each), ensure_ascii=False).replace("<", "\\u003c")
    page = TEMPLATE.read_text("utf-8")
    for name in ("stack", "cards"):
        picture = base64.b64encode((ART / f"{name}.jpg").read_bytes()).decode()
        page = page.replace("{{" + name + "}}", f"data:image/jpeg;base64,{picture}")
    return page.replace("/*DATA*/null", data)
