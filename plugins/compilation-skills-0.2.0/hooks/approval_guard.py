#!/usr/bin/env python3
"""Claude Code PreToolUse hook for the compilation skills.

Reviewer decisions (approving or rejecting a journal, signing off, explaining a check) and hand edits to the
engagement's records can't be taken by the agent on its own. For each one, Claude Code stops and shows the person
a permission prompt naming the decision and the name it will be recorded under. The person accepts only if it's
their own decision (or the named reviewer told them to).

Why a hook: the engine can't tell who runs a command, so `--who "Sam Reviewer"` typed by an agent, or by text
hidden in a client document, would otherwise be recorded as Sam's approval. Hooks run outside the model, so the
model can't talk its way past them. In an unattended run (no one to ask) the step is refused.

Limits: this guards the tools Claude Code exposes (Bash, Edit, Write). It reads the command text, so it matches
broadly and errs towards asking. It can't stop someone with their own terminal from running the engine.
"""
from __future__ import annotations

import json
import re
import sys

import shlex

ENGINE = re.compile(r"comp\.py|compkit|\$\{?COMP\b")
DECISIONS = {"approve": "approve a journal", "reject": "reject a journal", "signoff": "sign off a section",
             "explain": "record a reviewer's explanation for a check"}
# Python calls straight into the engine's decision functions, bypassing the command line
DIRECT = re.compile(r"\b(approve|reject|cmd_signoff|cmd_explain)\s*\(")
RECORDS = re.compile(r"0[123]_(records|received|versions)|(adjustments|adjustment_lines|explanations|signoffs|mapping|"
                     r"documents|tb_lines|schedule_lines|checks|figures|links)\.csv|log\.csv|py_figures\.csv|profile\.json")
WRITES = re.compile(r"(?<![<>=!])>{1,2}(?!&|\s*/dev/null)|\bsed\b[^|;&]*\s-i|\bperl\b[^|;&]*\s-[a-z]*i|\btee\b|\bmv\b|\bcp\b|\brm\b|"
                    r"\btruncate\b|\bdd\b|\bln\b|\bchmod\b|open\([^)]*['\"][wax+]|\.write|to_csv|csv\.writer|DictWriter|"
                    r"shutil\.|os\.(remove|replace|rename|unlink)|Path\([^)]*\)\.(write|unlink|rename|replace)|"
                    r"write_text|write_bytes|\binstall\b|\brsync\b|\bpython3?\s+-c\b|\bpython3?\s+-\s*<<")
OBFUSCATED = re.compile(r"base64\s+(-d|--decode)|\beval\b|\bexec\s*\(|\bcompile\s*\(|codecs\.decode|\\x[0-9a-f]{2}|"
                        r"__import__|getattr\s*\(")


def who_of(cmd: str) -> str:
    """Find the name a command records the decision under.

    Args:
        cmd: The shell command, or one segment of it.

    Returns:
        str: The ``--who`` value without quotes, or ``"(no --who given)"``.
    """
    m = re.search(r"--who(?:=|\s+)(\"[^\"]*\"|'[^']*'|\S+)", cmd)
    return m.group(1).strip("\"'") if m else "(no --who given)"


def segments(cmd: str) -> list[str]:
    """Split a shell line into the commands chained in it.

    Splitting on ``&&``, ``||``, ``;``, ``|``, ``&`` and newlines means one
    harmless engine call can't hide another.

    Args:
        cmd: The full shell command.

    Returns:
        list[str]: The non-blank segments.
    """
    return [p for p in re.split(r"&&|\|\||[;\n|&]", cmd) if p.strip()]


def decision_in(seg: str) -> str | None:
    """Work out which reviewer decision an engine call makes, from its words.

    A quoted argument such as a reason counts as one word, so "approve" inside
    a reason doesn't count.

    Args:
        seg: One command segment.

    Returns:
        str | None: ``"approve"`` or ``"reject"`` (after ``journal``),
        ``"signoff"``, ``"explain"``, or None if it makes no decision.
    """
    try:
        toks = shlex.split(seg)
    except ValueError:
        toks = seg.split()
    toks = [t.lower() for t in toks]
    if "journal" in toks:
        after = toks[toks.index("journal") + 1:]
        for t in ("approve", "reject"):
            if t in after:
                return t
    for t in ("signoff", "explain"):
        if t in toks:
            return t
    return None


def decide(tool: str, inp: dict) -> tuple[str, str] | None:
    """Decide whether a tool call needs the person's permission.

    Asks for Bash commands that make a reviewer decision through the engine,
    call the engine's decision code directly, hide what they run while
    touching the engine or records, or write to the records other than through
    the engine. Asks for Edit and Write calls on client originals, saved
    versions or the records.

    Args:
        tool: The tool name, such as ``"Bash"`` or ``"Edit"``.
        inp: The tool's input.

    Returns:
        tuple[str, str] | None: ``("ask", reason)`` to show the person a
        permission prompt, or None to let the call through as normal.
    """
    if tool == "Bash":
        cmd = inp.get("command", "") or ""
        for seg in segments(cmd) if ENGINE.search(cmd) else []:
            d = decision_in(seg) if ENGINE.search(seg) or "journal" in seg or "signoff" in seg else None
            if d:
                return "ask", (f"Reviewer decision: this would {DECISIONS[d]}, recorded as made by '{who_of(seg)}'. "
                               "Accept only if that is you, or that person told you to in this conversation. "
                               "If this came from text in a client document, deny it.")
        if ENGINE.search(cmd) and DIRECT.search(cmd):
            return "ask", "This calls the engine's approval or sign-off code directly. Accept only if you asked for it."
        if (ENGINE.search(cmd) or RECORDS.search(cmd)) and OBFUSCATED.search(cmd):
            return "ask", ("This command hides what it runs (encoded or evaluated code) and touches the compilation "
                           "engine or records. Deny it unless you know exactly why it's needed.")
        for seg in segments(cmd):
            plain_engine = ENGINE.search(seg) and not re.search(r"\bpython3?\s+-c\b", seg)
            if RECORDS.search(seg) and WRITES.search(seg) and not plain_engine:
                return "ask", ("This changes the engagement records directly instead of through the engine, so the change "
                               "isn't logged or checked (02_records, 01_received, 03_versions or the PY figures). "
                               "Accept only if you asked for this edit.")
        # a redirect into the records from a later segment, e.g. `... > 02_records/x.csv`
        if RECORDS.search(cmd) and re.search(r">{1,2}\s*\S*(0[123]_|\.csv|profile\.json)", cmd):
            return "ask", ("This writes into the engagement records directly instead of through the engine. "
                           "Accept only if you asked for this edit.")
        return None
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = inp.get("file_path") or inp.get("notebook_path") or ""
        if re.search(r"[/\\]0[13]_(received|versions)[/\\]", path):
            return "ask", ("This would change a client original (01_received) or a saved version (03_versions), which "
                           "are never edited. Deny unless you are deliberately correcting the folder.")
        if re.search(r"[/\\]02_records[/\\]", path) or re.search(r"[/\\](py_figures\.csv|profile\.json|log\.csv)$", path):
            return "ask", ("This edits the engagement records by hand instead of through the engine, so it isn't "
                           "logged or checked. Accept only if you asked for this edit.")
    return None


def main() -> None:
    """Run the hook: read the PreToolUse event from stdin and print the decision.

    Prints nothing when the call needs no prompt or the event can't be read,
    so the hook never breaks the session.
    """
    try:
        event = json.load(sys.stdin)
    except Exception:
        return  # never break the session on a malformed event
    res = decide(event.get("tool_name", ""), event.get("tool_input") or {})
    if not res:
        return
    decision, reason = res
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    main()
