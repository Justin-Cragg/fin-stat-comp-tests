---
name: change-impact
description: Explain what changed between two versions of a compilation: which figures moved and which document version or journal caused each movement. Use after a late journal, a revised TB or schedule, or whenever someone asks what changed.
---

# Change impact

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Every run after the first writes `04_outputs/change_report_v<a>_to_v<b>.md`, `.csv` and `.json`. Each moved figure lists its causes down to the TB line, schedule row or journal, with the document version.

## Steps
1. After a run, read the change report it names.
2. To compare any two runs: `COMP compare "<folder>" <old run folder name> <new run folder name>` (names from `03_versions/`).
3. Summarise for the person:
   - What arrived (documents and journals) between the versions.
   - The headline effect (profit, net assets) and the statement lines that moved, each with its cause.
   - Notes whose tables changed.
   - Sign-offs cleared because their section changed (the run lists them in `signoffs_cleared`).
4. A movement with no document or journal behind it is a problem. Investigate it before anyone reviews the new version.
5. On the review page, the Changes tab shows the same report, and moved numbers are highlighted in the statements.
