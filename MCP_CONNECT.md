# AgentStack MCP — ChatGPT / Codex / Perplexity

**Gene:** `repo.plugins.bundle.gen1` · Spec: [Agent Plugins 1.0](https://agent-plugins.org/) · Backend: `core.mcp.tools.gen1`

## What “provides MCP” means here

| Integration | Files | What the user sees |
|-------------|-------|-------------------|
| **Directory plugin** | Root `plugin.json` + root `mcp.json` + `skills/`; Codex compatibility files are also shipped | The root `mcp.json` declares the `agentstack` server with Streamable HTTP. The submission ZIP adds explicit OAuth settings for the OpenAI Plugins portal. Both manifests point to the same server. |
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

Complete the host's OAuth Connect flow before regular tool use. Codex discovers OAuth from the server URL in the GitHub package. For the OpenAI Plugins portal, the submission ZIP declares OAuth with Dynamic Client Registration in `extensions.com.openai.auth`. The server publishes OAuth discovery at:

- `https://agentstack.tech/mcp/.well-known/oauth-protected-resource`
- `https://agentstack.tech/mcp/.well-known/oauth-authorization-server`

The server answers `initialize` and `tools/list` without a token so hosts can discover it. Both tools advertise OAuth2. Sign in through the bundled connector's **Connect** button.

Both tools target the same remote connector: use `agentstack.read` for read/evaluate batches and `agentstack.execute` when the batch may mutate data or run heavy work.

No API key in `mcp.json`. No fixed `Authorization` header.

## Codex

1. Install and enable AgentStack from the plugin source. The bundled server is plugin-scoped; it does not become a separate user MCP entry.
2. Run **Get started** in the AgentStack plugin. It checks the live session first. If sign-in is required and Codex shows **MCP Connectors → agentstack → Connect/Authenticate**, activate that control; Codex may then open the browser tab. The chat itself cannot launch a local OAuth tab. If no control is visible, do not infer that OAuth is required from missing tools alone.
3. If AgentStack is missing under **Settings → MCP servers → From plugins**, check the installed version of `mcp.json`. Codex 26.1120 rejects a server entry containing `extensions` with `unknown field extensions`. Sync the latest GitHub commit or import it if your previous import was a snapshot.
4. If it is still missing with the updated package, check whether the plugin and MCP are enabled. The names must match the installed entry:

   ```toml
   [plugins."agentstack@<marketplace>"]
   enabled = true

   [plugins."agentstack@<marketplace>".mcp_servers.agentstack]
   enabled = true
   ```

   Then refresh/restart Codex.
5. If this setup chat has no AgentStack tools, the [Get started skill](skills/get-started/SKILL.md) checks the registered endpoint and live tool list through local Codex. It starts native sign-in when Codex reports that OAuth is required and the user asked to connect. You can also run `codex mcp login agentstack` on the same machine.
6. After sign-in, **Get started** checks `auth.get_profile` again. A successful sign-in message alone confirms only that Codex saved the OAuth grant.

Desktop Codex can receive the OAuth result on a temporary `127.0.0.1` callback. Use the browser on the same machine as the Codex process that started sign-in. To confirm completion, use the result shown by Codex. The callback contains a one-time code.

On Codex versions that expose bundled servers to the CLI, `codex mcp get agentstack --json` shows whether the plugin's server is registered and enabled.

## First MCP action (all hosts)

1. Agent calls `auth.get_profile` through `agentstack.read`, or through `agentstack.execute` if that's the only tool exposed.
2. If the session needs sign-in, the human completes **Connect/OAuth** on the bundled **agentstack** connector. On an auth error, use `auth_choices` and `pick_one` to choose the next host action.
3. Agent repeats the profile check after OAuth. Project reads, discovery, and Work Graph actions follow once the session is ready and the user has requested them.
4. Only if the user explicitly chooses anonymous bootstrap, call `projects.create_project_anonymous`. Never display its returned credentials.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|----------------|-----|
| No MCP / “local only” | Actions-only setup, an old listing package, or the plugin/server is disabled in Codex | For Codex, sync the updated GitHub package and check that the plugin and its MCP are enabled. For the public ChatGPT listing, upload the submission ZIP and connect and scan the server in the Plugins portal. |
| Review test cases are missing | Cases are supplied by the root Agent Plugins manifest | Add five positive and three negative MCP cases in `plugin.json`; enter reviewer credentials in the portal, never in the ZIP |
| Plugin details show MCP, but global MCP settings omit it | Codex 26.1120 could read the previous package metadata but rejected the server entry at runtime | Sync or re-import the current GitHub package and check **From plugins** again. |
| Newspaper / shield icon after install | Skill lacks `agents/openai.yaml` icons | Ship `skills/get-started/agents/openai.yaml` and `assets/icon.png` |
| Empty tools list | Connector scan or session issue | Retry Connect; probe `tools/list` via [mcp_connector_scan_live_test.py](../../agentstack-core/scripts/mcp_connector_scan_live_test.py); expect `agentstack.execute` and `agentstack.read` |
| Setup stalls or Codex reports `Token expired` | Codex could not open a fresh OAuth request or still has stale local credentials | Start a new OAuth request for the bundled server as above, then probe `auth.get_profile`. |
| The first setup message has no AgentStack tools, but Codex shows the server is connected | The chat started before Codex finished loading the MCP tools | Wait a few seconds and ask for a connection check again in the same chat. If it happens repeatedly on desktop, raise the top-level Codex setting `mcp_optional_startup_grace_ms` from its default `1000` to `10000`. This also gives other optional MCP servers more time at startup. |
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
