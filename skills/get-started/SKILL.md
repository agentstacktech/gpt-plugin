---
name: get-started
description: Set up AgentStack, check its connection, or recover OAuth in Codex and ChatGPT. Use for Connect, sign-in, an expired session, missing AgentStack tools, or the first AgentStack call. Check the live session first and guide one recovery step only when needed.
---

# Get started with AgentStack

AgentStack uses the bundled server `agentstack` at `https://agentstack.tech/mcp`. Connect to it through the current host's OAuth flow.

## 1. Check for a working session

If AgentStack tools are available in this chat, call `agentstack.read` once with the batch below. Use `agentstack.execute` with the same read-only batch if that's the only AgentStack tool the host exposes. Use the tool name the host actually exposes.

```json
{
  "steps": [{ "id": "auth", "action": "auth.get_profile", "params": {} }]
}
```

- **`session_ready: true`:** report that AgentStack is connected. A false `mutation_allowed` can mean the current project lacks write access. Continue the requested read or resolve project access as needed. For setup alone, stop after the profile check.
- **`unauthorized`, `not_authenticated`, or an expired credential:** follow step 2. Use structured `auth_choices` and `pick_one` if provided. Treat help links as documentation.
- **Tools missing:** check whether this host has loaded the bundled server. In local Codex, use the status check below. In ChatGPT, check whether AgentStack is enabled for the current account, workspace, and chat.
- **Network or service error:** report the error. If Codex shows **Connector not found** in app details but the profile check succeeds, report that the MCP works and the details window failed to load.

## 2. Start OAuth when needed

| Host | Action |
|---|---|
| **Codex** | Open AgentStack's bundled **MCP Connectors → agentstack → Connect**. If it opens an OAuth tab, use that tab. If setup stalls, use the local Codex recovery below. |
| **ChatGPT Web** | Open AgentStack in **Plugins** and select **Connect**. For a private test requested by the user, use **Plugins → + → Add custom MCP server** only if the bundled connection is unavailable. |
| **ChatGPT mobile** | Use the approved AgentStack plugin in **Work** with the same account and workspace. If it needs sign-in, connect on ChatGPT Web first. |

### Local Codex recovery

Use this helper only when the shell runs on the same interactive machine as Codex. Paths below are relative to this skill directory. Resolve them from the installed skill before running.

1. Run `python scripts/codex-connect.py status`. If the tool is unavailable or Python is missing, give the user the Codex Connect path or the native command `codex mcp login agentstack` for an already registered server.
2. **`registered`:** if an OAuth tab is already open, let that flow finish. If Codex just installed the plugin or saved a login and the current chat lacks the tools, have the user open a new chat and check there. If OAuth is still needed, the user asked to set up, connect, or repair sign-in, and no sign-in is in progress, tell them to finish in the browser and run `python scripts/codex-connect.py login` once. Keep the command running while they sign in. The helper reports the result without exposing the authorization URL.
3. **`server_missing` or `server_disabled`:** direct the user to install or enable the bundled plugin/server or start a new chat if just installed. **`unexpected_endpoint`**: report the mismatch and stop. **`cli_unavailable` or `config_unavailable`**: use the host's Connect UI and explain that the shell could not verify registration.
4. **`login_complete`:** run step 1 again immediately. **`login_timed_out` or `login_failed`:** report the result and offer the host Connect flow. **`token_expired`** or an explicitly expired credential after failed sign-in: ask before clearing the AgentStack credential with `codex mcp logout agentstack`. Then retry login once.

The browser may return to a temporary `127.0.0.1` address on the Codex computer. Ask the user only for the outcome of sign-in. Keep OAuth URLs, codes, passwords, API keys, and tokens out of chat. Use the existing connection. Never use `auth.login`, Device Code, or a second MCP server for directory setup.

## 3. Verify after sign-in

After the host confirms OAuth or the user reports completion, repeat the profile check once. If local Codex has saved the login but AgentStack tools remain missing in this chat, have the user open a fresh Codex chat and rerun setup there. Report the observed outcome and stop if the same error persists.

After verification, continue the user's task if one was requested. For work on an already bound project, use `agents.work_next` with `claim: false` before catalog search. Setup alone does not read projects, claim work, or create an anonymous project.
