---
name: adjustments-register
description: Raise, approve, reject and report journals in a compilation: firm correcting journals, client late journals, presentation and elimination journals. Use when anyone spots an adjustment, when the client sends a late journal, or to produce the journal list for the client.
---

# Adjustments register

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Journals are applied to the firm's adjusted TB (client TB plus approved journals). The client's ledger is never changed.

## Raise
`COMP --who "<who>" journal "<folder>" add --type <correcting|client_late|presentation|elimination> --reason "<why>" --evidence <doc id or description> --line "ENTITY:ACCOUNT:AMOUNT[:NOTE CATEGORY]" --line ...`
- Debit positive, credit negative, must balance, and each entity's lines must balance on their own (only elimination journals cross entities; use GROUP lines for a group-only adjustment).
- Choose the type by what the journal does: a presentation journal only reclassifies and can't change profit (the run fails `journal.type` if it does). Anything that changes profit is a correcting or client late journal, needs evidence, and correcting journals go on the client report.
- Give every line that lands in a note a note category, so the note shows it under that heading (without one it falls back to the account's own name). Name the category the way a reader of the statements would see it ("Loan interest accrued"), never a customer, supplier or invoice number: the category prints in the note. The proofing check `proof.working_labels` fails the draft if a working label gets through. For eliminations, use the note category of the line being eliminated (e.g. `KJI:4000:26000:Installation income`).
- Evidence written as a document ID (`D008`, or `D008 v2`) must be a logged, non-rejected document.
- Evidence is required (except presentation): a document ID from intake (e.g. an invoice or the client's email), or a working paper description. Log new evidence through document intake first.
- A client late journal: log the client's email or journal as a `journal` document first, then raise the journal with that document as evidence.
- When you raise one yourself, use `--who "agent:<skill>"` and tell the person it needs approval.
- A presentation (or elimination) journal can name a statement line instead of an account: `--line "RSP:bs.borrowings_nc:29891.81" --line "RSP:bs.borrowings_c:-29891.81"`. Use this for reclasses that have no client account to post to (current portion of a loan, customer credit balances, an overdraft). Never invent an account code such as `2100C`. These lines stay off the client journal report.
- See the figures before and after with `COMP tb "<folder>" --include-proposed`, or `COMP run "<folder>" --pro-forma`. Neither saves anything.

## Fix your own journal before it's approved
- Wrong amount or lines: `COMP --who "agent:<skill>" journal "<folder>" amend --id AJE-04 --line ... --line ... [--reason "..."] [--evidence ...]`. Give every line again; they replace the old ones. One journal per adjustment: amend it rather than raising a second journal that nets against the first.
- Not needed after all: `COMP --who "agent:<skill>" journal "<folder>" withdraw --id AJE-04 --reason "<why>"`. It stays in the register, marked withdrawn.
- Only the raiser can do either (any `agent:` name counts as the same raiser), and only while the journal is draft or proposed. Neither is a reviewer decision, so there's no permission prompt. Once someone has approved it, raise another journal for the difference instead.
- A `draft` journal (rolled forward without this year's amounts) can't be approved until it is amended.

## Approve or reject (people only)
The reviewer can do this in two ways. Tell the person both whenever journals are waiting:
- **On the review page.** The Journals tab lists what needs approval; the reviewer opens each journal, presses Approve or Reject, then **Export review** and gives you the file. Load it with `points import` (review-points skill). This is the easiest way when they are already reviewing on the page.
- **In their own words**, in this conversation, naming each journal. Then run the commands below under their name.

- `COMP --who "<reviewer name>" journal "<folder>" approve --id AJE-02`. Only run this when a named person has told you they approve that journal. The engine refuses agent names, and refuses the person who raised it.
- Journals above materiality need a second, different approver who also isn't the person who raised it. The status shows "awaiting second approval" until then. Names are compared ignoring case and spacing.
- Approval locks the journal's lines. If anyone edits them afterwards, the run leaves the journal out and fails `journal.changed`. Reject it and raise it again.
- Splitting one adjustment into smaller journals to stay under materiality defeats the second approval. Don't, and tell the person if you see it.
- `COMP --who "<reviewer>" journal "<folder>" reject --id AJE-02 --reason "<why>"`. Rejecting is a reviewer's decision: to drop your own proposed journal, withdraw it (above). An approved journal can only be rejected by a named person. A journal already reported to the client can't be rejected: raise a reversing journal.
- If a revised client TB already includes an approved journal, intake warns and the run fails `journal.in_tb`. Reject the journal (the client has posted it).

## After approval
Run the compilation (run skill). The change report shows every figure the journal moved, and the review page shows it as its own line under each account it touches.

## Report to the client
At the end of the engagement: `COMP journal "<folder>" report` writes `04_outputs/client_journals_<date>.md` and `.csv` listing approved firm correcting journals for the client to post, and marks them reported. Draft a cover email for the person to send with it. Use `--dry-run` to preview without marking.

## List
`COMP journal "<folder>" list` shows every journal, its status and lines.
