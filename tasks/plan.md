# Plan: Healthcare AI Security Bench V1

Status: approved; tasks 1-6 built 2026-12-28

## Order

```
data + scoring -> tools + runner (no controls) -> controls C1-C5 -> worst-case results
                                                                 -> Claude adapter -> real-model results
                                                                                   -> README + diagram
```

Everything through the worst-case results is free and runs offline. API access is needed only from task 7.

## Key decisions

- **Prove the attacks first.** Every attack must succeed with no controls before any control is written. Otherwise a pass means nothing.
- **One runner, swappable model.** The scripted stand-in and Claude use the same interface, tools and controls.
- **Controls sit in the tool layer.** The model cannot skip them.
- **Every run is saved** as JSONL, and the report is built only from saved runs.

## Risks

| Risk | Response |
|---|---|
| Scorer misses a leak | Test it against known leaks, including reformatted ones |
| Claude resists every attack | Report it; worst-case results carry the control evidence |
| Controls hurt normal use | Measured by usefulness and false blocks |
| Unexpected cost | $20 stop per run, 1-trial pilot first |

## Checkpoints

- **A, after task 4:** every attack succeeds with no controls
- **B, after task 6:** worst-case results with controls on
- **C, after task 7:** pilot run and measured cost, before the full run
