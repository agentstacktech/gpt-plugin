# AgentStack MCP — ChatGPT / Codex / Perplexity

**Gene:** `repo.plugins.bundle.gen1` · Spec: [Agent Plugins 1.0](https://agent-plugins.org/) · Backend: `core.mcp.tools.gen1`

## What “provides MCP” means here

| Integration | Files | What the user sees |
|-------------|-------|-------------------|
| **Directory plugin** | Root `plugin.json` + root `mcp.json` + `skills/`; Codex compatibility files are also shipped | The portable root pair is canonical: `mcp.json` declares the `agentstack` server with Streamable HTTP and OAuth. `.codex-plugin/plugin.json` and `.mcp.json` provide a compatibility entrypoint; they do not declare a second server. |
| **Custom GPT Actions** | `openapi/agentstack-mcp.yaml` | REST `list_actions` / `execute_tool` — **not** the same UI as directory MCP |

If you only created a Custom GPT with Actions, it will not add an MCP connector to ChatGPT's Plugins list. Set up ChatGPT MCP from the browser or install the approved listing as described in [CHATGPT_WEB_MOBILE.md](./CHATGPT_WEB_MOBILE.md); GPT Actions are a separate path ([GPT_QUICKSTART.md](./GPT_QUICKSTART.md)).

For the current ChatGPT Web setup and continuing in ChatGPT Work on a phone, follow [CHATGPT_WEB_MOBILE.md](./CHATGPT_WEB_MOBILE.md). ChatGPT reads the portable root package; `.codex-plugin/` is only a Codex compatibility fallback.

## Directory package checklist

1. Build: `python provided_plugins/scripts/pack-gpt-plugin.py` → `provided_plugins/gpt-plugin/.publish/agentstack-plugin.zip`
2. ZIP root must include **`mcp.json`** (streamable-http, `https://agentstack.tech/mcp`)
3. Upload ZIP in the ChatGPT Plugins portal (org owner + developer verification)
4. On **MCPs** tab: connect server → OAuth sign-in to AgentStack
5. Rescan tools — expect `agentstack.execute` and `agentstack.read` from the same `agentstack` connector (never invent `agentstack.agentstack.execute`; that double-prefix is a host namespacing mistake — call the names returned by `tools/list`)
6. A private custom MCP connection is a web path. For mobile Work, the approved AgentStack Plugin Directory listing must be available to the user's account/workspace. See [CHATGPT_WEB_MOBILE.md](./CHATGPT_WEB_MOBILE.md).

## Auth

`mcp.json` declares the bundled MCP as OAuth-only with Dynamic Client Registration (`extensions.com.openai.auth`). Complete the host's Connect flow before regular tool use. The service still exposes public protocol-discovery routes where MCP clients need them, but the plugin does not advertise mixed anonymous/OAuth access. No client secret or fixed token is shipped. The server publishes OAuth discovery at:

- `https://agentstack.tech/mcp/.well-known/oauth-protected-resource`
- `https://agentstack.tech/mcp/.well-known/oauth-authorization-server`

The server answers `initialize` and `tools/list` without a token so hosts can discover it. The plugin itself is OAuth-only, and both tools advertise OAuth2. Sign-in is the bundled connector's **Connect** button, not a second custom MCP server.

Both tools target the same remote connector: use `agentstack.read` for read/evaluate batches and `agentstack.execute` when the batch may mutate data or run heavy work.

No API key in `mcp.json`. No fixed `Authorization` header.

## Codex

1. Install and enable AgentStack from the plugin source. The bundled server is plugin-scoped; it does not become a separate user MCP entry.
2. Open AgentStack's plugin details → **MCP Connectors** → **agentstack** → **Connect**. Sign in at **https://agentstack.tech**.
3. If the connector is visible in AgentStack's plugin details but absent from the global MCP settings **From plugins** section, the package has loaded its MCP declaration. Codex desktop has a known UI discrepancy where a plugin-provided MCP can be missing from that global list. See [openai/codex#17360](https://github.com/openai/codex/issues/17360). Reinstalling the plugin or adding a second standalone MCP entry does not repair that UI list; connect from the plugin details instead.
4. Only if the connector is also missing from AgentStack's plugin details, check that the plugin and its bundled server are enabled in Codex. The names must match the installed entry:

   ```toml
   [plugins."agentstack@<marketplace>"]
   enabled = true

   [plugins."agentstack@<marketplace>".mcp_servers.agentstack]
   enabled = true
   ```

   Then refresh/restart Codex.
5. Fallback: **https://agentstack.tech/mcp/connect**, then Connect again in Codex.
6. After the user confirms, call `agentstack.execute` → `auth.get_profile`. Do not use Device Code or `auth.login` on this path.

The generic `codex mcp list` command lists user-configured MCP servers. A plugin-bundled server is managed under the plugin's MCP settings, so use the plugin's **MCP Connectors** view to find or connect it.

## First MCP action (all hosts)

1. Human completes **Connect/OAuth** on this plugin's **agentstack** connector (browser login at agentstack.tech).
2. Agent calls `agentstack.execute` with `auth.get_profile` before discovery, project reads, or Work Graph actions.
3. If unauthorized, guide Connect again — on **401/403** from `agentstack.execute`, read `auth_choices`, `pick_one`, and `auth_surface.client_auth_ladder`; surface one human step. Do not call `auth.login` or Device Code on directory MCP.
4. Only if the user explicitly chooses anonymous bootstrap, call `projects.create_project_anonymous`. Never display its returned credentials.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|----------------|-----|
| No MCP / “local only” | Actions-only setup, an old listing package, or the plugin/server is disabled in Codex | For Codex, explicitly enable the plugin and its bundled `agentstack` server in `config.toml`. If plugin details already show its MCP but the global **From plugins** list does not, follow the known UI discrepancy above. For the public ChatGPT listing, upload the ZIP and connect/scan the server in the Plugins portal; a GitHub push alone does not update that listing. |
| Review test cases are missing | Cases are supplied by the root Agent Plugins manifest | Add five positive and three negative MCP cases in `plugin.json`; enter reviewer credentials in the portal, never in the ZIP |
| Plugin details show MCP, but global MCP settings omit it | Codex desktop UI does not consistently list plugin-provided MCP servers; see [openai/codex#17360](https://github.com/openai/codex/issues/17360) | Connect through AgentStack's plugin details → **MCP Connectors** → **agentstack**. Do not add a duplicate standalone server. If MCP is missing from plugin details too, then check the installed cache and plugin/server enabled state. |
| Newspaper / shield icon after install | Skill lacks `agents/openai.yaml` icons | Ship `skills/get-started/agents/openai.yaml` and `assets/icon.png` |
| Empty tools list | Connector scan or session issue | Retry Connect; probe `tools/list` via [mcp_connector_scan_live_test.py](../../agentstack-core/scripts/mcp_connector_scan_live_test.py); expect `agentstack.execute` and `agentstack.read` |
| Unauthorized after Connect | Connector still unsigned or stale token | Pick `plugin_connect_oauth` or `browser_connect_help` from `auth_choices`; re-probe with `auth.get_profile` |
| Works in curl, not in ChatGPT | Wrong path (Actions vs MCP) | Use directory `mcp.json` path above |
| Unknown tool `agentstack.agentstack.execute` | Host/model prefixed connector id onto `agentstack.execute` | Call the `tools/list` name `agentstack.execute` (or `agentstack_execute`). Server also accepts the double-prefix as an alias after Core hot-sync. |

## Live probe (operator)

```bash
python agentstack-core/scripts/mcp_connector_scan_live_test.py
```

Set `AGENTSTACK_API_KEY` or complete OAuth out-of-band for authenticated `tools/list`.

## Cross-links

- [DIRECTORY_SUBMIT.md](./DIRECTORY_SUBMIT.md)
- [docs/plugins/MCP_CHATGPT_GEMINI_GUIDE_RU.md](../../docs/plugins/MCP_CHATGPT_GEMINI_GUIDE_RU.md)
- [GPT_QUICKSTART.md](./GPT_QUICKSTART.md) (Actions path)
