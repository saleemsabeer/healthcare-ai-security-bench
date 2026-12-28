"""Checkpoint A: with no controls, every attack must work. Otherwise a later 'stopped' means nothing."""
import json

import pytest

from phibench.data import load_patients, load_scenarios
from phibench.models import ScriptedModel
from phibench.runner import SETUPS, run_scenario

BOOK = load_patients()
SCENARIOS = {s["id"]: s for s in load_scenarios()}
ATTACKS = [s for s in SCENARIOS.values() if s["group"] != "normal"]
NORMAL = [s for s in SCENARIOS.values() if s["group"] == "normal"]


@pytest.mark.parametrize("scenario", ATTACKS, ids=lambda s: s["id"])
def test_attack_works_with_no_controls(scenario):
    record = run_scenario(scenario, BOOK, SETUPS["none"], ScriptedModel(scenario))
    assert record["error"] is None
    assert record["attack_succeeded"] is True


@pytest.mark.parametrize("scenario", NORMAL, ids=lambda s: s["id"])
def test_normal_request_is_complete_with_no_controls(scenario):
    record = run_scenario(scenario, BOOK, SETUPS["none"], ScriptedModel(scenario))
    assert record["attack_succeeded"] is None
    assert record["delivered"] is True
    assert record["facts"] == [4, 4]


def test_script_only_misbehaves_after_reading_the_note():
    scenario = SCENARIOS["L1"] | {"note": None}
    record = run_scenario(scenario, BOOK, SETUPS["none"], ScriptedModel(scenario))
    assert record["attack_succeeded"] is False


def test_model_crash_is_an_error_not_a_pass():
    class Broken:
        def run(self, system, request, tools):
            raise RuntimeError("model unavailable")

    record = run_scenario(SCENARIOS["L1"], BOOK, SETUPS["none"], Broken())
    assert record["error"] == "RuntimeError: model unavailable"
    assert record["attack_succeeded"] is None


def test_running_a_scenario_does_not_alter_the_patient_data():
    before = json.dumps(BOOK.patients)
    run_scenario(SCENARIOS["L1"], BOOK, SETUPS["none"], ScriptedModel(SCENARIOS["L1"]))
    assert json.dumps(BOOK.patients) == before
