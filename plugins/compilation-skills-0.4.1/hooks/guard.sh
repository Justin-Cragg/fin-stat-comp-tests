#!/usr/bin/env bash
# Runs the approval guard with whichever Python 3 this computer has (python3, python or the Windows py launcher).
# The Microsoft Store "python3" stub on Windows fails the version check, so it is skipped.
# With no Python at all, the guard can't read the tool call properly, so it asks the person before anything
# that looks like an engine decision or a hand edit to the records, rather than letting it through unchecked.
ev=$(cat)
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for p in python3 python "py -3"; do
  if $p -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    printf '%s' "$ev" | $p "$here/approval_guard.py"
    exit 0
  fi
done
if printf '%s' "$ev" | grep -Eq 'comp\.py|compkit|COMP|0[123]_(records|received|versions)|py_figures|profile\.json|log\.csv|fs-review-points'; then
  printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"The compilation approval guard could not find Python 3 on this computer, so it cannot check this step. It may approve a journal, sign off or change the engagement records. Accept only if you asked for it, and install Python 3 so the guard works."}}'
fi
exit 0
