#!/usr/bin/env python3
"""Check or start OAuth for the AgentStack MCP already registered in Codex."""

import argparse
import json
import shutil
import subprocess


SERVER = "agentstack"
ENDPOINT = "https://agentstack.tech/mcp"


def run_codex(codex, arguments, timeout):
    return subprocess.run(
        [codex, "mcp", *arguments, SERVER],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def check_registration(codex):
    try:
        result = run_codex(codex, ["get", "--json"], timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return "config_unavailable"
    if result.returncode:
        if f"No MCP server named '{SERVER}' found." in result.stderr:
            return "server_missing"
        return "config_unavailable"

    try:
        registration = json.loads(result.stdout)
        url = registration["transport"]["url"]
        enabled = registration["enabled"]
    except (KeyError, TypeError, ValueError):
        return "config_unavailable"
    if url != ENDPOINT:
        return "unexpected_endpoint"
    return "registered" if enabled is True else "server_disabled"


def start_login(codex):
    try:
        result = run_codex(codex, ["login"], timeout=300)
    except subprocess.TimeoutExpired:
        return "login_timed_out"
    except OSError:
        return "login_failed"

    if result.returncode == 0:
        return "login_complete"
    output = (result.stderr + result.stdout).lower()
    return "token_expired" if "token expired" in output else "login_failed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "login"))
    args = parser.parse_args()
    codex = shutil.which("codex")

    status = check_registration(codex) if codex else "cli_unavailable"
    if status == "registered" and args.action == "login":
        status = start_login(codex)

    # Codex prints the live OAuth URL. Only expose a fixed status to the agent.
    print(json.dumps({"status": status}))
    return 0 if status in {"registered", "login_complete"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
