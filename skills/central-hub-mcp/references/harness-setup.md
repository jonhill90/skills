# Connecting harnesses to hub-mcp

Quick reference. The authoritative, maintained version — with the device-grant
token helper, the full FE-READ-PROOF checklist and the failure table — is
`docs/runbooks/connect-harnesses-to-hub-mcp.md` in
[jonhill90/central-hub-app](https://github.com/jonhill90/central-hub-app)
(added by central-hub-app#18). If it disagrees with this page, it wins.

Every setup below is `[not tested]` against the live `mcp.<zone>` until a
FE-READ-PROOF replay is recorded for it upstream. `<zone>` and `<realm>` are
placeholders for the private DNS zone and Keycloak realm.

## Two ways to sign in

- **OAuth (preferred):** the client follows the `401` to
  `https://mcp.<zone>/.well-known/oauth-protected-resource/mcp`, signs in at
  `https://sso.<zone>/realms/<realm>` with PKCE in a browser, and refreshes the
  token itself. Supply client ID `hub-mcp`; dynamic registration is refused.
- **Bearer header:** `Authorization: Bearer <token>`, with the token read from
  the `HUB_MCP_TOKEN` environment variable at run time. Tokens are short-lived
  (the realm's access token lifespan), so this suits smoke checks and short
  sessions.

Never put a token in a command line, a committed config file, or a chat.

## Claude Code

```
claude mcp add --transport http --scope user --client-id hub-mcp hub-mcp https://mcp.<zone>/mcp
```

Then `/mcp`, pick `hub-mcp`, authenticate in the browser. Header form, in an
uncommitted project `.mcp.json` (Claude Code expands `${VAR}`):

```json
{"mcpServers": {"hub-mcp": {"type": "http", "url": "https://mcp.<zone>/mcp", "headers": {"Authorization": "Bearer ${HUB_MCP_TOKEN}"}}}}
```

Expect `claude mcp list` to show it connected and `/mcp` to list 29 tools.

## Codex CLI

In the user's Codex `config.toml`:

```toml
[mcp_servers.hub_mcp]
url = "https://mcp.<zone>/mcp"
bearer_token_env_var = "HUB_MCP_TOKEN"
```

Codex's OAuth login (`codex mcp login hub_mcp`) needs dynamic registration,
which the realm refuses, so keep the header form. Expect `/mcp` to list 29 tools.

## Claude Desktop

Desktop's custom connectors run from Anthropic's cloud and cannot reach a
tailnet-only host. Use a local stdio bridge in `claude_desktop_config.json`
(Settings → Developer → Edit Config):

```json
{"mcpServers": {"hub-mcp": {"command": "npx", "args": ["-y", "mcp-remote@<pinned version>", "https://mcp.<zone>/mcp", "--static-oauth-client-info", "{\"client_id\":\"hub-mcp\"}"]}}}
```

`mcp-remote` is MIT-licensed and third party; pin a version at least 14 days
old. Restart Desktop; a browser opens the realm's sign-in on first use.

## GitHub Copilot (VS Code and CLI)

VS Code, workspace `.vscode/mcp.json` or the profile's `mcp.json`:

```json
{"servers": {"hub-mcp": {"type": "http", "url": "https://mcp.<zone>/mcp"}}}
```

When registration is refused it asks for a client ID: enter `hub-mcp`. For a
header instead, add `"headers": {"Authorization": "Bearer ${input:hub-mcp-token}"}`
and an `inputs` entry `{"type": "promptString", "id": "hub-mcp-token", "description": "hub-mcp token", "password": true}`.

Copilot CLI: `/mcp add` in a session, type `HTTP`, URL
`https://mcp.<zone>/mcp`, header `Authorization: Bearer ${HUB_MCP_TOKEN}`.

## Antigravity

Manage MCP Servers → View raw config:

```json
{"mcpServers": {"hub-mcp": {"serverUrl": "https://mcp.<zone>/mcp", "headers": {"Authorization": "Bearer <token>"}}}}
```

Environment expansion and OAuth were not checked here, so the token sits in
that file until it expires: keep it out of git and remove it after use, or use
the Claude Desktop stdio bridge form instead.

## Pi, OpenClaw, Hermes, Paperclip, Rex, and any other MCP client

Whatever the config syntax, the contract is:

- **Transport:** MCP streamable HTTP, `POST https://mcp.<zone>/mcp`,
  `Content-Type: application/json`, `Accept: application/json, text/event-stream`.
  Stateless JSON answers, no session ID; send `MCP-Protocol-Version` after
  `initialize`.
- **Sign-in:** on `401`, read `resource_metadata` from `WWW-Authenticate`,
  fetch it, sign in at its `authorization_servers[0]` with authorization code +
  PKCE `S256`, client ID `hub-mcp`, loopback redirect; send the bearer token and
  refresh before expiry. Or read a token from `HUB_MCP_TOKEN`.
- **Boot:** the first tool call of every session is `hub_orient` with no
  arguments, and its answer goes into context before the first real step.
- **Read-only by default:** 18 tools read; the 11 control tools are off until
  `HUB_MCP_LOOP_API_URL` is set and need a `lab-admins` caller.

Expect the harness's tool list to show the 29 tools.

## Cloud clients (claude.ai, Claude Projects)

Not possible yet: they call from Anthropic's cloud, off the tailnet, and need a
public HTTPS edge for hub-mcp that does not exist. No steps until it does.

## Quick failure guide

| Symptom | Likely cause |
|---|---|
| `healthz` fails, name does not resolve | Not on the tailnet. |
| `oauth_metadata` `404` | Server runs without OIDC, or predates the metadata endpoint. |
| `mcp_refuses_unauth` gets `200` | The server is open. Stop and tell the owner. |
| Every call `403` | Account not in `lab-admins` / `lab-viewers`. |
| "registration failed" | Supply client ID `hub-mcp`, or use the header form. |
| Worked, then all `401` | Header token expired; get a new one and restart. |
| FE-READ-PROOF values differ | The harness did not call the tool, or another server is also named `hub-mcp`. |
