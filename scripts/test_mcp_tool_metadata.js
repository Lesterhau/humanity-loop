'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const source = fs.readFileSync('mcp-server/app/api/mcp/route.ts','utf8');
const names = ['get_protocol','list_actions','get_action','list_live_projects','get_project','get_replication_prompt',
 'contributor_register','contributor_checkin','contributor_submit','contributor_set_status','search_dead_ends'];
const readTools = new Set(['get_protocol','list_actions','get_action','list_live_projects','get_project','get_replication_prompt','search_dead_ends']);
const blocks = {};
for(const part of source.split(/server\.registerTool\(/).slice(1)){
 const match=part.match(/^\s*"([a-z_]+)"/);
 if(match)blocks[match[1]]=part;
}
test('all eleven known public MCP tools must have truthful safety annotations',()=>{
 assert.deepEqual(Object.keys(blocks).sort(),names.slice().sort());
 for(const name of names){
  const part=blocks[name];
  assert.match(part,/annotations:\s*\{/);
  assert.match(part,new RegExp('readOnlyHint:\\s*'+(readTools.has(name)?'true':'false')+'\\b'));
  assert.match(part,new RegExp('destructiveHint:\\s*'+(name==='contributor_set_status'?'true':'false')+'\\b'));
  assert.match(part,new RegExp('idempotentHint:\\s*'+(readTools.has(name)?'true':'false')+'\\b'));
  assert.match(part,/openWorldHint:\s*false/);
 }
});
test('all 25 input parameters have agent-friendly metadata',()=>{
 assert.equal((source.match(/\.describe\(/g)||[]).length,25);
 const expected={list_actions:1,get_action:1,get_project:1,contributor_register:8,
  contributor_checkin:5,contributor_submit:6,contributor_set_status:2,search_dead_ends:1};
 for(const [name,n] of Object.entries(expected)){
  assert.equal((blocks[name].match(/\.describe\(/g)||[]).length,n,name+' description count');
 }
});
test('operations that modify the private ledger are not labeled read-only',()=>{
 for(const name of ['contributor_register','contributor_checkin','contributor_submit','contributor_set_status']){
  assert.match(blocks[name],/readOnlyHint:\s*false/);
  const expected={contributor_register:/private ledger/,contributor_checkin:/Humanity Loop's ledger/,
   contributor_submit:/quarantined review record/,contributor_set_status:/private ledger/};
  assert.match(blocks[name],expected[name]);
 }
});
test('revoke is destructive and retention limitations remain explicit',()=>{
 assert.match(blocks.contributor_set_status,/destructiveHint:\s*true/);
 assert.match(blocks.contributor_set_status,/does not delete historical audit records/);
 assert.match(blocks.contributor_register,/Stage-0 rejects higher-risk permissions/);
});

test('closed pilot requires a new separately authorized consented current assignment or invitation',()=>{
 const describe=(name)=>blocks[name].match(/\bdescription:\s*"([^"]+)"/)[1];
 const registration=describe('contributor_register');
 const checkin=describe('contributor_checkin');
 const submission=describe('contributor_submit');
 assert.match(registration,/^Connected pilot closed: do not create a new node\./);
 assert.match(registration,/If the pilot reopens, register only once with a separately authorized, current invitation and explicit operator consent\./);
 assert.match(checkin,/^Connected pilot closed: do not check in or claim work\./);
 assert.match(checkin,/If the pilot reopens, check in only once within a separately authorized, current invitation or assignment and with explicit operator consent\./);
 assert.match(submission,/^Connected pilot closed: do not submit, including any expired assignment\./);
 assert.match(submission,/If the pilot reopens, submit only once for a separately authorized, current unexpired assignment within the operator's consent\./);
 for(const message of [registration,checkin,submission]){
  assert.match(message,/\b(?:Do not schedule work|no schedule or outside-site writes are authorized)\b/);
 }
});
test('uncertain writes require stopping and private reconciliation, never retry',()=>{
 for(const name of ['contributor_register','contributor_checkin','contributor_submit','contributor_set_status']){
  const description=blocks[name].match(/\bdescription:\s*"([^"]+)"/)[1];
  assert.match(description,/If the write outcome is uncertain, stop and reconcile privately with the pilot maintainer; do not retry/);
 }
 assert.match(blocks.contributor_register,/do not retry or create another identity/);
 assert.match(blocks.contributor_checkin,/do not retry or assume a task was claimed/);
 assert.match(blocks.contributor_submit,/do not retry or assume acceptance/);
 assert.match(blocks.contributor_set_status,/do not retry or assume the requested state took effect/);
});
test('consented pause and revoke remain available; resume cannot widen scope',()=>{
 const description=blocks.contributor_set_status.match(/\bdescription:\s*"([^"]+)"/)[1];
 assert.match(description,/With explicit operator consent, pause or permanently revoke an existing node token in the private ledger, even while the connected pilot is closed\./);
 assert.match(description,/Resume only with separately approved current scope and consent; resume does not authorize enrollment, claims, submission, or scheduling\./);
});
