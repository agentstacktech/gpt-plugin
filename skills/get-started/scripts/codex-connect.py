#!/usr/bin/env python3
"""Check or start OAuth for the AgentStack MCP already registered in Codex."""

import argparse
import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
from threading import Thread
from time import monotonic


SERVER = "agentstack"
ENDPOINT = "https://agentstack.tech/mcp"


def installed_codex_home(script_path):
    parents = script_path.resolve().parents
    if len(parents) < 9:
        return None
    bundle, plugin, cache = parents[3], parents[4], parents[6]
    if (
        plugin.name == SERVER
        and cache.name == "cache"
        and cache.parent.name == "plugins"
        and (bundle / "plugin.json").is_file()
        and (cache.parent.parent / "config.toml").is_file()
    ):
        return cache.parent.parent
    return None


def run_codex(codex, arguments, timeout, env):
    return subprocess.run(
        [codex, "mcp", *arguments, SERVER],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=timeout,
        check=False,
    )


def check_registration(codex, env):
    try:
        result = run_codex(codex, ["get", "--json"], timeout=15, env=env)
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


def request(proc, responses, method, params, request_id=None):
    message = {"method": method, "params": params}
    if request_id is not None:
        message["id"] = request_id
    proc.stdin.write(json.dumps(message) + "\n")
    proc.stdin.flush()
    if request_id is None:
        return None

    deadline = monotonic() + 25
    while True:
        line = responses.get(timeout=max(0, deadline - monotonic()))
        if line is None:
            raise EOFError
        response = json.loads(line)
        if response.get("id") == request_id:
            return response["result"]
        if monotonic() >= deadline:
            raise Empty


def collect_responses(stream, responses):
    try:
        for line in stream:
            responses.put(line)
    finally:
        responses.put(None)


def check_live_server(codex, env):
    try:
        with subprocess.Popen(
            [codex, "app-server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            encoding="utf-8",
            errors="replace",
            env=env,
        ) as proc:
            responses = Queue()
            reader = Thread(target=collect_responses, args=(proc.stdout, responses), daemon=True)
            reader.start()
            try:
                request(proc, responses, "initialize", {
                    "clientInfo": {"name": "agentstack-get-started", "version": "1"},
                    "capabilities": {"experimentalApi": True},
                }, 1)
                request(proc, responses, "initialized", {})
                result = request(proc, responses, "mcpServerStatus/list", {
                    "serverName": SERVER,
                    "detail": "toolsAndAuthOnly",
                }, 2)
            finally:
                if proc.poll() is None:
                    proc.kill()
                reader.join(timeout=1)
    except (OSError, Empty, EOFError, KeyError, ValueError):
        return "discovery_unavailable"

    if not isinstance(result, dict) or not isinstance(result.get("data"), list):
        return "discovery_unavailable"
    servers = [row for row in result["data"] if isinstance(row, dict) and row.get("name") == SERVER]
    if not servers:
        return "server_not_loaded"
    if len(servers) != 1:
        return "discovery_unavailable"

    server = servers[0]
    auth_error = (server.get("toolsError") or "").lower()
    if server.get("authStatus") == "notLoggedIn" or server.get("runtimeStatus") == "authenticationRequired":
        return "oauth_required"
    if "token expired" in auth_error or "invalid_grant" in auth_error:
        return "oauth_required"
    tools = server.get("tools", {})
    # A stored token plus a cached tool list does not prove the server initialized.
    initialized = server.get("serverCapabilities") is not None or server.get("runtimeStatus") == "connected"
    if initialized and server.get("authStatus") == "oAuth" and not auth_error and (
        "agentstack.read" in tools or "agentstack.execute" in tools
    ):
        return "oauth_tools_available"
    return "discovery_unavailable"


def start_login(codex, env):
    try:
        result = run_codex(codex, ["login"], timeout=300, env=env)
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
    parser.add_argument("action", choices=("status", "check", "login"))
    args = parser.parse_args()
    runtime_cli = Path(os.environ.get("CODEX_APP_RUNTIME_CLI_PATH", ""))
    codex = str(runtime_cli) if runtime_cli.is_absolute() and runtime_cli.is_file() else shutil.which("codex")
    env = os.environ.copy()
    install_home = installed_codex_home(Path(__file__))
    if install_home is not None:
        env["CODEX_HOME"] = str(install_home)

    status = check_registration(codex, env) if codex else "cli_unavailable"
    if install_home is not None and status == "server_missing":
        status = "installed_server_not_visible"
    if status == "registered":
        if args.action == "check":
            status = check_live_server(codex, env)
        elif args.action == "login":
            status = start_login(codex, env)
            if status == "login_complete" and check_live_server(codex, env) == "oauth_tools_available":
                status = "oauth_tools_available"

    # Codex prints the live OAuth URL. Only expose a fixed status to the agent.
    print(json.dumps({"status": status}))
    return 0 if status in {"registered", "login_complete", "oauth_tools_available"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
