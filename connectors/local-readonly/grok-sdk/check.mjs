import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';

const project = dirname(fileURLToPath(import.meta.url));
const cli = resolve(project, 'node_modules/@grok/agent-sdk/dist/bin/agent-serve.js');
const bytes = readFileSync(resolve(project, '../PROTOCOL.md'));
const blob = '08697c90785bd3b85139c776a533bc66d3921cc5';
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'), blob);
const scratch = mkdtempSync(resolve(tmpdir(), 'hl-grok-readonly-'));
// No account, provider token, proxy credential, repository, or ambient SDK profile.
const env = {HOME:scratch, USERPROFILE:scratch, TMPDIR:scratch, TEMP:scratch, TMP:scratch,
  PATH:dirname(process.execPath), OTEL_SDK_DISABLED:'true', DO_NOT_TRACK:'1'};
if (process.platform === 'win32' && process.env.SystemRoot) env.SystemRoot = process.env.SystemRoot;
function call(args) {
  const r = spawnSync(process.execPath, [cli, ...args, '--json'], {
    cwd:project, env, encoding:'utf8', timeout:40000, maxBuffer:1024*1024
  });
  if (r.error) throw r.error;
  assert.equal(r.status, 0, String(r.stderr).slice(0, 1200));
  return JSON.parse(r.stdout);
}
try {
  assert.equal(call(['validate', '--dir', project]).ok, true);
  const info = call(['info','--dir',project]);
  assert.equal(info.agents.length,1);
  const a = info.agents[0];
  assert.deepEqual(a.connections,[{name:'humanity_loop',transport:process.execPath,advertiseTools:true,effects:['read'],tools:['get_protocol']}]);
  for (const key of ['tools','schedules','hooks','subagents','extensions']) assert.deepEqual(a[key],[]);
  const r = call(['tool','call','get_protocol','--dir',project,'--state-root',resolve(scratch,'state'),'--input','{}']);
  assert.equal(r.ok,true); assert.equal(r.isError,false); assert.equal(r.toolName,'get_protocol');
  assert.match(r.callId,/^tool_get_protocol_/);
  const result = JSON.parse(r.result);
  assert.deepEqual(result, {source:'https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md',capturedDate:'2026-12-12',snapshot:true,blob,content:bytes.toString('utf8')});
  console.log('GROK SDK direct tool call passed; exact public snapshot; no model turn, schedule, or hosted endpoint.');
} finally { rmSync(scratch,{recursive:true,force:true}); }
