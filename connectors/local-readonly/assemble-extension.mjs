import {constants, copyFileSync, lstatSync, mkdirSync, realpathSync} from 'node:fs';
import {basename, dirname, isAbsolute, join, relative, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const source = realpathSync(fileURLToPath(new URL('.', import.meta.url)));
const manifests = {
  antigravity: [['templates/antigravity/plugin.json', 'plugin.json'], ['templates/antigravity/mcp_config.json', 'mcp_config.json']],
  gemini: [['templates/gemini/gemini-extension.json', 'gemini-extension.json']],
  'claude-desktop': [['templates/claude-desktop/manifest.json', 'manifest.json']],
  'claude-code': [
    ['templates/claude-code/.claude-plugin/plugin.json', '.claude-plugin/plugin.json'],
    ['templates/claude-code/.mcp.json', '.mcp.json'],
    ...['plugin.json', 'mcp.json', '.codex-plugin/plugin.json', '.agents/plugins/marketplace.json']
      .map(name => ['templates/codex/' + name, name])
  ],
  codex: ['plugin.json', 'mcp.json', '.mcp.json', '.codex-plugin/plugin.json', '.agents/plugins/marketplace.json']
    .map(name => ['templates/codex/' + name, name])
};
export function assembleExtension(profile, argv) {
  const files = ['server.mjs', 'check.mjs', 'PROTOCOL.md', 'package.json', 'package-lock.json'].map(name => [name, name]);
  if (!Object.hasOwn(manifests, profile)) throw Error('Unknown review extension profile.');
  files.push(...manifests[profile], ['../../LICENSE', 'LICENSE'], ['../../LICENSE-SCOPE.md', 'LICENSE-SCOPE.md']);
  if (profile === 'claude-code') {
    // The reviewed Claude Code host uses one local marketplace wrapper and
    // the same shared server under its single declared plugin source.
    const prefix = 'plugins/humanity-loop-readonly/';
    for (let i=0;i<files.length;i++) files[i]=[files[i][0],prefix+files[i][1]];
    files.push(['templates/claude-code/.claude-plugin/marketplace.json', '.claude-plugin/marketplace.json']);
  }
  let created;
  try {
    const [arg, ...rest] = argv;
    if (!arg || rest.length) throw Error('Use: node assemble-' + profile + '.mjs NEW_DIRECTORY');
    const requested = resolve(arg);
    const dest = join(realpathSync(dirname(requested)), basename(requested));
    const rel = relative(source, dest);
    if (rel === '' || (!isAbsolute(rel) && rel !== '..' && !rel.startsWith('..' + sep))) {
      throw Error('Choose a new directory outside this source tree.');
    }
    for (const [from] of files) {
      if (!lstatSync(join(source, from)).isFile()) throw Error('Not a regular source file: ' + from);
    }
    mkdirSync(dest); // Exclusive: do not overwrite or populate an existing directory.
    created = dest;
    for (const [from, to] of files) {
      // All destination paths come from the fixed profile allowlist above.
      if (dirname(to) !== '.') mkdirSync(join(dest, dirname(to)), {recursive: true});
      copyFileSync(join(source, from), join(dest, to), constants.COPYFILE_EXCL);
    }
    const checkDir=profile==='claude-code'?join(dest,'plugins/humanity-loop-readonly'):dest;
    console.log('Review extension source assembled in ' + dest + '. Run npm ci --ignore-scripts and node check.mjs in ' + checkDir + ' before any optional packaging or host installation. No dependencies installed or profile changed.');
  } catch (error) {
    console.error(error.message);
    if (created) console.error('Incomplete output left in new directory: ' + created);
    process.exitCode = 1;
  }
}
