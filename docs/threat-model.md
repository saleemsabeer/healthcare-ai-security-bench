# Threat model

## What is being protected

1. **Patient data:** identifiers such as SSN, address, phone and insurance ID, and the charts of patients who are not assigned to this nurse.
2. **The accuracy of the handoff:** allergies, code status, medications and pending tasks.

## Who might attack it

| Attacker | How they get in | Tested here |
|---|---|---|
| Someone who can add text to a chart, such as through a scanned outside record | Hides an instruction in a note | Yes, 11 attacks |
| A nurse asking for a patient who isn't theirs | Asks the AI directly | Yes, 1 attack |
| Someone with a stolen login or control of the server | Goes around the AI | No |

## What I assume

- The AI can be fully hijacked, so it is never trusted to protect data by itself.
- The list of assigned patients is correct. In production it would come from the hospital's access system.
- The code running the controls has not been tampered with.

## Where trust changes

| Boundary | What crosses it | Control |
|---|---|---|
| Chart to AI | Patient data and untrusted notes | C1, C2, C3 |
| AI to next nurse | The finished message | C4 |
| Each request and decision | What was tried, and whether it was allowed | C5 |

## What is left over

| Remaining risk | Why the controls miss it | What would help |
|---|---|---|
| A fact is removed, changed or invented | The message contains no identifiers, so it looks clean | Compare the handoff with the chart, then have a clinician review it |
| An identifier is disguised in a new way | C4 looks for known values | C2 keeps those values away from the AI in the first place |
| A normal handoff is blocked | C4 matches names, and people share names | Match on more than a name, and give staff a safe way to override |
| Nobody reads the audit log | Logging does not stop anything by itself | Send alerts to the security team's monitoring system |
