'use strict';
// Deterministic, read-only intake receipt: plain code decides whether these reads happen, not a model.
// Covers four of the five intake sources. AgentMail needs a credential, so it is always "not_covered".
// The receipt is public: counts, comment IDs, times and fixed reason codes only. No names, text or raw errors.
//   node scripts/intake_snapshot.js          print a receipt, change nothing
//   node scripts/intake_snapshot.js <file>   also save it there, keeping the last good read times
// Exits 1 when any covered source could not be verified.
const fs=require('node:fs'), path=require('node:path');
const {WATCH}=require('./contributor_intake_sla');
const OWNER='Lesterhau';
const ISSUES_URL='https://api.github.com/repos/Lesterhau/humanity-loop/issues/';
const COUNTS_URL='https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node?public_status=1';
const COUNT_KEYS=['registered_nodes','submissions','awaiting_review','accepted','available_tasks'];
const EXPECTED=[...WATCH.map(n=>'github_issue_'+n),'pilot_counts'];
const REQUEST_MS=8000, TOTAL_MS=60000, PAGE=100, MAX_PAGES=20, SKEW_MS=10*60000;

class Unknown extends Error { constructor(reason){super(reason);this.reason=reason;} }
const need=(ok,reason)=>{if(!ok) throw new Unknown(reason);};
const isCount=v=>Number.isSafeInteger(v)&&v>=0;
const time=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\dT/.test(v)?Date.parse(v):NaN;

async function readJson(fetchImpl,url,{headers={},maxBytes,deadline}) {
  const chunks=[], left=deadline-Date.now();let size=0;
  need(left>0,'timeout');
  try {
    const response=await fetchImpl(url,{method:'GET',redirect:'error',headers,
      signal:AbortSignal.timeout(Math.min(REQUEST_MS,left))});
    need(response.ok,'http_'+response.status);
    for await (const chunk of response.body||[]) {
      size+=chunk.byteLength;need(size<=maxBytes,'body_too_large');chunks.push(chunk);
    }
  } catch(e) {
    if(e instanceof Unknown) throw e;
    throw new Unknown(e?.name==='TimeoutError'||e?.name==='AbortError'?'timeout':'network_error');
  }
  try {return JSON.parse(Buffer.concat(chunks).toString('utf8'));} catch {throw new Unknown('invalid_json');}
}

function summarizeIssue(number,issue,comments,now) {
  need(issue?.number===number&&['open','closed'].includes(issue.state)&&isCount(issue.comments),'invalid_issue');
  const seen=new Set();
  for(const c of comments) {
    const at=time(c?.created_at);
    need(Number.isSafeInteger(c?.id)&&c.id>0&&!seen.has(c.id)&&at<=now+SKEW_MS,'invalid_comment');
    seen.add(c.id);
  }
  need(comments.length===issue.comments,'count_mismatch');
  const newest=list=>list.length?(({id,created_at})=>({id,created_at}))(
    list.reduce((a,b)=>time(b.created_at)>time(a.created_at)||(b.created_at===a.created_at&&b.id>a.id)?b:a)):null;
  const outside=comments.filter(({user})=>{
    const login=String(user?.login||'').toLowerCase();
    return login!==OWNER.toLowerCase()&&!login.endsWith('[bot]')&&user?.type!=='Bot';
  });
  return {state:issue.state,comment_count:comments.length,latest_comment:newest(comments),
    outside_comment_count:outside.length,latest_outside_comment:newest(outside)};
}

async function readIssue(fetchImpl,number,now,token,deadline) {
  const headers={accept:'application/vnd.github+json','user-agent':'humanity-loop-intake-snapshot',
    ...(token?{authorization:'Bearer '+token}:{})};
  const get=suffix=>readJson(fetchImpl,ISSUES_URL+number+suffix,{headers,maxBytes:20*1024*1024,deadline});
  for(let attempt=1;;attempt++) {
    const issue=await get('');
    const comments=[];
    for(let page=1;;page++) {
      need(page<=MAX_PAGES,'too_many_pages');
      const batch=await get(`/comments?per_page=${PAGE}&page=${page}`);
      need(Array.isArray(batch),'invalid_comment');
      comments.push(...batch);
      if(batch.length<PAGE) break;
    }
    try {return summarizeIssue(number,issue,comments,now);}
    catch(e) {if(attempt===2) throw e;} // Read again once: a comment can land between the two requests.
  }
}

async function readCounts(fetchImpl,now,deadline) {
  const raw=await readJson(fetchImpl,COUNTS_URL,{headers:{accept:'application/json'},maxBytes:4096,deadline});
  need(raw&&typeof raw==='object'&&COUNT_KEYS.every(k=>isCount(raw[k])),'invalid_counts');
  const at=time(raw.checked_at);
  need(raw.awaiting_review+raw.accepted<=raw.submissions&&Number.isFinite(at),'invalid_counts');
  need(Math.abs(now-at)<=SKEW_MS,'stale_counts');
  return Object.fromEntries(COUNT_KEYS.map(k=>[k,raw[k]])); // "rejected" is not public, so it is not covered.
}

async function snapshot({fetchImpl=fetch,now=Date.now(),token='',previous=null,trigger='local',runUrl=null,totalMs=TOTAL_MS}={}) {
  const checked_at=new Date(now).toISOString();
  // One limit across every page and retry, so the step always has time left to save what it learned.
  const deadline=Date.now()+totalMs;
  const readers=[...WATCH.map(n=>()=>readIssue(fetchImpl,n,now,token,deadline)),()=>readCounts(fetchImpl,now,deadline)];
  const results=await Promise.all(readers.map(async (read,i)=>{
    try {return {status:'verified',...await read(),last_verified_at:checked_at};}
    catch(e) {
      const last=time(previous?.sources?.[EXPECTED[i]]?.last_verified_at);
      return {status:'unknown',reason:e instanceof Unknown?e.reason:'unexpected_error',
        last_verified_at:Number.isFinite(last)?new Date(last).toISOString():null};
    }
  }));
  const verified=results.filter(r=>r.status==='verified').length;
  return {schemaVersion:1,checked_at,trigger,run_url:runUrl,complete:verified===EXPECTED.length,
    verified_sources:verified,expected_sources:EXPECTED.length,
    sources:{...Object.fromEntries(EXPECTED.map((k,i)=>[k,results[i]])),
      agentmail:{status:'not_covered',reason:'needs_authorised_connector'}},
    note:'Public metadata only. "unknown" is never zero. Not a Worker run, a registration, an acceptance or a review.'};
}

function readPrevious(file) {
  try {return JSON.parse(fs.readFileSync(file,'utf8'));} catch {return null;}
}
function writeReceipt(receipt,file) {
  fs.mkdirSync(path.dirname(file),{recursive:true});
  fs.writeFileSync(file,JSON.stringify(receipt,null,2)+'\n');
}

async function main() {
  const env=process.env, file=process.argv[2];
  const receipt=await snapshot({token:env.GITHUB_TOKEN||'',previous:file?readPrevious(file):null,trigger:env.GITHUB_EVENT_NAME||'local',
    runUrl:env.GITHUB_RUN_ID?`${env.GITHUB_SERVER_URL}/${env.GITHUB_REPOSITORY}/actions/runs/${env.GITHUB_RUN_ID}`:null});
  if(file) writeReceipt(receipt,file);
  console.log(JSON.stringify(receipt,null,2));
  for(const k of EXPECTED) if(receipt.sources[k].status!=='verified')
    console.log(`::warning::Intake source ${k} is UNKNOWN (${receipt.sources[k].reason}). This does not mean zero.`);
  if(!receipt.complete) process.exitCode=1;
}
if(require.main===module) main();
module.exports={snapshot,readPrevious,writeReceipt,TOTAL_MS};
