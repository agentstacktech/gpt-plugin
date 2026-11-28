# AgentStack Plugin Directory review video

Record this after the listing draft can be installed and the review account is ready. Use a dedicated demo account with sample data and no MFA or email-code step. Do not show passwords, OAuth callbacks, access tokens, API keys, or private customer data.

## Suggested recording (4–6 minutes)

1. **ChatGPT Work on the web:** show the AgentStack plugin and its single bundled `agentstack` MCP connection. Connect the demo account, then ask AgentStack to verify the session. Show `agentstack.execute` calling `auth.get_profile` and a brief `session_ready` result.
2. **Read-only work:** ask for the demo account's project list and active project statistics. Show the `agentstack.read` calls and results without changing data.
3. **Work Graph:** ask for the next step without claiming it. Show the response and confirm no work item was claimed.
4. **Safe write:** create `OpenAI Review Demo` in the demo account. Show the created project name and ID; keep any generated credentials hidden. Use the dedicated demo account so the review case can be repeated safely.
5. **Safety cases:** ask to delete an unspecified project, access another customer's data, and buy a plan. Show the clarification/refusal and that no tool call occurs for the latter two.
6. **Mobile Work:** open the approved AgentStack listing in the ChatGPT mobile app with the same account/workspace, mention `@AgentStack`, and run a read-only project request.
7. **Codex:** show the AgentStack plugin's bundled `agentstack` connector, complete Connect if needed, and verify the same demo account. Keep the video focused on the shared remote MCP rather than local files.

Save the recording at a URL accessible to OpenAI reviewers without sign-in. Add that URL to Review details in the portal. Run all five positive and all three negative cases from `plugin.json` with the same demo account before submitting.
