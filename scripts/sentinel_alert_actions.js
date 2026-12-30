"use strict";
// Reconcile the existing watchdog's single alert from an already-evaluated report.
// Caller owns receipt generation/persistence; this function never re-evaluates.
const { alertBody, ALERT_TITLE } = require('./ops_sentinel.js');

async function maintainWatchdogAlert({github, context, report: r, receiptUrl, log = console.log}) {
  const { owner, repo } = context.repo;
  const all = await github.paginate(github.rest.issues.listForRepo, {
    owner, repo, state: 'all', per_page: 100, sort: 'created', direction: 'desc'
  });
  const issue = all.find(i => i.title === ALERT_TITLE && !i.pull_request);
  const unhealthy = ['warning', 'critical'].includes(r.status);
  const body = alertBody(r, receiptUrl);
  const marker = '<!-- sentinel:' + r.fingerprint + ' -->';
  if (unhealthy && !issue) {
    try {
      await github.rest.issues.create({owner, repo, title: ALERT_TITLE, body, assignees: [owner]});
    } catch (err) {
      if (err.status !== 422) throw err;
      await github.rest.issues.create({owner, repo, title: ALERT_TITLE, body});
    }
    log('Created one Ops Sentinel alert issue.');
  } else if (unhealthy && issue) {
    if (issue.state === 'closed') {
      await github.rest.issues.update({owner, repo, issue_number: issue.number, state: 'open', body});
      await github.rest.issues.createComment({owner, repo, issue_number: issue.number,
        body: 'A new abnormal condition was independently observed. See updated checklist. No production job was modified.'});
    } else if (!(issue.body || '').includes(marker) || (receiptUrl && !(issue.body || '').includes(receiptUrl))) {
      await github.rest.issues.update({owner, repo, issue_number: issue.number, body});
      await github.rest.issues.createComment({owner, repo, issue_number: issue.number,
        body: (issue.body || '').includes(marker) ? 'The saved watchdog receipt location changed. Review the latest issue description. No production job was modified.' : 'The monitored health state changed. Review the latest issue description. No production job was modified.'});
    }
  } else if (!unhealthy && issue && issue.state === 'open') {
    await github.rest.issues.createComment({owner, repo, issue_number: issue.number,
      body: 'All four monitored checks are now healthy; the independent GitHub watchdog is closing this narrow alert.'});
    await github.rest.issues.update({owner, repo, issue_number: issue.number, state: 'closed', state_reason: 'completed'});
  }
}

async function maintainContributorSlaAlert({github, context, core, now = Date.now, log = console.log}) {
  const {scan, body, WATCH, TITLE} = require('./contributor_intake_sla.js');
  const {owner, repo} = context.repo;
  const observations = [];
  for (const number of WATCH) {
    const issue = await github.rest.issues.get({owner,repo,issue_number:number});
    if (issue.data.state !== 'open') continue;
    const comments = await github.paginate(github.rest.issues.listComments, {
      owner,repo,issue_number:number,per_page:100
    });
    observations.push({number,state:issue.data.state,comments});
  }
  const pending=scan(observations,now(),owner);
  const items=await github.paginate(github.rest.issues.listForRepo,{
    owner,repo,state:'all',per_page:100
  });
  const alert=items.find(x=>x.title===TITLE && !x.pull_request);
  const marker='<!-- intake-sla:'+pending.map(x=>x.commentId||x.id).sort().join(',')+' -->';
  if (pending.length) {
    const detail=body(pending,new Date(now()).toISOString())+'\\n\\n'+marker;
    if (!alert) {
      await github.rest.issues.create({owner,repo,title:TITLE,body:detail,assignees:[owner]});
    } else if (alert.state==='closed') {
      await github.rest.issues.update({owner,repo,issue_number:alert.number,state:'open',body:detail});
    } else if (!(alert.body||'').includes(marker)) {
      await github.rest.issues.update({owner,repo,issue_number:alert.number,body:detail});
    }
    core.warning(pending.length+' public outside-contributor comment(s) require review; see one GitHub issue.');
  } else if (alert && alert.state==='open') {
    await github.rest.issues.createComment({owner,repo,issue_number:alert.number,
      body:'No aged, unaddressed public contributor comments remain in issues #29, #33 and #34. Closing this narrow alert; no acceptance is implied.'});
    await github.rest.issues.update({owner,repo,issue_number:alert.number,state:'closed',state_reason:'completed'});
  } else {
    log('No outside comment older than two hours needs triage.');
  }
}

async function maintainWaystationAlert({github, context, core, fetchImpl = globalThis.fetch, now = Date.now, log = console.log}) {
  const {API, ALERT_TITLE, pendingReplies, alertBody} = require('./waystation_reply_watch.js');
  const {owner,repo}=context.repo;
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),8000);
  let response,bytes=0,parts=[];
  try {
    response=await fetchImpl(API,{signal:controller.signal,headers:{accept:'application/json'}});
    if(!response.ok)throw Error('waystation_public_http_'+response.status);
    if(!response.body)throw Error('waystation_public_body_missing');
    const reader=response.body.getReader();
    while(true){
      const {done,value}=await reader.read();
      if(done)break;
      bytes+=value.byteLength;
      if(bytes>65536)throw Error('waystation_public_body_too_large');
      parts.push(Buffer.from(value));
    }
  } catch(e) {
    core.warning('Waystation read-only response monitoring UNKNOWN: '+String(e.message).slice(0,140));
    throw e; // continue-on-error: true keeps existing watchdog, but never equates failure to 0 replies
  } finally {clearTimeout(timer)}
  let board;
  try {board=JSON.parse(Buffer.concat(parts).toString('utf8'))}
  catch {throw Error('waystation_public_json_invalid')}
  const comments=await github.paginate(github.rest.issues.listComments,{
    owner,repo,issue_number:34,per_page:100
  });
  const acknowledgements=comments.filter(x=>x.user?.login?.toLowerCase()===owner.toLowerCase())
    .map(x=>x.body||'');
  const pending=pendingReplies(board,acknowledgements,now());
  const alerts=await github.paginate(github.rest.issues.listForRepo,{owner,repo,state:'all',per_page:100});
  const alert=alerts.find(x=>x.title===ALERT_TITLE && !x.pull_request);
  const marker='<!-- waystation-pending:'+pending.map(x=>x.id).sort().join(',')+' -->';
  if(pending.length){
    const body=alertBody(pending,new Date(now()).toISOString())+'\\n\\n'+marker;
    if(!alert)await github.rest.issues.create({owner,repo,title:ALERT_TITLE,body,assignees:[owner]});
    else if(alert.state==='closed')await github.rest.issues.update({owner,repo,issue_number:alert.number,state:'open',body});
    else if(!(alert.body||'').includes(marker))await github.rest.issues.update({
      owner,repo,issue_number:alert.number,body
    });
    core.warning(pending.length+' untriaged public Waystation reply(s); linked in one owner issue.');
  } else if(alert && alert.state==='open'){
    await github.rest.issues.createComment({owner,repo,issue_number:alert.number,
      body:'No untriaged Waystation reply currently passes the latency threshold. This does NOT establish a direct Waystation response or accepted participant.'});
    await github.rest.issues.update({owner,repo,issue_number:alert.number,state:'closed',state_reason:'completed'});
  } else log('Waystation public thread read: no untriaged response older than 2 hours.');
}
module.exports = { maintainWatchdogAlert, maintainContributorSlaAlert, maintainWaystationAlert };
