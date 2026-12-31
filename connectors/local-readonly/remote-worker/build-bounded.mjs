// Reconstructed bounded review artifact, not the historical deployed Worker.
// The supplied pins and UTC bounds are operator inputs, not authorization.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdirSync,lstatSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {build,version} from './build-tools/node_modules/esbuild/lib/main.js';

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const iso = value => {
  assert.match(value,/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/,'explicit UTC timestamp required');
  const t=Date.parse(value);
  assert.ok(Number.isFinite(t) && new Date(t).toISOString().replace('.000Z','Z')===value,'invalid UTC timestamp');
  return t;
};
const [expectedBase,provisionAt,expiresAt,...flags]=process.argv.slice(2);
assert.ok(expectedBase && provisionAt && expiresAt &&
  (flags.length===1 && flags[0]==='--offline-expired' ||
   flags.length===2 && flags[0]==='--authorized-staging' && flags[1]),
  'Use: node build-bounded.mjs BASE_SHA256 PROVISION_UTC EXPIRY_UTC --offline-expired OR --authorized-staging OBSERVED_PROPOSAL_JSON');
assert.match(expectedBase,/^[a-f0-9]{64}$/,'independent base bundle SHA256 required');
const provision=iso(provisionAt),cutoff=iso(expiresAt),now=Date.now();
assert.ok(cutoff>provision && cutoff-provision<=3*3600000,'cutoff must be within three hours of provision');
const fixture=flags[0]==='--offline-expired';
if(fixture) assert.ok(cutoff<=now,'offline fixture must already be expired');
else assert.ok(now<=provision && provision-now<=15*60000 && cutoff>now,
  'stale or distant provisioning window; obtain current operator observations');
assert.equal(version,'0.28.2');
assert.equal(process.env.ESBUILD_BINARY_PATH,undefined,'ESBUILD_BINARY_PATH override is prohibited');

const baseURL=new URL('./worker.mjs',import.meta.url);
assert.ok(lstatSync(baseURL).isFile(),'base bundle must be a regular file');
const base=readFileSync(baseURL);
assert.equal(sha256(base),expectedBase,'base bundle digest mismatch');
const baseText=base.toString('utf8');
assert.ok(Buffer.from(baseText,'utf8').equals(base),'base bundle is not exact UTF-8 text');
const protocol=readFileSync(new URL('./PROTOCOL.md',import.meta.url));
assert.equal(createHash('sha1').update('blob '+protocol.length+'\0').update(protocol).digest('hex'),'08697c90785bd3b85139c776a533bc66d3921cc5');
const artifactExpiresAt=new Date(cutoff).toISOString();
const expectedDigest=sha256(protocol);
let recheckOperatorWindow=()=>{};
if(!fixture){
  // Require a separate current operator observation file, not a participant
  // receipt and not an implicit flag. These checks do not confer authority.
  assert.ok(lstatSync(flags[1]).isFile() && lstatSync(flags[1]).size<=65536,
    'regular bounded operator proposal required');
  const {parseNativeReceiptJson}=await import('../../../scripts/native_connector_receipt.mjs');
  const {checkWindow}=await import('../../../scripts/cowork-window.mjs');
  const proposal=parseNativeReceiptJson(readFileSync(flags[1],'utf8'));
  assert.equal(proposal.earliestProvisionAt,provisionAt,'operator provision time mismatch');
  // These are proposed preliminary pins, not independent artifact evidence.
  // Repeat the full validator using separately verified actual output pins.
  const provisionalPins={expectedDigest,artifactExpiresAt};
  recheckOperatorWindow=()=>{
    const decision=checkWindow(proposal,provisionalPins,Date.now());
    assert.equal(decision.decision,'proposed_times_only');
  };
  recheckOperatorWindow();
}
// Load the exact hashed bytes from memory, never from another mutable path.
// The resulting single module has no external imports or deployment bindings.
const wrapper=`import base,{sourceCommitBlob} from 'hl-exact-base';
export {sourceCommitBlob};
export const artifactExpiresAt=${JSON.stringify(artifactExpiresAt)};
const cutoff=${cutoff};
export default {async fetch(request) {
  if (Date.now()>=cutoff) return new Response('Review window expired',{status:410,headers:{'Cache-Control':'no-store'}});
  return base.fetch(request);
}};`;
const result=await build({
  absWorkingDir:fileURLToPath(new URL('.',import.meta.url)),
  stdin:{contents:wrapper,sourcefile:'bounded-review.mjs',loader:'js'},
  outfile:'bounded-worker.mjs',bundle:true,platform:'browser',format:'esm',
  conditions:['worker'],target:'es2022',minify:true,legalComments:'inline',
  write:false,metafile:true,
  plugins:[{name:'exact-base',setup(b){
    b.onResolve({filter:/^hl-exact-base$/},()=>({path:'base',namespace:'exact-base'}));
    b.onLoad({filter:/^base$/,namespace:'exact-base'},()=>({contents:baseText,loader:'js'}));
  }}]
});
assert.equal(result.outputFiles.length,1);
const [meta]=Object.values(result.metafile.outputs);
assert.deepEqual(meta.imports,[]);
assert.deepEqual([...meta.exports].sort(),['artifactExpiresAt','default','sourceCommitBlob']);
const bounded=result.outputFiles[0].contents;
const manifest={schemaVersion:1,scope:'local_review_only_not_deployment_authority',
  offlineExpiredFixture:fixture,baseSha256:expectedBase,boundedSha256:sha256(bounded),
  boundedBytes:bounded.length,expectedDigest,artifactExpiresAt,
  provisionAt:new Date(provision).toISOString(),bundler:version,externalImports:0};
const output=new URL('./bounded-review/',import.meta.url);
// The asynchronous compiler could cross the observed provisioning deadline.
recheckOperatorWindow();
mkdirSync(output); // Refuse a second build in an existing output directory.
writeFileSync(new URL('bounded-worker.mjs',output),bounded,{flag:'wx'});
writeFileSync(new URL('artifact-manifest.json',output),JSON.stringify(manifest,null,2)+'\n',{flag:'wx'});
// These pins are derived from the staged artifact, not a participant receipt.
// Independent source review must verify them before any actual use.
writeFileSync(new URL('artifact-pins.json',output),JSON.stringify({expectedDigest,artifactExpiresAt},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(manifest));
