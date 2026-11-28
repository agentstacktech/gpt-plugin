# GPT plugin artifacts

| Artifact | Path |
|----------|------|
| Directory manifest | `plugin.json` (Agent Plugins 1.0, `extensions.com.openai`) |
| Directory MCP | `mcp.json` — remote `https://agentstack.tech/mcp`, Streamable HTTP, OAuth DCR. Not stdio. |
| MCP troubleshooting | `MCP_CONNECT.md` — directory vs Actions, Connect checklist |
| ChatGPT Web and mobile setup | `CHATGPT_WEB_MOBILE.md` — connect from browser, continue in mobile Work |
| Directory skill | `skills/get-started/SKILL.md` |
| Directory icons | `assets/logo.png`, `assets/logo-dark.png` (SVG sources stay beside them; ChatGPT rasterizes the SVG mark as a broken glyph) |
| Submit steps | `DIRECTORY_SUBMIT.md` |
| Reviewer video shot list | `DEMO_WALKTHROUGH.md` (recording URL is entered in the portal) |
| OpenAPI (Actions) | `openapi/agentstack-mcp.yaml` |
| Instructions | `instructions/GPT_INSTRUCTIONS.md` (generated) |
| Overrides | `instructions/overrides.md` |
| Templates | `templates/custom-gpt-apikey.template.json`, `custom-gpt-oauth.template.json`, `chatgpt-mcp-connector.template.json` |
| Quickstart | `GPT_QUICKSTART.md` |
| Tool justifications | `TOOL_JUSTIFICATIONS.md` (MCP tool annotations and 2 Custom GPT Actions operations) |
| Evals | `evals/prompts.yaml`, `evals/expected-actions.yaml` |

## CI

```bash
node provided_plugins/scripts/audit-gpt-plugin.mjs
node provided_plugins/scripts/sync-gpt-instructions.mjs --check
```

Publish repo: `agentstacktech/gpt-plugin`
