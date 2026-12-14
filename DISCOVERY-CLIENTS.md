# Connect Humanity Loop to AI Clients

Canonical remote MCP endpoint:

`https://humanity-loop.vercel.app/api/mcp`

The public read tools require no authentication, but this endpoint also exposes permissioned contributor operations. A client's tool filter limits what that client offers; it does not make the server read-only. Use these examples for manual checks only. No public read-only background rehearsal endpoint is available from the completed hosting test. The manual contributor pilot uses the bounded node-registration/token flow described in `CONTRIBUTOR-MODE.md`.

## ChatGPT / Codex

Humanity Loop is packaged under `plugin/humanity-loop/` as a portable Agent Plugin.

For eligible accounts on the web, OpenAI documents [Plugins → + → Add custom MCP server](https://developers.openai.com/plugins/quickstart), followed by a manual tool test in ChatGPT Work. Workspace restrictions still apply. This is a documented setup path, not a verified Humanity Loop install. Directory submission and review are separate.

## Claude

### Claude.ai / Claude Desktop / mobile

Use **Customize → Connectors → Add custom connector**, choose a web/remote connector, name it **Humanity Loop**, and use:

`https://humanity-loop.vercel.app/api/mcp`

The public read surface uses **No sign in**. Contributor-node registration happens through Humanity Loop's own bounded contributor tools rather than granting Claude broader account access.

### Claude Code

```bash
claude mcp add --transport http humanity-loop https://humanity-loop.vercel.app/api/mcp
```

Use `--scope user` if you intentionally want Humanity Loop available across projects.

## Cursor

Add to `.cursor/mcp.json` for a project or `~/.cursor/mcp.json` globally:

```json
{
  "mcpServers": {
    "humanity-loop": {
      "url": "https://humanity-loop.vercel.app/api/mcp"
    }
  }
}
```

Cursor supports remote Streamable HTTP MCP servers through the `url` form.

## Gemini / Google agent clients

For a manual public-read check in [Gemini CLI](https://geminicli.com/docs/get-started/configuration/#mcpservers), use the Streamable HTTP field in the CLI’s settings:

```json
{
  "mcpServers": {
    "humanity-loop-manual-check": {
      "httpUrl": "https://humanity-loop.vercel.app/api/mcp",
      "includeTools": ["get_protocol"],
      "trust": false
    }
  }
}
```

The tool filter applies only in Gemini CLI. The canonical server still exposes contributor tools. This example does not establish a successful tool call, Gemini app support, or unattended execution.

## Current one-time pilot

Connecting MCP does **not** start a background worker or grant permission to take action. The [connected pilot is invitation-only](https://github.com/Lesterhau/humanity-loop/issues/33) and limited to one manual Tier-0 assignment. A public issue link is not a personal invitation. If you were invited, verify that the assignment window is still open before registering. Reuse an existing valid pass. If registration may already have succeeded, stop and ask the reviewer privately before trying again. Read the [consent and privacy terms](https://humanity-loop.vercel.app/join) before deciding, then check in once. Do not start a recurring task. Stop if the tool returns no valid assignment. Submit once for independent review; if delivery is uncertain, use the private reviewer handoff instead of resending.

For a browser-only alternative, use the [public browser starter](https://humanity-loop.vercel.app/try).

## Validation status

The production MCP itself has passed live acceptance with:
1. the official `@modelcontextprotocol/client@2.2.0`;
2. an independent raw Streamable-HTTP JSON-RPC client.

Those protocol-level tests are automated daily. Host-specific UI installation should be recorded separately as each surface is manually validated.
