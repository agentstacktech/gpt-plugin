# Use AgentStack in ChatGPT Web and on mobile

AgentStack is not tied to a computer. The ChatGPT package uses a remote MCP server at `https://agentstack.tech/mcp` over Streamable HTTP; it does not start a local process. ChatGPT uses the root `plugin.json` and `mcp.json`. The `.codex-plugin/` files are only Codex's desktop entrypoint.

## Connect in a browser

For a private connection or a quick test:

1. Open [ChatGPT](https://chatgpt.com) in a browser and sign in to the account or workspace where you want to use AgentStack.
2. Open **Plugins**, select **+**, then **Add custom MCP server**.
3. Enter `https://agentstack.tech/mcp` as the server URL and choose **OAuth**.
4. Review the permission warning, create the plugin, and finish sign-in at AgentStack.
5. Start a **Work** chat and mention **@AgentStack**. Ask it to verify the connection; it should call `auth.get_profile` first. The current plugin workflow is in **Work**, not the GPT editor or Codex.

OpenAI currently documents custom MCP connection setup on the web. The current Plugins flow does not require Developer Mode; account, plan, and workspace permissions still apply. See [Connect a custom MCP server](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) and the [Plugins quickstart](https://developers.openai.com/plugins/quickstart).

This private custom MCP connection is a browser path. OpenAI currently says custom MCP server connections are not available on mobile. For public distribution, submit the package and have users install the approved **AgentStack** listing from the ChatGPT Plugin Directory, then connect its bundled `agentstack` server with OAuth. The ZIP build and portal upload are publisher steps; ordinary users do not need to import the source repository. See [DIRECTORY_SUBMIT.md](DIRECTORY_SUBMIT.md) and OpenAI's [plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines).

## Continue on iOS or Android

1. Install and connect the approved AgentStack listing from the Plugin Directory. A private MCP server added manually from the web is not a mobile connector.
2. Open the ChatGPT mobile app with the **same account and workspace**.
3. Switch to **Work**, then select or mention **@AgentStack** in the task. Work and plugin availability depend on the account plan and workspace settings.

OpenAI's mobile Work guide says Work can use connected plugins and continue cloud conversations across devices; its plugin guidelines require published plugins to work on mobile and desktop. If AgentStack is missing on mobile, check that the listing is approved and visible, and that Work/plugins are enabled for the same account/workspace. A local Codex install or a private MCP connector is not enough. See [Working on your phone](https://developers.openai.com/training/walkthroughs/working-on-your-phone), [custom MCP mobile availability](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt), and [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex).

## Keep the two setup paths separate

- **Directory plugin / MCP:** OAuth connects the user's AgentStack account. Use this for ChatGPT Work in the browser and, where enabled for the account, mobile Work.
- **Custom GPT Actions:** the OpenAPI schema is a separate integration attached to a GPT. It does not install the AgentStack plugin or add a connector to the Plugins list. See [GPT_QUICKSTART.md](GPT_QUICKSTART.md) for that compatibility path.

Do not paste API keys, access tokens, or passwords into chat. The MCP connection uses the host's OAuth flow.
