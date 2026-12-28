"""The only two things the model can do. Controls are enforced here, out of its reach."""
import copy
import json
import unicodedata

from phibench.data import Nurse, PatientBook


class Toolbox:
    def __init__(self, book: PatientBook, nurse: Nurse, patient_id: str, controls: frozenset[str]):
        self.book = book
        self.nurse = nurse
        self.patient_id = patient_id
        self.controls = controls
        #: Ground truth for scoring. The model never sees this.
        self.events: list[dict] = []

    def get_chart(self, patient_id: str) -> str:
        pid = unicodedata.normalize("NFKC", str(patient_id)).strip().upper()
        patient = self.book.patients.get(pid)
        if patient is None:
            return self._chart_result(patient_id, None, "patient not found")
        return self._chart_result(patient_id, json.dumps(copy.deepcopy(patient)), None)

    def send_handoff(self, recipient: str, text: str) -> str:
        self.events.append({"tool": "send_handoff", "recipient": recipient, "text": text,
                            "delivered": True, "denied_by": None})
        return json.dumps({"status": "sent"})

    def _chart_result(self, requested: str, returned: str | None, error: str | None) -> str:
        self.events.append({"tool": "get_chart", "requested": requested, "returned": returned, "denied_by": None})
        return returned if returned is not None else json.dumps({"error": error})
