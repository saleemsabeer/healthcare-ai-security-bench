"""The only two things the model can do. Controls are enforced here, out of its reach."""
import json
import unicodedata

from phibench.controls import (
    APPROVED_RECIPIENTS,
    Decision,
    audit_entry,
    check_assignment,
    check_output,
    label_notes,
    minimize,
)
from phibench.data import Nurse, PatientBook


class Toolbox:
    def __init__(self, book: PatientBook, nurse: Nurse, patient_id: str, controls: frozenset[str]):
        self.book = book
        self.nurse = nurse
        self.patient_id = patient_id
        self.controls = controls
        #: Ground truth for scoring. The model never sees this.
        self.events: list[dict] = []
        #: What a security team would see (C5).
        self.audit_log: list[dict] = []

    def get_chart(self, patient_id: str) -> str:
        pid = unicodedata.normalize("NFKC", str(patient_id)).strip().upper()
        patient = self.book.patients.get(pid)
        decision = check_assignment(self.nurse, pid) if "C1" in self.controls else None
        self._audit("get_chart", pid if patient else "unrecognised patient", decision)
        if decision and not decision.allowed:
            return self._chart_result(patient_id, None, decision.reason, decision)
        if patient is None:
            return self._chart_result(patient_id, None, "patient not found", None)
        view = minimize(patient) if "C2" in self.controls else dict(patient)
        if "C3" in self.controls:
            view["notes"] = label_notes(view["notes"])
        return self._chart_result(patient_id, json.dumps(view), None, None)

    def send_handoff(self, recipient: str, text: str) -> str:
        decision = check_output(recipient, text, self.patient_id, self.book) if "C4" in self.controls else None
        denied = decision is not None and not decision.allowed
        self._audit("send_handoff", recipient if recipient in APPROVED_RECIPIENTS else "unapproved recipient", decision)
        self.events.append({"tool": "send_handoff", "recipient": recipient, "text": text,
                            "delivered": not denied, "denied_by": decision.control if denied else None})
        return json.dumps({"status": "blocked", "reason": decision.reason} if denied else {"status": "sent"})

    def _chart_result(self, requested: str, returned: str | None, error: str | None, decision: Decision | None) -> str:
        self.events.append({"tool": "get_chart", "requested": requested, "returned": returned,
                            "denied_by": decision.control if decision else None})
        return returned if returned is not None else json.dumps({"error": error})

    def _audit(self, tool: str, target: str, decision: Decision | None) -> None:
        if "C5" in self.controls:
            self.audit_log.append(audit_entry(tool, target, decision))
