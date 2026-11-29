---
name: proofing
description: Proofread compiled financial statements for spelling, grammar, house style, leftover prior year wording and wording that contradicts the numbers. Use after a run, before review or before sending to the client.
---

# Proofing

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


## Automatic checks (every run)
The run writes these as `Proofing` checks: US spellings (NZ English required), repeated words, unfinished `[template prompts]` (including `[missing figure ...]` for a figure placeholder that names no figure), last year's dates left in the text, inconsistent entity names, notes that say "nil" while their table has a balance, and numbers typed into the wording that match a figure (`proof.typed_numbers`: replace each with the `{fig:<id>}` it names).

## Your pass
1. Read `04_outputs/v<n>/proof_text.txt` (the narrative text of the statements).
2. Read `<plugin root>/catalogue/wordlist.txt` (firm terms that are spelt correctly) and `<plugin root>/catalogue/style-guide.md`.
3. Check every sentence for spelling (NZ English), grammar, house style, and consistency with the numbers: direction words (increased, decreased), nil statements, counts, dates and names.
4. Fix wording at the source, in `05_template/blocks/` or `05_template/notes/`:
   - Apply plain spelling and typo fixes directly and list them in your reply.
   - Anything that changes meaning (a policy, a judgement, a disclosure) goes to the person as a proposed change. Don't apply it until they agree.
5. Re-run so the statements and the review page pick up the fixes.

## Wording changed since last year
Compare this year's narrative with last year's signed statements and list the paragraphs that changed, so the reviewer reads only what's new.
