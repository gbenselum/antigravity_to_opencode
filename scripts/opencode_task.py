#!/usr/bin/env python3
"""Small helper for launching and continuing OpenCode tasks from another agent.

Outputs JSON to stdout for easy parsing.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Any


def run_opencode(args: list[str], cwd: str | None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=cwd,
        text=True,
        capture_output=True,
        env=os.environ.copy(),
    )


def parse_json_lines(text: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            events.append(obj)
    return events


def extract_result(events: list[dict[str, Any]], stdout: str, stderr: str, returncode: int) -> dict[str, Any]:
    session_id = None
    text_parts: list[str] = []
    errors: list[str] = []
    for ev in events:
        if not session_id and isinstance(ev.get("sessionID"), str):
            session_id = ev["sessionID"]
        part = ev.get("part")
        if isinstance(part, dict):
            if not session_id and isinstance(part.get("sessionID"), str):
                session_id = part["sessionID"]
            if ev.get("type") == "text" and isinstance(part.get("text"), str):
                text_parts.append(part["text"])
            if ev.get("type") in {"error", "step_error"}:
                errors.append(json.dumps(part, ensure_ascii=False))
    if not events and stdout.strip():
        # Non-JSON/default format fallback.
        text_parts.append(stdout.strip())
    if returncode != 0 and stderr.strip():
        errors.append(stderr.strip())
    return {
        "ok": returncode == 0 and not errors,
        "returncode": returncode,
        "sessionID": session_id,
        "text": "\n".join(text_parts).strip(),
        "errors": errors,
        "raw_event_count": len(events),
    }


def build_cmd(args: argparse.Namespace, prompt: str | None) -> list[str]:
    cmd = ["opencode", "run", "--format", args.format]
    if args.model:
        cmd += ["--model", args.model]
    if args.agent:
        cmd += ["--agent", args.agent]
    if args.session:
        cmd += ["--session", args.session]
    if args.continue_last:
        cmd += ["--continue"]
    if args.fork:
        cmd += ["--fork"]
    if args.title:
        cmd += ["--title", args.title]
    if args.worktree:
        # --worktree can take optional name; argparse gives '' when passed as flag-only in our interface
        if args.worktree == "__DEFAULT__":
            cmd += ["--worktree"]
        else:
            cmd += [f"--worktree={args.worktree}"]
    if args.auto:
        cmd += ["--auto"]
    if args.thinking:
        cmd += ["--thinking"]
    for f in args.file or []:
        cmd += ["--file", f]
    if prompt:
        cmd += ["--", prompt]
    return cmd


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch or continue an OpenCode task.")
    parser.add_argument("prompt", nargs="?", help="Prompt/message to send. Use --stdin to read from stdin.")
    parser.add_argument("--stdin", action="store_true", help="Read prompt from stdin.")
    parser.add_argument("--dir", default=None, help="Working directory for opencode.")
    parser.add_argument("--model", default="opencode/big-pickle", help="Model in provider/model[#variant] format.")
    parser.add_argument("--agent", default=None, help="OpenCode agent to use.")
    parser.add_argument("--session", "-s", default=None, help="Session ID to continue/create.")
    parser.add_argument("--continue-last", "-c", action="store_true", help="Continue last session.")
    parser.add_argument("--fork", action="store_true", help="Fork before continuing.")
    parser.add_argument("--title", default=None, help="Session title.")
    parser.add_argument("--worktree", nargs="?", const="__DEFAULT__", default=None, help="Start in a new git worktree.")
    parser.add_argument("--file", "-f", action="append", default=[], help="Attach file(s).")
    parser.add_argument("--format", choices=["json", "default"], default="json", help="opencode output format.")
    parser.add_argument("--auto", action="store_true", help="Auto-approve permissions not explicitly denied.")
    parser.add_argument("--thinking", action="store_true", help="Include thinking blocks.")
    parser.add_argument("--dry-run", action="store_true", help="Print command without running.")
    ns = parser.parse_args()

    prompt = ns.prompt
    if ns.stdin:
        prompt = sys.stdin.read()
    if prompt is not None:
        prompt = prompt.strip()
    if not prompt:
        print(json.dumps({"ok": False, "error": "Missing prompt. Pass positional prompt or --stdin."}))
        return 2

    cmd = build_cmd(ns, prompt)
    if ns.dry_run:
        print(json.dumps({"ok": True, "dry_run": True, "cmd": cmd, "cwd": ns.dir or os.getcwd()}))
        return 0

    proc = run_opencode(cmd, ns.dir)
    if ns.format == "json":
        events = parse_json_lines(proc.stdout)
        result = extract_result(events, proc.stdout, proc.stderr, proc.returncode)
    else:
        result = {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "sessionID": None,
            "text": proc.stdout.strip(),
            "errors": [proc.stderr.strip()] if proc.returncode != 0 and proc.stderr.strip() else [],
            "raw_event_count": 0,
        }
    result["cmd"] = cmd
    result["cwd"] = ns.dir or os.getcwd()
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
