---
name: get-started
description: Use on AgentStack setup, Connect, sign-in, Codex/ChatGPT authorization, ChatGPT mobile use, or first MCP call. Connect in ChatGPT Web first when needed; then auth.get_profile on agentstack.execute. Never Device Code or duplicate MCP servers.
---

# AgentStack — connect and authorize

This plugin ships **one** remote MCP server. Do not ask the user to add another.

| Setting | Value |
|---------|--------|
| URL | `https://agentstack.tech/mcp` |
| Transport | `streamable-http` (Codex: `http` + `oauth_resource` in `.mcp.json`) |
| Tools | `agentstack.execute` (write-capable) and `agentstack.read` (read-only), as returned by `tools/list` |
| Auth | **Host Connect/OAuth** on the bundled **agentstack** connector — not chat login |

Prefer `agentstack.read` for read/evaluate batches. Use `agentstack.execute` when a batch may mutate data or run heavy work.

## Step 0 — human links account (before any MCP work)

You **cannot** finish OAuth from chat. Guide the user:

| Host | What they tap |
|------|----------------|
| **Codex** | AgentStack plugin → **MCP** / **Connectors** → **agentstack** → **Connect** or **Sign in** |
| **ChatGPT Web** | Plugins → open the AgentStack listing/connector → **Connect**. For a private test without a listing, add `https://agentstack.tech/mcp` from **Plugins → + → Add custom MCP server**, then complete OAuth. |
| **ChatGPT mobile** | Install/connect the approved AgentStack Plugin Directory listing, then open **Work** with the same account/workspace and select **@AgentStack**. A private MCP server added manually on the web is web-only. |
| **Fallback** | Open **https://agentstack.tech/mcp/connect** or **https://agentstack.tech/login**, sign in, then **Connect** again on the bundled connector |

Wait until they say they connected. Do **not** use `auth.login`, Device Code, API keys in chat, or a second MCP server on this path.

## Step 1 — agent verifies session

Call **`agentstack.execute`** (not `agentstack.agentstack.execute`) with:

```json
{
  "steps": [{ "id": "auth", "action": "auth.get_profile", "params": {} }],
  "context": {}
}
```

- **`session_ready`** or **`mutation_allowed`** → continue: `projects.get_projects`, bind `context.project_id`, `agents.work_next` with `claim: false`.
- **`unauthorized` / `not_authenticated`** → repeat Step 0; read `auth_choices` in the error if present.
- Connector disabled → if using the published listing, enable its **bundled** AgentStack connector; do not add a duplicate server. For a private ChatGPT browser test without a listing, add `https://agentstack.tech/mcp` once from ChatGPT Web. Mobile requires the approved listing to be available in Work; confirm the same account/workspace and plugin access.

Anonymous `projects.create_project_anonymous` only after the user **explicitly** refuses sign-in.

## Later calls

One domain action per turn when possible. Keep `context.project_id` on the active project. Confirm before delete, refund, role change, or API-key delete.

## Stay inside the request

- No checkout, subscriptions, or plan upgrades in this plugin.
- Never print API keys, session tokens, or passwords.
- Empty / not found / unauthorized — say so; do not invent data.
