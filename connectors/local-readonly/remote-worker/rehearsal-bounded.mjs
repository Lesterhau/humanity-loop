import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {Client,StreamableHTTPClientTransport} from '@modelcontextprotocol/client';
import worker,{artifactExpiresAt,sourceCommitBlob} from './bounded-review/bounded-worker.mjs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
const checker=process.argv[2] ? pathToFileURL(resolve(process.argv[2])) : new URL('../../../scripts/cowork-window.mjs',import.meta.url);
const {checkWindow}=await import(checker);
const sha256=b=>createHash('sha256').update(b).digest('hex');
const read=p=>readFileSync(new URL(p,import.meta.url));
const manifest=JSON.parse(read('./bounded-review/artifact-manifest.json'));
const pins=JSON.parse(read('./bounded-review/artifact-pins.json'));
const protocol=read('./PROTOCOL.md');
assert.equal(manifest.offlineExpiredFixture,true,'fixture-only rehearsal');
assert.equal(manifest.schemaVersion,1);
assert.equal(manifest.scope,'local_review_only_not_deployment_authority');
assert.equal(manifest.boundedBytes,read('./bounded-review/bounded-worker.mjs').length);
assert.equal(manifest.externalImports,0);
assert.equal(manifest.expectedDigest,sha256(protocol));
assert.equal(manifest.bundler,'0.28.2');
assert.equal(sourceCommitBlob,'08697c90785bd3b85139c776a533bc66d3921cc5');
assert.equal(manifest.baseSha256,sha256(read('./worker.mjs')));
assert.equal(manifest.boundedSha256,sha256(read('./bounded-review/bounded-worker.mjs')));
assert.deepEqual(pins,{expectedDigest:sha256(protocol),artifactExpiresAt});
assert.equal(artifactExpiresAt,manifest.artifactExpiresAt);
const cutoff=Date.parse(artifactExpiresAt),provision=Date.parse(manifest.provisionAt);
assert.ok(cutoff<=Date.now());
const iso=t=>new Date(t).toISOString().replace('.000Z','Z');
const plan={includedCapacityConfirmed:true,usageCreditsOff:true,remoteConnectorOnly:true,
  isolatedToolNoInteractiveApprovalConfirmed:true,deleteControlSeen:true,operatorAvailableThroughCleanup:true,
  usageCheckedAt:iso(provision),earliestProvisionAt:iso(provision),
  proposedFirstDueAt:iso(provision+10*60000),plannedCleanupCompleteBy:iso(provision+25*60000),
  nextMode:'native_once',nativeOnceSeen:true,proposedSecondDueAt:null};
assert.equal(checkWindow(plan,pins,provision).hardStopUtc,artifactExpiresAt);
const base='https://worker.invalid';
const originalFetch=globalThis.fetch,originalClock=Date.now;
globalThis.fetch=()=>{throw Error('No outbound calls permitted')};
Date.now=()=>cutoff-1;
const client=new Client({name:'bounded-fixture',version:'1.0.0'},{versionNegotiation:{mode:'auto'}});
const transport=new StreamableHTTPClientTransport(new URL(base+'/api/mcp-readonly'),{
  fetch:async(input,init)=>{const r=new Request(input,init);assert.equal(new URL(r.url).origin,base);return worker.fetch(r)}
});
try{
  await client.connect(transport);
  const {tools}=await client.listTools();
  assert.deepEqual(tools.map(t=>t.name),['get_protocol']);
  const response=await client.callTool({name:'get_protocol',arguments:{}});
  assert.ok(!response.isError);
  const data=JSON.parse(response.content[0].text);
  assert.equal(data.content,protocol.toString('utf8'));
  let extraDenied=false;try{extraDenied=(await client.callTool({name:'get_protocol',arguments:{unexpected:true}})).isError===true}catch(e){extraDenied=/invalid|argument|unrecognized|unexpected/i.test(String(e))}
  assert.ok(extraDenied,'Unexpected arguments must be refused');
  for(const name of ['contributor_register','contributor_checkin','contributor_submit','contributor_set_status']){
    let denied=false;try{denied=(await client.callTool({name,arguments:{}})).isError===true}catch(e){denied=/not found|unknown|not registered/i.test(String(e))}
    assert.ok(denied,name);
  }
  assert.equal((await worker.fetch(new Request(base+'/api/mcp',{method:'POST'}))).status,404);
  for(const at of [cutoff,cutoff+1]){
    Date.now=()=>at;
    for(const method of ['POST','GET','DELETE']){
      const r=await worker.fetch(new Request(base+'/api/mcp-readonly',{method}));
      assert.equal(r.status,410);
      assert.equal(r.headers.get('cache-control'),'no-store');
    }
    assert.equal((await worker.fetch(new Request(base+'/api/mcp',{method:'POST'}))).status,410);
  }
}finally{
  Date.now=originalClock;globalThis.fetch=originalFetch;
  await client.close();
}
const basePin=manifest.baseSha256;
const cases=[
 [[basePin,iso(provision)],/Use:/],
 [[basePin,'2000-02-30T00:00:00Z',iso(cutoff),'--offline-expired'],/invalid UTC/],
 [[basePin,iso(provision),iso(provision+3*3600000+1000),'--offline-expired'],/within three hours/],
 [[basePin,iso(provision),iso(cutoff)],/Use:/],
 [[basePin,iso(provision),iso(cutoff),'--authorized-staging'],/Use:/],
 [[basePin,iso(provision),iso(cutoff),'--unknown'],/Use:/],
 [[basePin,iso(provision),iso(cutoff),'--authorized-staging','missing.json'],/stale or distant/],
 [['0'.repeat(64),iso(provision),iso(cutoff),'--offline-expired'],/digest mismatch/],
 [[basePin,iso(provision),iso(cutoff),'--offline-expired'],/EEXIST/]
];
for(const [args,pattern] of cases){
 const result=spawnSync(process.execPath,['build-bounded.mjs',...args],{encoding:'utf8',timeout:30000});
 assert.notEqual(result.status,0);
 assert.match(result.stderr,pattern);
}
console.log('BOUNDED_FIXTURE_PASS: exact SDK read; all writes unavailable; six expired requests 410 no-store; canonical absent; pins/window/invalid bounds verified; no deployment.');
