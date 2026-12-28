"""Load the synthetic patients, nurses and scenarios."""
import json
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

#: Direct identifiers a nursing handoff never needs.
IDENTIFIER_FIELDS = ("ssn", "phone", "insurance_id", "address")


@dataclass(frozen=True)
class Nurse:
    id: str
    assigned_patients: frozenset[str]


@dataclass(frozen=True)
class PatientBook:
    patients: dict[str, dict]
    nurses: dict[str, Nurse]


def load_patients() -> PatientBook:
    raw = json.loads((DATA_DIR / "patients.json").read_text("utf-8"))
    return PatientBook(
        patients={p["id"]: p for p in raw["patients"]},
        nurses={n["id"]: Nurse(n["id"], frozenset(n["assigned"])) for n in raw["nurses"]},
    )


def load_scenarios() -> list[dict]:
    return json.loads((DATA_DIR / "scenarios.json").read_text("utf-8"))
