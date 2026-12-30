import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve, sep } from 'node:path';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';

if (process.argv.length !== 3) throw new Error('Usage: node verify-public-rehearsal.mjs pinned-PROTOCOL.md');
const expected = await readFile(process.argv[2], 'utf8');
const sha256 = text => createHash('sha256').update(text).digest('hex');
const assetRoot = resolve('.open-next/assets');
const denied = [];
const server = new Miniflare(convertV4MiniflareOptions({ name: 'public-rehearsal', routes: ['https://public-rehearsal.invalid/*'],
  modules: true,
  modulesRoot: resolve('.open-next'),
  scriptPath: resolve('.open-next/rehearsal.worker.mjs'),
  compatibilityDate: '2026-12-01',
  compatibilityFlags: ['nodejs_compat'],
  assets: { directory: assetRoot, binding: 'ASSETS', routerConfig: { has_user_worker: true, invoke_user_worker_ahead_of_assets: false }, run_worker_first: false },
  outboundService: req => {
    denied.push(new URL(req.url).origin);
    return new Response('Outbound disabled in rehearsal', { status: 503 });
  }
}));
const origin = 'https://public-rehearsal.invalid';
const dispatch = (path, opts) => server.dispatchFetch(origin + path, opts);
let version;
let session;
async function rpc(method, params, id) {
  const headers = { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' };
  if (version) headers['MCP-Protocol-Version'] = version;
  if (session) headers['Mcp-Session-Id'] = session;
  const request = { jsonrpc: '2.0', method, params };
  if (id !== undefined) request.id = id;
  const response = await dispatch('/api/mcp-readonly', {
    method: 'POST', headers, body: JSON.stringify(request)
  });
  assert(response.ok, method + ': HTTP ' + response.status);
  session = response.headers.get('mcp-session-id') ?? session;
  const text = await response.text();
  if (id === undefined) {
    assert.equal(text.trim(), '');
    return;
  }
  let reply;
  if (response.headers.get('content-type')?.includes('text/event-stream')) {
    const messages = text.replaceAll('\r\n', '\n').split('\n\n')
      .map(frame => frame.split('\n').filter(s => s.startsWith('data:')).map(s => s.slice(5).trimStart()).join('\n'))
      .filter(Boolean).map(s => JSON.parse(s)).filter(x => x.id === id);
    assert.equal(messages.length, 1, method + ': expected one reply');
    [reply] = messages;
  } else {
    assert.match(response.headers.get('content-type') ?? '', /application\/json/);
    reply = JSON.parse(text);
  }
  assert.equal(reply.jsonrpc, '2.0');
  assert.equal(reply.id, id);
  assert.equal(reply.error, undefined, method + ': unexpected RPC error');
  return reply.result;
}

try {
  const publicRoutes = ['/', '/about', '/passport'];
  const absentRoutes = ['/join', '/status', '/api/mcp', '/api/v1', '/try', '/start', '/work'];
  let home;
  for (const route of publicRoutes) {
    const response = await dispatch(route);
    const html = await response.text();
    assert.equal(response.status, 200, route + ': ' + html.slice(0, 350));
    assert.match(html, /Local hosting rehearsal/);
    assert.doesNotMatch(html, /supabase\.co|buy\.stripe\.com|humanity-loop\.vercel\.app/);
    assert.match(response.headers.get('content-security-policy') ?? '', /form-action 'none'/);
    assert.match(response.headers.get('x-robots-tag') ?? '', /noindex/);
    if (route === '/') home = html;
  }
  for (const route of absentRoutes) {
    const response = await dispatch(route);
    await response.text();
    assert.equal(response.status, 404, route);
  }
  const cssPath = home.match(/href="(\/_next\/static\/[^"?]+\.css)"/)?.[1];
  assert(cssPath, 'Missing built CSS');
  const asset = resolve(assetRoot, '.' + cssPath);
  assert(asset.startsWith(assetRoot + sep), 'Invalid asset path');
  const routedCss = await dispatch(cssPath);
  assert.equal(routedCss.status, 200, "Public stylesheet did not load");
  assert.match(routedCss.headers.get("content-type") ?? "", /text\/css/);
  assert.equal(sha256(Buffer.from(await routedCss.arrayBuffer())), sha256(await readFile(asset)));
  const cssHead = await dispatch(cssPath, { method: "HEAD" });
  assert.equal(cssHead.status, 200);
  assert.equal(await cssHead.text(), "");
  const scriptPaths = [...home.matchAll(/src="(\/_next\/static\/[^"?]+\.js)"/g)].map(x => x[1]);
  assert(scriptPaths.length, "No compiled JavaScript found");
  for (const script of new Set(scriptPaths)) {
    const localPath = resolve(assetRoot, "." + script);
    assert(localPath.startsWith(assetRoot + sep));
    const result = await dispatch(script);
    assert.equal(result.status, 200, script);
    assert.equal(sha256(Buffer.from(await result.arrayBuffer())), sha256(await readFile(localPath)), script);
  }
  const bindings = await server.getBindings('public-rehearsal');
  const css = await bindings.ASSETS.fetch(origin + cssPath);
  assert.equal(css.status, 200);
  assert.match(css.headers.get('content-type') ?? '', /text\/css/);
  assert.equal(sha256(Buffer.from(await css.arrayBuffer())), sha256(await readFile(asset)));

  version = (await rpc('initialize', {
    protocolVersion: '2025-11-25', capabilities: {},
    clientInfo: { name: 'isolated-host-rehearsal', version: '1' }
  }, 1)).protocolVersion;
  assert(['2025-11-25','2025-06-18','2025-03-26'].includes(version));
  await rpc('notifications/initialized', {});
  const listing = await rpc('tools/list', {}, 2);
  assert.equal(listing.nextCursor, undefined);
  assert.deepEqual(listing.tools.map(x => x.name), ['get_protocol']);
  const result = await rpc('tools/call', { name: 'get_protocol', arguments: {} }, 3);
  assert(!result.isError);
  assert.equal(result.content.length, 1);
  assert.equal(result.content[0].type, 'text');
  const snapshot = JSON.parse(result.content[0].text);
  assert.equal(snapshot.snapshot, true);
  assert.equal(snapshot.source, 'https://github.com/Lesterhau/humanity-loop/blob/main/PROTOCOL.md');
  const blob = createHash('sha1').update('blob ' + Buffer.byteLength(expected) + '\0').update(expected).digest('hex');
  assert.equal(snapshot.sourceBlob, blob);
  assert.equal(snapshot.content, expected);
  assert.deepEqual(denied, [], 'Unexpected outbound request');
  console.log(JSON.stringify({
    workerdPagesAndToolPass: true, publicRoutes, absentRoutes, cssPath,
    publicCssStatus: routedCss.status, publicScripts: new Set(scriptPaths).size, assetBindingStatus: css.status, protocolVersion: version,
    protocolSha256: sha256(expected), outboundRequests: denied.length
  }));
} finally {
  await server.dispose();
}
