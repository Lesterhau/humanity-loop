# Humanity Loop Remote MCP

Vendor-neutral public gateway for Humanity Loop.

Production base: `https://humanity-loop.vercel.app`

## Endpoints

- Streamable HTTP MCP: `/api/mcp`
- Plain JSON fallback for public read tools: `/api/v1?tool=<tool>`
- Contributor information (connected pilot closed): `/join`

## Public read tools

- `get_protocol`
- `list_actions`
- `get_action`
- `list_live_projects`
- `get_project`
- `get_replication_prompt`
- `search_dead_ends`

These read public canonical Humanity Loop state.

## Contributor-node interface (connected pilot closed)

The mixed endpoint exposes:

- `contributor_register`
- `contributor_checkin`
- `contributor_submit`
- `contributor_set_status`

These are permissioned operations, not public read tools. Registration creates a pseudonymous node; check-in can lease an eligible bounded assignment; submissions enter quarantine/review and cannot directly modify canonical Humanity Loop state or trigger consequential external action. These describe the interface, not current authorization.

**No connected assignment is open.** The Houston invitation expired. Do not register, check in, submit, or configure a recurring contributor task through it. Consult the [pilot closeout](https://github.com/Lesterhau/humanity-loop/issues/33). For practice without an account or connector, use the [browser starter](https://humanity-loop.vercel.app/try). Uncertain pre-expiry delivery should be resolved through the existing private reviewer, not a retry.

### Does connecting the MCP make an LLM run automatically?

No. MCP installation gives the model tools; it does not give the model a clock.

A future recurring contributor design requires a verified host, separate opt-in, an explicit permission and cost limit, a proven stop control, and a separately authorized open pilot. Native scheduling is not established by a standalone protocol-client check. An isolated public read-only endpoint is not currently live. Connecting the mixed endpoint does not authorize any contributor operation.

See [CONTRIBUTOR-MODE.md](../CONTRIBUTOR-MODE.md) for consent, privacy, pause/revoke and quarantine design, and [DISCOVERY-CLIENTS.md](../DISCOVERY-CLIENTS.md) for current connector release gates. The previous recurring example remains in Git history, not as instructions for the current closed pilot.

## Local validation

```bash
npm install
npm run typecheck
npm run build
npm run dev
```

Then connect an MCP client to `http://localhost:3000/api/mcp`.

## Discovery / release gate

The existing mixed endpoint has a published MCP Registry entry; this is not current permission to publish a new version, install a native client or enable recurring work. For a separately authorized future release:

1. test the deployed production endpoint with at least two independent MCP clients;
2. verify the expected tool surface and public reads without registering, checking in or submitting to production; test permissioned operations only in separately authorized staging and keep the closed pilot closed;
3. record the client/version/result evidence in the parent repository;
4. publish only the separately reviewed and authorized tagged release;
5. register the stable HTTPS server in the official discovery channels tracked by issue #2.

Do not manufacture installs, stars, ratings, or contribution activity.
