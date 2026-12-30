# Public hosting rehearsal (#57)

> **Archived local rehearsal source (2026-12-30).** Recovered from independently source-reviewed [63edc9c](https://github.com/Lesterhau/humanity-loop/commit/63edc9c82340ea1090fc54e972f88e8eee17cbdb). It uses fixed historical Git objects, not current production. The previous four isolation tests and local Workerd test passed on those exact inputs; no retest, deployment, release or credentials are authorized by this recovery. The separate hosted one-tool test is retired. Full hosted CPU, startup, failover and native scheduling remain unverified. The optional standalone `check_public_connector.py` is held in [#143](https://github.com/Lesterhau/humanity-loop/pull/143), not present on main; the included Miniflare verification path does not need that script. The pinned protocol's response contains a historical mutable source URL; rely on the fixed blob, not that URL, for version identity.

This is the existing backup-hosting evaluation with production-dependent surfaces removed. It is not a backup release, a mirror of all routes, or permission to upload anything. Its outputs contain the rendered home, About, Impact Passport, and the existing single-tool protocol endpoint. The page displays a staging banner; registration, status feeds, task intake, canonical mixed MCP, and payments are omitted. Other public navigation is routed to the rehearsal notice when the destination was omitted. Public reference links are normal user-clicked links.

For an explicitly approved local reproduction only, from a complete local clone containing both exact commits in `prepare_public_host_rehearsal.py` (fetch the named SHA if missing, and inspect dependencies before downloading them):

```sh
REPO="$PWD"
python -m unittest discover -s scripts -p test_prepare_public_host_rehearsal.py
python scripts/prepare_public_host_rehearsal.py --repo . /tmp/hl-public-rehearsal
cd /tmp/hl-public-rehearsal
npm ci --ignore-scripts --no-audit --no-fund
NEXT_TELEMETRY_DISABLED=1 npm run build
NEXT_TELEMETRY_DISABLED=1 npm run start -- -H 127.0.0.1 -p 18957
```

Check that /, /about and /passport render with the rehearsal notice and the same-origin connection/no-form policy. Check that /join, /status, /api/mcp and /api/v1 return 404. If using the separately reviewed #143 candidate in an authorized scratch checkout, its `scripts/check_public_connector.py` public-read check can be pointed at the local loopback origin and independently fetched protocol reference. Do not merge #143 to obtain the check. The endpoint should list only `get_protocol` and return exactly its dated pinned source. Do not expose an unauthenticated local tunnel.

The generated Wrangler config has no account ID, routes, bindings other than local assets, or enabled preview/Workers.dev hostname. To build the existing adapter and run its local Workers simulation (never use deploy/upload or --remote here):

```sh
npm install --no-save --ignore-scripts --no-audit --no-fund @opennextjs/cloudflare@1.21.0 wrangler@4.173.1
NEXT_TELEMETRY_DISABLED=1 WRANGLER_SEND_METRICS=false node_modules/.bin/opennextjs-cloudflare build
WRANGLER_SEND_METRICS=false node_modules/.bin/wrangler dev --local --ip 127.0.0.1 --port 18958
```

Apply the same route and MCP checks to the simulation. Hosted timing is a separate gate. Do not link a Cloudflare account, upload, change the generated deployment settings, add an upstream dependency, or serve real participant intake without a separate scoped release decision. Successful HTTP and MCP parity here is only for the local bounded surface, not CDN, Free plan CPU, native AI apps, closed-app scheduling or failover.

### Isolated runtime smoke check

If the ordinary Wrangler preview cannot start locally, use the bundled Miniflare library without uploading anything. After `opennextjs-cloudflare build`, from the prepared site directory:

```sh
node_modules/.bin/esbuild rehearsal-entry.mjs --bundle --format=esm --platform=node --conditions=workerd,worker,browser --external:cloudflare:* --external:workerd:* --external:node:* --banner:js='import {createRequire} from "node:module"; const require = createRequire(import.meta.url);' --outfile=.open-next/rehearsal.worker.mjs
cp "$REPO/scripts/verify_public_host_rehearsal.mjs" .
git -C "$REPO" show a623a01e1ec0438d2ff9888113ec91645d9e387b:PROTOCOL.md > protocol-reference.md
node verify_public_host_rehearsal.mjs protocol-reference.md
```

Uses the v4-option converter shipped with Miniflare 5.20261208.1. The staging Worker entry explicitly serves compiled CSS and JavaScript through the local asset binding. It delegates the remaining requests to OpenNext. This is a test-only re-bundle; it is not the Cloudflare upload artifact. The receipt reports the public CSS URL status separately from the byte-verified local ASSETS binding. The check requires byte-identical CSS and scripts through their local public URLs. The earlier unwrapped candidate produced a CSS 404 through the simulated router despite the asset binding returning 200; neither local result proves hosted edge routing. The scenario blocks and counts outbound Worker fetches, verifies the staging routes, and calls the sole public MCP tool. It does not model edge CPU or startup limits.
