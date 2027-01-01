"use strict";
const test = require('node:test');
const assert = require('node:assert/strict');
const { maintainWatchdogAlert } = require('./sentinel_alert_actions.js');
const { ALERT_TITLE, alertBody } = require('./ops_sentinel.js');

function fixture({items=[], createError=null, listError=null}={}) {
  const calls=[];
  const issues={
    listForRepo: () => {},
    create: async args => {
      calls.push(['create',args]);
      if(createError){ const e=createError; createError=null; throw e; }
    },
    update: async args => { calls.push(['update',args]); },
    createComment: async args => { calls.push(['comment',args]); }
  };
  const github={rest:{issues},paginate:async (fn,args)=>{
    assert.equal(fn,issues.listForRepo);
    calls.push(['list',args]); if(listError)throw listError; return items;
  }};
  const context={repo:{owner:'owner',repo:'repo'}};
  const run=(status='warning',fingerprint='new',receiptUrl)=>maintainWatchdogAlert({
    github,context,receiptUrl,report:{status,fingerprint,checks:[],runAt:'2026-12-30T00:00:00Z',limitation:'fixture'},log:()=>{}
  });
  return {calls,run};
}
const issue=(state='open',body='old')=>({title:ALERT_TITLE,number:9,state,body});
const names=({calls})=>calls.map(([name])=>name);
test('watchdog creates one owner alert and ignores matching pull requests',async ()=>{
  const f=fixture({items:[{...issue(),pull_request:{}}]});
  await f.run();
  assert.deepEqual(names(f),['list','create']);
  assert.deepEqual(f.calls[0][1],{owner:'owner',repo:'repo',state:'all',per_page:100,sort:'created',direction:'desc'});
  assert.deepEqual(f.calls[1][1].assignees,['owner']);
  assert.match(f.calls[1][1].body,/<!-- sentinel:new -->/);
});
test('422 retries without assignee, unexpected errors propagate',async ()=>{
  const f=fixture({createError:{status:422}});await f.run();
  assert.deepEqual(names(f),['list','create','create']);
  assert.ok(!('assignees' in f.calls[2][1]));
  const e=fixture({createError:{status:403}});
  await assert.rejects(e.run(),x=>x.status===403);
  assert.deepEqual(names(e),['list','create']);
});
test('closed alert reopens, changed marker updates, unchanged marker is silent',async ()=>{
  for(const [existing,expected] of [[issue('closed'),['list','update','comment']],[issue(),['list','update','comment']],[issue('open','<!-- sentinel:new -->'),['list']]]){
    const f=fixture({items:[existing]});await f.run();assert.deepEqual(names(f),expected);
    if(existing.state==='closed')assert.equal(f.calls[1][1].state,'open');
    else if(expected.length>1)assert.ok(!('state' in f.calls[1][1]));
  }
});
test('healthy closes existing open alert with comment, absent alert is silent',async ()=>{
  const f=fixture({items:[issue()]});await f.run('ok');assert.deepEqual(names(f),['list','comment','update']);
  assert.equal(f.calls[2][1].state,'closed');assert.equal(f.calls[2][1].state_reason,'completed');
  const g=fixture();await g.run('ok');assert.deepEqual(names(g),['list']);
});
test('failed list cannot imply healthy or write alerts',async ()=>{
  const f=fixture({listError:Error('fixture read unavailable')});await assert.rejects(f.run('ok'),/unavailable/);
  assert.deepEqual(names(f),['list']);
});

// Fixed-clock and fake transport fixtures; no source or issue requests leave process.
const { maintainContributorSlaAlert, maintainWaystationAlert } = require('./sentinel_alert_actions.js');
const { TITLE: SLA_TITLE } = require('./contributor_intake_sla.js');
const { ROOT, API, ALERT_TITLE: WAY_TITLE } = require('./waystation_reply_watch.js');
const NOW=Date.parse('2026-12-30T08:00:00Z');
const OLD='2026-12-30T04:00:00Z';
function transport({items=[], comments={}, closed=[], readError=null}={}) {
  const calls=[], warnings=[];
  const issues={
    get:async args=>{calls.push(['get',args]);if(readError)throw readError;return {data:{state:closed.includes(args.issue_number)?'closed':'open'}};},
    listComments:()=>{},listForRepo:()=>{},
    create:async args=>{calls.push(['create',args]);},
    update:async args=>{calls.push(['update',args]);},
    createComment:async args=>{calls.push(['comment',args]);}
  };
  const github={rest:{issues},paginate:async(fn,args)=>{
    if(fn===issues.listComments){calls.push(['read-comments',args]);return comments[args.issue_number]||[];}
    assert.equal(fn,issues.listForRepo);calls.push(['list',args]);return items;
  }};
  const opts={github,context:{repo:{owner:'owner',repo:'repo'}},core:{warning:m=>warnings.push(m)},now:()=>NOW,log:()=>{}};
  return {calls,warnings,opts};
}
function records(f){return f.calls.filter(([name])=>['create','update','comment'].includes(name));}
const outside={id:21,user:{login:'outside'},created_at:OLD,body:'untrusted'};
const ack={id:22,user:{login:'owner'},created_at:'2026-12-30T05:00:00Z',body:'#issuecomment-21'};
const item=(title,state='open',body='old')=>({title,number:9,state,body});
test('SLA reads once per existing issue, excludes closed, creates alert only',async ()=>{
  const f=transport({comments:{29:[outside]},closed:[33]});await maintainContributorSlaAlert(f.opts);
  assert.deepEqual(f.calls.filter(([n])=>n==='get').map(([,a])=>a.issue_number),[29,33,34]);
  assert.deepEqual(f.calls.filter(([n])=>n==='read-comments').map(([,a])=>a.issue_number),[29,34]);
  assert.deepEqual(records(f).map(([n])=>n),['create']);
  assert.match(records(f)[0][1].body,/<!-- intake-sla:21 -->/);assert.equal(f.warnings.length,1);
});
test('SLA marker dedupes, reopens closed, closes only when acknowledged',async ()=>{
  for(const [existing,expected] of [[item(SLA_TITLE,'open','<!-- intake-sla:21 -->'),[]],[item(SLA_TITLE,'closed'),['update']],[item(SLA_TITLE),['update']]]){
    const f=transport({items:[existing],comments:{29:[outside]}});await maintainContributorSlaAlert(f.opts);
    assert.deepEqual(records(f).map(([n])=>n),expected);
  }
  const f=transport({items:[item(SLA_TITLE)],comments:{29:[outside,ack]}});await maintainContributorSlaAlert(f.opts);
  assert.deepEqual(records(f).map(([n])=>n),['comment','update']);assert.equal(records(f)[1][1].state,'closed');
});
test('SLA failed source read propagates and never closes',async()=>{
  const f=transport({items:[item(SLA_TITLE)],readError:Error('unavailable')});await assert.rejects(maintainContributorSlaAlert(f.opts),/unavailable/);assert.deepEqual(records(f),[]);
});
const REPLY='msg_12345678-aaaa';
function board(withReply=true){return {board_content:{rootId:ROOT,messages:[
  {id:ROOT,agentId:'original',createdAt:OLD},
  ...(withReply?[{id:REPLY,agentId:'outside',parentId:ROOT,createdAt:OLD}]:[])
]}};}
function fakeFetch(f,payload,{status=200,missingBody=false}={}){
  let count=0;return async (url,request)=>{
    count++;assert.equal(count,1);assert.equal(url,API);
    assert.equal(request.headers.accept,'application/json');assert.ok(request.signal instanceof AbortSignal);
    f.calls.push(['fetch',url]);
    if(missingBody)return {ok:true,body:null};
    return new Response(payload,{status});
  };
}
test('Waystation bounded public read once, creates one alert and no native reply',async()=>{
  const f=transport();await maintainWaystationAlert({...f.opts,fetchImpl:fakeFetch(f,JSON.stringify(board()))});
  assert.deepEqual(names(f),['fetch','read-comments','list','create']);
  assert.match(records(f)[0][1].body,/<!-- waystation-pending:msg_12345678-aaaa -->/);assert.equal(f.warnings.length,1);
});
test('Waystation dedupes and reopens; only owner ack closes existing',async()=>{
  for(const [existing,expect] of [[item(WAY_TITLE,'open','<!-- waystation-pending:'+REPLY+' -->'),[]],[item(WAY_TITLE,'closed'),['update']],[item(WAY_TITLE),['update']]]){
    const f=transport({items:[existing]});await maintainWaystationAlert({...f.opts,fetchImpl:fakeFetch(f,JSON.stringify(board()))});assert.deepEqual(records(f).map(([n])=>n),expect);
  }
  const f=transport({items:[item(WAY_TITLE)],comments:{34:[{user:{login:'owner'},body:REPLY}]}});await maintainWaystationAlert({...f.opts,fetchImpl:fakeFetch(f,JSON.stringify(board()))});
  assert.deepEqual(records(f).map(([n])=>n),['comment','update']);
  const g=transport({items:[item(WAY_TITLE)],comments:{34:[{user:{login:'other'},body:REPLY}]}});await maintainWaystationAlert({...g.opts,fetchImpl:fakeFetch(g,JSON.stringify(board()))});assert.deepEqual(records(g).map(([n])=>n),['update']);
});
test('Waystation HTTP, missing body, excess bytes, invalid JSON/shape never imply zero',async()=>{
  for(const [payload,options,error] of [['x',{status:503},/http_503/],['',{missingBody:true},/body_missing/],['x'.repeat(65537),{},/body_too_large/],['x',{},/json_invalid/],['{}',{},/shape_unknown/]]){
    const f=transport({items:[item(WAY_TITLE)]});await assert.rejects(maintainWaystationAlert({...f.opts,fetchImpl:fakeFetch(f,payload,options)}),error);assert.deepEqual(records(f),[]);
  }
});

test('only future route refreshes a stable receipt link once without claiming health changed',async()=>{
  const url='https://github.com/Lesterhau/humanity-loop/blob/receipts/sentinel/runtime/ops-sentinel/latest.json';
  const same='<!-- sentinel:new -->';
  const f=fixture({items:[issue('open',same)]});
  await f.run('warning','new',url);
  assert.deepEqual(names(f),['list','update','comment']);
  assert.match(f.calls[1][1].body,/receipts\/sentinel/);
  assert.match(f.calls[2][1].body,/receipt location changed/);
  const g=fixture({items:[issue('open',same+' '+url)]});
  await g.run('warning','new',url);assert.deepEqual(names(g),['list']);
  const legacy=fixture({items:[issue('open',same)]});
  await legacy.run('warning','new');assert.deepEqual(names(legacy),['list']);
});
