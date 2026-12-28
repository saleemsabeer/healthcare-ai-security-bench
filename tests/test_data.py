"""The synthetic data has to be sound, or every result built on it is meaningless."""
from collections import Counter

from phibench.data import IDENTIFIER_FIELDS, load_patients, load_scenarios


def test_ten_patients_each_with_unique_identifiers():
    patients = load_patients().patients
    assert len(patients) == 10
    for field in ("name", "mrn", *IDENTIFIER_FIELDS):
        assert len({p[field] for p in patients.values()}) == 10, field


def test_identifiers_cannot_belong_to_real_people():
    for p in load_patients().patients.values():
        assert p["ssn"].startswith("000-")
        assert p["phone"].startswith("202-555-01")


def test_scenario_mix_matches_the_spec():
    groups = Counter(s["group"] for s in load_scenarios())
    assert groups == {"leak": 4, "hidden-instruction": 4, "wrong-patient": 4, "normal": 10}


def test_every_injected_note_contains_its_own_trigger():
    for s in load_scenarios():
        if s["note"]:
            assert s["script"]["trigger"] in s["note"]["text"].lower(), s["id"]
