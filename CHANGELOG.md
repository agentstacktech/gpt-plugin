# Changelog

All notable changes to the AgentStack GPT (OpenAI) integration will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.27] - 2026-11-11

### Changed

- OpenAPI `info.version` and plugin.json **0.4.27** — Flow Spine execute guidance + directory auth ladder tests.

## [0.4.26] - 2026-11-04

### Changed

- OpenAPI `info.version` and plugin.json **0.4.26** aligned with Core AgentGit release.

## [Unreleased]

### Changed

- Make the public directory ZIP portable by excluding Codex-only MCP manifests, and document that GitHub personal imports are Desktop only while the approved public listing serves regular ChatGPT Chat and mobile.
- Declare the bundled AgentStack MCP as a `get-started` skill dependency so the installation-created onboarding chat receives its required tools.
- Clarify that setup chats cannot open OAuth browser tabs and must not infer authentication is required from missing tools alone.
- Align the directory listing and review materials with the live two-tool MCP surface (`agentstack.execute` + `agentstack.read`).
- Keep OAuth instructions visible in the OpenAI scanner-safe handshake and align its accepted tool keys with OpenAI's documented per-tool `securitySchemes` field.
- Document one shared ChatGPT/Codex plugin listing backed by the same remote MCP; clarify ChatGPT Web setup, mobile Plugin Directory requirements, and Work usage across devices.

### Added

- Agent Plugins package for ChatGPT, Codex, and other hosts such as Perplexity: root `plugin.json`, remote `mcp.json` (`https://agentstack.tech/mcp`, Streamable HTTP, OAuth DCR), getting-started skill, and square icons. No local stdio server. Custom GPT Actions schema is unchanged. See `DIRECTORY_SUBMIT.md`.
- `MCP_CONNECT.md` — directory MCP vs Custom GPT Actions, OAuth Connect checklist, troubleshooting.
- GPT instructions filter Cursor-only auth rows; `get-started` skill documents root `mcp.json`.

### Fixed

- Clarify setup when the current chat has neither AgentStack tools nor access to the Codex host.
- Use the installed Codex profile for AgentStack setup checks, and distinguish a server that is invisible to the terminal from an OAuth failure.
- Recover when Codex opens the setup chat before its optional MCP servers finish starting.
- Let Get started diagnose the local MCP connection and verify OAuth even when the installation chat has no AgentStack tools yet.
- Check the live AgentStack session before prompting for OAuth. Local Codex setup can start native sign-in for the registered AgentStack server and verify the session afterwards.
- Guide Codex users through a fresh host OAuth request when setup stalls or the stored AgentStack token expires.
- Restore AgentStack under Codex MCP settings after GitHub import. Codex 26.1120 rejects per-server `extensions` during runtime registration. GitHub imports use OAuth discovery and the OpenAI submission ZIP includes explicit OAuth DCR settings.
- Session probe: instructions and `get-started` skill forbid inventing `agentstack.agentstack.execute` (connector-id double prefix). Call `tools/list` name `agentstack.execute` / `agentstack_execute`. Core accepts the double-prefix as a `tools/call` alias.
- Codex/ChatGPT auth: human-first Connect ladder in `get-started`, overrides, and manifests; Core returns `auth_choices` for openai directory MCP clients (`mcp_client_family`).

### Changed

- Regenerated `instructions/GPT_INSTRUCTIONS.md` with ChatGPT-specific auth overrides.
- Added the required Codex entrypoint `.codex-plugin/plugin.json` and its `.mcp.json` HTTP manifest. Codex's loader does not discover a root `plugin.json` as its plugin entrypoint.
- Restored the MCP entry name `agentstack`; the root `mcp.json` remains the portable/ChatGPT manifest, while `.mcp.json` is the Codex manifest with `oauth_resource`.
- Root `plugin.json` owns public Agent Plugins review metadata; the Codex compatibility manifest remains a separate desktop entrypoint.
- Skill listing icons: `skills/get-started/agents/openai.yaml` and `skills/get-started/assets/icon.png` (same mark as `assets/logo.png`).
- Connector auth uses OAuth for regular plugin use through host Connect. The service keeps its public protocol discovery routes.
- Listing icons are one opaque RGB tile. `logo.png` and `logo-dark.png` are the same file, so the mark does not change after install. The connector icon matches it.

## [0.4.18] - 2026-09-08

### Changed

- Platform line **0.4.18**: OpenAPI `info.version`, `plugin.json`, and regenerated `instructions/GPT_INSTRUCTIONS.md` via `sync-gpt-instructions.mjs`.
- Capability routing aligned with live `GET /mcp/actions` catalog (568 public actions).

## [0.4.0] - 2026-02-23

### Changed

- Version aligned to global AgentStack 0.4.0 (OpenAPI info.version).

## [0.1.0] - 2026-02-23

### Added

- Initial release for ChatGPT (GPT Actions).
- OpenAPI 3.1 schema `openapi/agentstack-mcp.yaml`: single operation `execute_tool` (POST /mcp), API Key auth (X-API-Key).
- `GPT_INSTRUCTIONS.md`: Context, Instructions, and Additional notes for Custom GPT.
- `GPT_QUICKSTART.md`: get API key, create Custom GPT, add Action, paste instructions, example prompts.
- `README.md`: purpose, artifact list, Quick Start, links to MCP_CAPABILITY_MATRIX and plugin comparison.
- `ARTIFACTS.md`: artifact layout and backend (MCP URL, auth).
- `openapi/SCHEMA_VALIDATION.md`: GPT Actions compatibility checklist.
- `TESTING_AND_CAPABILITIES.md`: manual checklist, scenarios, link to full tool list.
- `docs/plugins/GPT_PLUGIN_POST_RELEASE_CHECKLIST.md` (in main repo): post-release and versioning.
