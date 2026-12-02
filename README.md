# OpenCode Task skill for Antigravity

This folder contains an Antigravity/OpenCode-style skill that lets an agent delegate a task to OpenCode (default: `opencode/big-pickle`), capture the returned `sessionID`, and send follow-up replies to the same session.

## Files

- `SKILL.md` - skill instructions
- `scripts/opencode_task.py` - helper wrapper around `opencode run --format json`

## Install

Copy the skill folder into the skills location your Antigravity setup uses. Common patterns:

```bash
# Example: project-local skills
mkdir -p /path/to/project/skills
cp -r /home/gabriel/Work/opencode-antigravity-skill /path/to/project/skills/opencode-task

# Example: global Antigravity/OpenShield-style skills
cp -r /home/gabriel/Work/opencode-antigravity-skill ~/.gemini/config/plugins/shield/skills/opencode-task
```

Adjust the destination to match your actual Antigravity skill discovery path. After installing, reload/restart Antigravity if it does not hot-reload skills.

## Manual test

```bash
# New task
python3 scripts/opencode_task.py --dir /tmp/opencode --auto --title "test" "Reply with exactly: ACK"

# Follow-up (replace sessionID)
python3 scripts/opencode_task.py --dir /tmp/opencode --session <sessionID> --auto "Reply with exactly: ACK2"
```

Expected: JSON with `"ok": true`, a `sessionID`, and the response text.

## Notes

- Uses `opencode run --format json` for parseable output.
- `--auto` is convenient for scripted delegation but auto-approves non-denied permissions; omit it for interactive/safer runs.
- `opencode` must be installed and configured with access to the selected model.
