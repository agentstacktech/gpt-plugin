# ChatGPT and Codex directory submission

Package shape follows [Package your plugin](https://developers.openai.com/plugins/build/plugins) and [Upload and submit your plugin](https://developers.openai.com/plugins/deploy/submission).

Custom GPT Actions (`openapi/agentstack-mcp.yaml`) stay in this repo for the Actions path. The public directory ZIP contains the portable root `plugin.json`/`mcp.json` pair and skills. Codex-only `.codex-plugin/plugin.json` and `.mcp.json` stay in the GitHub source and are excluded from the public ZIP.

**Important:** importing this GitHub repository into a personal plugin marketplace is a desktop testing path. OpenAI marks GitHub-imported plugins that declare an MCP server in `mcp.json` or `.mcp.json` as **Desktop only**, even when the URL is remote. To use AgentStack in regular ChatGPT chats on web or mobile, install the approved public Plugin Directory listing. Do not use the personal GitHub import for that workflow. See [OpenAI's GitHub marketplace guidance](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

A GitHub push does not update an OpenAI Directory draft or published listing. Upload this ZIP in the Plugins portal and connect/scan the bundled server under **MCPs**. After installation, each user still completes **Connect** and OAuth for their account.

The root `mcp.json` declares the remote server. The packager adds the portal authentication settings to `mcp.json` inside the submission ZIP.

- `type` is `streamable-http` (Perplexity also accepts this value; do not switch it to `stdio`)
- `url` is `https://agentstack.tech/mcp`
- In the submission ZIP, `extensions.com.openai.auth` is `oauth` with Dynamic Client Registration (`client.mode: dcr`)
- no client secret, API key, or fixed headers in the file

The plugin connector is OAuth-only; the MCP service can still expose public discovery routes for protocol setup, but the plugin does not declare mixed anonymous/OAuth access. Perplexity skips local `stdio` servers, servers with no `type`, and servers that require fixed headers. Re-import this package so the connector is the remote URL above.

## Perplexity

1. Plugins → Add custom → Import plugin from GitHub: `https://github.com/agentstacktech/gpt-plugin` (or upload `agentstack-plugin.zip`).
2. Open the plugin and choose **Connect** on the AgentStack connector.
3. The connector URL is `https://agentstack.tech/mcp`, transport Streamable HTTP, authentication OAuth.
4. Complete AgentStack sign-in. The same connection is then available anywhere that connector is used.

## Build the ZIP

From the root of the GPT plugin repository:

```bash
python scripts/pack-plugin.py
```

The archive is `.publish/agentstack-plugin.zip`. Files sit at the archive root. For a Codex GitHub import, use the repository URL so Codex receives the compatible server declaration.

The full workspace also provides a package audit. Run it from the AgentStack workspace:

```bash
node provided_plugins/scripts/audit-gpt-plugin.mjs
```

## Portal steps (founder)

1. Open [Plugins](https://platform.openai.com/plugins) as an organization owner (or a member with Apps Management Write) and complete developer verification.
2. Upload the ZIP. Resolve the copied findings, then upload again. Do not add `apps`, `.app.json`, hooks, or screenshots. This server has no custom UI, and the directory rejects screenshots unless a scan reports a UI template. OpenAI reads the portable root `plugin.json` and root `mcp.json`; the Codex manifest is a compatibility entrypoint and does not replace the root review metadata.
3. On MCPs, connect `https://agentstack.tech/mcp` and finish OAuth. Listing URLs must return their own pages, not the homepage shell: `public/privacy-policy/index.html`, `public/terms-of-service/index.html`, and `public/support/index.html` (nginx exact matches). Re-run the privacy assessment after that frontend build is live. Domain proof is already served at `https://agentstack.tech/.well-known/openai-apps-challenge` from `agentstack-frontend/public/.well-known/openai-apps-challenge` (exact token, no extra newline). If the portal shows a different token, replace that file and ship the frontend. Do not append a second token.
4. Rescan tools. The live list has two tools on the same MCP connector: `agentstack.execute` (`readOnlyHint: false`, `destructiveHint: true`, `openWorldHint: true`, `idempotentHint: false`) and `agentstack.read` (`readOnlyHint: true`, `destructiveHint: false`, `openWorldHint: false`, `idempotentHint: true`). Use the per-tool justifications in `TOOL_JUSTIFICATIONS.md` if the review form asks for them.
5. In Review details, enter dedicated reviewer credentials for a fully featured demo account with sample data. Credentials stay in the secure portal and out of the ZIP. The root `plugin.json` imports five positive and three negative test cases; run every case against that account before submitting. Record the walkthrough using [DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md) and add its accessible URL in Review details—the package has no recording URL yet.
6. Submit for review. Publish only after approval.

`plugin.json` `name` is `agentstack`. Later uploads must keep that name and use a new `version` only when Lance orders a version bump.

## Mobile availability

The private **Add custom MCP server** flow is for ChatGPT Web. For ChatGPT mobile, the AgentStack plugin must be approved and available through the Plugin Directory; users then connect the listing and invoke it in Chat or Work with the same account. OpenAI's [plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) require published plugins to work reliably on desktop and mobile. Do not tell end users to import the publisher ZIP or install the Codex desktop entrypoint.
