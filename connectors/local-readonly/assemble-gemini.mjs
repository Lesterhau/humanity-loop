import {constants, copyFileSync, lstatSync, mkdirSync, realpathSync} from 'node:fs';
import {basename, dirname, isAbsolute, join, relative, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const source = realpathSync(fileURLToPath(new URL('.', import.meta.url)));
const files = ['server.mjs', 'check.mjs', 'PROTOCOL.md', 'package.json', 'package-lock.json'].map(name => [name, name]);
files.push(['templates/gemini/gemini-extension.json', 'gemini-extension.json'],
  ['../../LICENSE', 'LICENSE'], ['../../LICENSE-SCOPE.md', 'LICENSE-SCOPE.md']);
let created;
try {
  const [arg, ...rest] = process.argv.slice(2);
  if (!arg || rest.length) throw Error('Use: node assemble-gemini.mjs NEW_DIRECTORY');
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
  for (const [from, to] of files) copyFileSync(join(source, from), join(dest, to), constants.COPYFILE_EXCL);
  console.log('Review extension source assembled in ' + dest + '. Run npm ci --ignore-scripts and node check.mjs there before choosing whether to install in Gemini CLI. No dependencies installed or profile changed.');
} catch (error) {
  console.error(error.message);
  if (created) console.error('Incomplete output left in new directory: ' + created);
  process.exitCode = 1;
}
