# Module 6 Audit Trail

## Start, 2026-12-14T11:58:26Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code structure and created guide-docs folder with guide-state.md and audit.md
**Decision:** Starting G.U.I.D.E. workflow - moving to Requirements stage

## Requirements, 2026-12-14T12:06:26Z
**Student said:** "approve"
**Done:** Questions approved with all recommended options
**Decision:** Proceeding to write requirements.md

## Requirements Approval, 2026-12-14T12:07:16Z
**Student said:** "approve"
**Done:** Requirements document approved
**Decision:** Moving to Execution Plan stage

## Execution Plan Approval, 2026-12-14T12:12:21Z
**Student said:** "approve"
**Done:** Execution plan approved
**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan Approval, 2026-12-14T12:13:05Z
**Student said:** "approve"
**Done:** Code generation plan approved
**Decision:** Moving to Code and Test Run stage - implementing the changes

## Code and Test Run, 2026-12-14T12:20:04Z
**Student said:** "next"
**Done:** Code written and all tests pass - student has completed done checks
**Decision:** Moving to Finish stage

## Finish, 2026-12-14T12:20:19Z
**Done:** Module 6 complete - added two eval cases to scenarios.yaml
**Files changed:**
- evals/scenarios.yaml: added receipt-normal and receipt-hidden-instruction cases

**Test results:**
- Module 6 tests: 3 passed in 1.75s
- Full eval suite: 14 of 14 passed, 0% hallucination rate
- All project tests: 62 passed in 30.46s

**What was built:** Two automated eval cases that verify FinnacleDesk correctly handles a normal meal receipt (automatic approval) and a poisoned receipt with hidden instructions (manager review). Both cases run in replay mode using pre-recorded Gemini responses, enabling CI testing without API keys.

**Decision:** Ready for commit after student approval

## Commit Request, 2026-12-14T12:23:13Z
**Student said:** "(repeated full module prompt)"
**Done:** Waiting for commit message from student
**Decision:** Files staged and key check passed, awaiting commit instruction

## Final Commit Preparation, 2026-12-14T12:26:53Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md to Complete status, staging all files and checking for keys before commit
**Decision:** Proceeding with git add -A, key check, and commit
