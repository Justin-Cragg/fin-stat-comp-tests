---
name: py-roll-and-presentation-journals
description: Roll the prior year into this year's compilation: agree opening balances and retained earnings to last year's signed statements, roll forward presentation journals and propose correcting journals for anything the client didn't post. Use after the TBs are mapped.
---

# PY roll and presentation journals

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).


## Opening balances
1. `COMP tb-check "<folder>"` gives opening retained earnings against last year's signed closing.
2. If they differ, find why. The usual cause is last year's adjustments that the client never posted. Check last year's file for the firm's journal list.
3. Propose a correcting journal for each unposted adjustment:
   `COMP --who "agent:py-roll" journal "<folder>" add --type correcting --reason "Post FY<py> <what> not posted by client" --evidence "FY<py> signed statements, note <n>" --line "KJL:3100:4200" --line "KJL:1510:-4200:Prior year depreciation adjustment"`
   The fourth part of a line is the note category it shows under, so the reviewer sees it in the note.
4. These go on the client journal report at the end so the client posts them this time.

## Presentation journals
1. If last year's file has reclassification journals (the ones that turned the client's TB into the presented layout), save them as CSV with columns `journal_ref, reason, entity, account, amount` and run `COMP --who "agent:py-roll" journal "<folder>" rollforward --file <csv>`.
2. Each comes back as a proposed presentation journal with last year's amounts. Update the amounts for this year: reject the rolled one and add a fresh one with the right amounts, or confirm it still applies.
3. Prefer a mapping change over a presentation journal when the whole account moves every year. Mapping is simpler to review.

## Then
Ask a reviewer to approve the journals (adjustments register skill). After the next run, the `py.re.opening` check should pass.
