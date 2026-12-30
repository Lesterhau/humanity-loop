import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const name = 'humanity-loop-local';
const entry = fileURLToPath(new URL('./server.mjs', import.meta.url));
const codex = process.env.HL_CODEX_BIN || 'codex';
function run(exe, args) {
  const r = spawnSync(exe, args, { encoding: 'utf8', timeout: 20000, windowsHide: true });
  if (r.error || r.status !== 0) {
    throw new Error(exe + ': ' + (r.error?.message || r.stderr?.trim() || 'command failed'));
  }
  return r.stdout;
}
function lookup() {
  const rows = JSON.parse(run(codex, ['mcp', 'list', '--json']));
  if (!Array.isArray(rows) || rows.some(r => !r || typeof r.name !== 'string')) {
    throw new Error('Unrecognized Codex listing. No configuration change attempted by this check.');
  }
  const matches = rows.filter(r => r.name === name);
  if (matches.length > 1) throw new Error('Duplicate entries. Stopped.');
  return matches[0];
}
function matchesBundle(row) {
  const t = row?.transport;
  return t?.type === 'stdio' && t.command === process.execPath &&
    Array.isArray(t.args) && t.args.length === 1 && t.args[0] === entry &&
    (!t.env || Object.keys(t.env).length === 0) &&
    Array.isArray(t.env_vars) && t.env_vars.length === 0 && !t.cwd;
}
try {
  const [action, ...rest] = process.argv.slice(2);
  if (rest.length || !['status', 'install', 'remove'].includes(action)) {
    throw new Error('Use: node codex-setup.mjs status|install|remove');
  }
  const current = lookup();
  if (current && !matchesBundle(current)) {
    throw new Error('An existing entry with this name differs from this bundle. Left it untouched.');
  }
  if (action === 'install' && !current) {
    run(process.execPath, [fileURLToPath(new URL('./check.mjs', import.meta.url))]);
    if (lookup()) throw new Error('Entry appeared during the check. Stopped without writing.');
    run(codex, ['mcp', 'add', name, '--', process.execPath, entry]);
    const installed = lookup();
    if (!matchesBundle(installed) || !installed.enabled) {
      throw new Error('Install reported success but readback could not verify it. Inspect Codex config.');
    }
    console.log('Installed and verified in Codex CLI configuration. No inference or schedule started.');
  } else if (action === 'remove' && current) {
    run(codex, ['mcp', 'remove', name]);
    if (lookup()) throw new Error('Removal could not be verified.');
    console.log('Removed and verified absent from Codex CLI configuration.');
  } else {
    console.log(current ? 'Configured for this bundle (' + (current.enabled ? 'enabled' : 'disabled') + ').' : 'Not configured.');
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
