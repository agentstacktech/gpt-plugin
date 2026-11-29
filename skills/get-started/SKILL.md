---
name: get-started
description: Set up AgentStack, check its connection, or recover OAuth in Codex and ChatGPT. Use for Connect, sign-in, an expired session, missing AgentStack tools, or the first AgentStack call. Check the live session first and guide one recovery step only when needed.
---

# Get started with AgentStack

AgentStack uses the bundled server `agentstack` at `https://agentstack.tech/mcp`. Connect to it through the current host's OAuth flow.

**Setup is an action request.** When the user asks to set up AgentStack in Codex, run the profile check or the local connection check before replying. A missing MCP tool in this setup chat is a reason to run the local check. The plugin mention identifies the plugin and does not determine where the shell is running.

**A chat reply cannot open the host's OAuth browser tab.** The user must activate a real Connect/Authenticate control, or a same-machine Codex command must start login. Never say a tab was opened unless the host or user confirms it.

## 1. Check for a working session

If AgentStack tools are available in this chat, call `agentstack.read` once with the batch below. Use `agentstack.execute` with the same read-only batch if that's the only AgentStack tool the host exposes. Use the tool name the host actually exposes.

```json
{
  "steps": [{ "id": "auth", "action": "auth.get_profile", "params": {} }]
}
```

- **`session_ready: true`:** report that AgentStack is connected. A false `mutation_allowed` can mean the current project lacks write access. Continue the requested read or resolve project access as needed. For setup alone, stop after the profile check.
- **`unauthorized`, `not_authenticated`, or an expired credential:** follow step 2. Use structured `auth_choices` and `pick_one` if provided. Treat help links as documentation.
- **Tools missing:** if the host offers tool search, look up the AgentStack connector and its tools. In local Codex with a shell, run the connection check below. In a Codex setup chat without a shell, use the startup recovery below and stop there. Missing tools alone do not prove OAuth is needed. In ChatGPT, check whether AgentStack is enabled for the current account, workspace, and chat.
- **Network or service error:** report the error. If Codex shows **Connector not found** in app details but the profile check succeeds, report that the MCP works and the details window failed to load.

## 2. Start OAuth when needed

| Host | Action |
|---|---|
| **Codex** | The user must activate the actual **Connect/Authenticate** control shown by the host. The host may then open an OAuth tab. If no such control is visible, do not invent a settings path; use local Codex recovery only when a same-machine check confirms OAuth is required. |
| **ChatGPT Web** | The user must activate AgentStack's actual **Connect** control if the current account/workspace shows one. The host may then open an OAuth tab. For a private test requested by the user, use **Plugins → + → Add custom MCP server** only if the bundled connection is unavailable. |
| **ChatGPT mobile** | Use the approved AgentStack plugin in **Work** with the same account and workspace. If it needs sign-in, connect on ChatGPT Web first. |

### Codex setup chat without a shell

Right after installation, Codex can start this chat while the MCP server is still loading. If the host can refresh its tool list, refresh it and look for the tools once. Otherwise, or if they remain missing, explain that this chat cannot verify the connection or launch local OAuth. No browser tab has been started by the chat. Do not tell the user to wait for a tab, repeat sign-in, or click a Connect control that the host has not shown. If the user confirms a real Connect/Authenticate control is visible, they can activate it; only the host can launch its OAuth tab. The user can continue in a new Codex chat after that host exposes the installed AgentStack tools. For ChatGPT Work on the web or mobile, the plugin and its connector must be available and connected in that ChatGPT account and workspace. Do not claim that the server is missing or that OAuth needs to be repeated based only on absent tools in this chat.

### Local Codex recovery

Use this helper only when the shell runs on the same interactive machine as Codex. Paths below are relative to this skill directory. Resolve them from the installed skill before running.

Run `python scripts/codex-connect.py check` on the local Codex computer. This checks both registration and the live tool list through Codex. If the sandbox blocks network access, use the host's permission flow and retry once. If the shell, Python, or the helper is unavailable, explain that limitation and use the host Connect UI.

| Result | Next action |
|---|---|
| `oauth_tools_available` | Codex loaded the AgentStack tools with OAuth. If tools are exposed in this chat, run the profile check. Otherwise report the verified connection and explain that a new chat is needed for tool use. |
| `oauth_required` | If an OAuth tab is already open, let it finish. Otherwise, for an explicit setup or sign-in request, tell the user to finish in the browser and run `python scripts/codex-connect.py login` once. Use the host's permission flow if needed. Keep the command running while the user signs in. |
| `server_missing` or `installed_server_not_visible` | The terminal could not see the registration. Check **Settings → MCP → From plugins → agentstack** in the Codex window the user is using. If Codex shows it as connected, report that the terminal check did not verify that connection. Use OAuth only if Codex offers **Authenticate**. |
| `server_disabled` or `server_not_loaded` | Check the bundled plugin's enable control and report whether Codex loaded the server. |
| `unexpected_endpoint` | Report the endpoint mismatch and stop. |
| `cli_unavailable`, `config_unavailable`, or `discovery_unavailable` | Report only what Codex could verify. Do not infer OAuth is needed or direct the user to a Connect control unless the host actually shows one. |

The login command uses native Codex OAuth, then checks the tools again. `oauth_tools_available` confirms that Codex can load them. `login_complete` confirms that Codex saved the grant but tool discovery did not confirm the connection. If the tool is available, finish with the profile check. For `login_timed_out` or `login_failed`, report the outcome. If Codex explicitly reports `token_expired` after a failed sign-in, ask before clearing the AgentStack credential with `codex mcp logout agentstack`. After clearing it, retry once.

The browser may return to a temporary `127.0.0.1` address on the Codex computer. Ask the user only for the outcome of sign-in. Keep OAuth URLs, codes, passwords, API keys, and tokens out of chat. Use the existing connection. Never use `auth.login`, Device Code, or a second MCP server for directory setup.

## 3. Verify after sign-in

After the host confirms OAuth or the user reports completion, repeat the profile check once if the tools are available. If they are missing in local Codex, use the connection check above unless the login helper just verified the tools. Report what the check confirmed before directing the user to a fresh chat.

After verification, continue the user's task if one was requested. For work on an already bound project, use `agents.work_next` with `claim: false` before catalog search. Setup alone does not read projects, claim work, or create an anonymous project.
