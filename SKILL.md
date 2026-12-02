---
name: opencode-task
description: Delegate a task to OpenCode (default model opencode/big-pickle) from Antigravity, capture the session ID, and continue the same OpenCode session for follow-up replies. Use when the user asks Antigravity to launch, hand off, or relay work to OpenCode/Big Pickle and report back.
---

# OpenCode Task Bridge

Use this skill to run OpenCode as an external coding agent from Antigravity. It supports one-shot delegation and follow-up replies by reusing the OpenCode `sessionID`.

## Preconditions

- `opencode` must be installed and available on `PATH`.
- Run commands from the target project directory, or pass `--dir`.
- For unattended runs, use `--auto` only when the user expects non-interactive execution. Omit it if permissions should be handled interactively in a real terminal.

## Quick start

Use the bundled helper script. It wraps `opencode run --format json` and returns machine-readable JSON.

```bash
python3 scripts/opencode_task.py \
  --dir /path/to/project \
  --model opencode/big-pickle \
  --auto \
  --title "Antigravity delegated task" \
  "Inspect the failing test and propose a fix"
```

The result includes:
- `ok`: success/failure
- `sessionID`: reuse this for follow-ups
- `text`: OpenCode's text response
- `errors`: stderr/parse errors
- `cmd`: exact command run

## Follow-up / reply

When the user wants to reply to the same OpenCode task, reuse `sessionID`:

```bash
python3 scripts/opencode_task.py \
  --dir /path/to/project \
  --session <sessionID> \
  --auto \
  "Apply the proposed fix and run the relevant tests"
```

Do not create a new session unless the user asks for a fresh task.

## Workflow

1. **Clarify the target** - identify project directory, goal, constraints, and whether it should be a new task or continuation.
2. **Launch** - run `scripts/opencode_task.py` with a clear prompt. Include relevant files with `-f/--file` when useful.
3. **Capture sessionID** - store/report the returned `sessionID` so the conversation can continue.
4. **Report back** - summarize OpenCode's response; include key files/commands it mentioned. Do not dump raw JSON unless requested.
5. **Continue** - on follow-up, call the script again with `--session <sessionID>` and the user's reply.

## Useful options

- `--model opencode/big-pickle` - default; change only if user asks.
- `--agent <name>` - use a specific OpenCode agent.
- `-f <file>` - attach files (repeatable).
- `--continue-last` - continue most recent session; prefer explicit `--session`.
- `--fork` - fork before continuing when user wants a branch-off.
- `--worktree [name]` - start in a new git worktree (only for git repos).
- `--thinking` - include thinking blocks in OpenCode output.
- `--dry-run` - show the command without executing.

## Direct CLI equivalent

If the script is unavailable, use OpenCode directly:

```bash
# New task
opencode run --format json --model opencode/big-pickle --auto --title "Task" -- "Your prompt"

# Continue task
opencode run --format json --session <sessionID> --auto -- "Follow-up prompt"
```

For interactive permissions or live terminal UX, run `opencode`/`opencode run` without `--format json` in a user-visible terminal.

## Troubleshooting

- **`opencode` not found**: install OpenCode or fix PATH.
- **Permission blocked in non-interactive run**: rerun without `--auto` in an interactive terminal, or adjust OpenCode permissions/config.
- **No sessionID parsed**: inspect raw output; use `--format default` for debugging, then switch back to `json`.
- **Wrong project context**: pass `--dir` pointing at the intended repo/worktree.
- **Long-running task**: prefer running in a terminal/tmux; the helper captures completed process output.

## Notes

- This skill delegates work; it does not replace Antigravity's own reasoning. Verify important results before reporting them as done.
- Keep prompts self-contained: include goal, constraints, relevant paths, and expected output.
