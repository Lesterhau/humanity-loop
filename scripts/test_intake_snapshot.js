'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'), os=require('node:os'), path=require('node:path');
const {spawnSync}=require('node:child_process');
const {snapshot,writeReceipt,readPrevious,TOTAL_MS}=require('./intake_snapshot');
const COUNTS_URL='https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node?public_status=1';
const NOW=Date.parse('2026-12-30T06:00:00Z');
const COUNTS={registered_nodes:0,submissions:0,awaiting_review:0,accepted:0,available_tasks:0,checked_at:'2026-12-30T05:59:58.123456+00:00',reminder:'x'};
const note=(id,login='Lesterhau',at='2026-12-21T02:13:51Z',type='User')=>({id,user:login&&{login,type},created_at:at,body:'PRIVATE-BODY person@example.org'});
const many=(n,from=1)=>Array.from({length:n},(_,i)=>note(from+i));
const reply=(value,init={})=>new Response(typeof value==='string'?value:JSON.stringify(value),{status:200,headers:{'content-type':'application/json'},...init});
// A fake network. `over` replaces one URL's answer; every request is logged.
function network({threads={29:many(4,100),33:many(34,200),34:many(6,300)},counts=COUNTS,totals={},state={},over={}}={}){
  const calls=[];
  const fetchImpl=async(url,options)=>{
    calls.push({url:String(url),options});
    for(const [part,answer] of Object.entries(over)) if(String(url).includes(part)) return answer(options,calls);
    if(url===COUNTS_URL) return reply(counts);
    const u=new URL(url), m=u.pathname.match(/issues\/(\d+)(\/comments)?$/), n=Number(m[1]), list=threads[n];
    if(!m[2]) return reply({number:n,state:state[n]||'open',comments:totals[n]??list.length});
    const page=Number(u.searchParams.get('page')), size=Number(u.searchParams.get('per_page'));
    return reply(list.slice((page-1)*size,page*size));
  };
  return {fetchImpl,calls};
}
const run=(net,extra={})=>snapshot({fetchImpl:net.fetchImpl,now:NOW,...extra});

test('four public sources verify; AgentMail is never reported as read',async()=>{
  const r=await run(network());
  assert.equal(r.complete,true);assert.equal(r.verified_sources,4);assert.equal(r.expected_sources,4);
  assert.deepEqual([29,33,34].map(n=>r.sources['github_issue_'+n].comment_count),[4,34,6]);
  assert.equal(r.sources.pilot_counts.submissions,0);
  assert.equal(r.sources.agentmail.status,'not_covered');
  assert.equal(r.checked_at,'2026-12-30T06:00:00.000Z');
});
test('comment text, names and email addresses never reach the receipt',async()=>{
  const r=await run(network({threads:{29:[note(1,'outside-person')],33:[note(2)],34:[note(3)]}}));
  assert.doesNotMatch(JSON.stringify(r),/PRIVATE-BODY|example\.org|outside-person/);
  assert.equal(r.sources.github_issue_29.outside_comment_count,1);
  assert.deepEqual(r.sources.github_issue_29.latest_outside_comment,{id:1,created_at:'2026-12-21T02:13:51Z'});
  assert.equal(r.sources.github_issue_33.latest_outside_comment,null);
});
test('bots and the owner are not outsiders; a deleted account is',async()=>{
  const r=await run(network({threads:{29:[note(1,'github-actions[bot]'),note(2,'app','2026-12-21T02:13:51Z','Bot'),note(3,'LESTERHAU'),note(4,null)],33:[],34:[]}}));
  assert.equal(r.sources.github_issue_29.outside_comment_count,1);
  assert.equal(r.sources.github_issue_29.latest_outside_comment.id,4);
  assert.equal(r.sources.github_issue_33.latest_comment,null);
});
test('pagination reads every page',async()=>{
  const net=network({threads:{29:many(250,1),33:many(100,1000),34:many(1,5000)}});
  const r=await run(net);
  assert.equal(r.sources.github_issue_29.comment_count,250);assert.equal(r.sources.github_issue_33.comment_count,100);
  assert.equal(net.calls.filter(c=>c.url.includes('/29/comments')).length,3);
});
test('one failed source is unknown, never zero, and the others still verify',async()=>{
  const r=await run(network({over:{'/issues/33':()=>reply('secret upstream detail',{status:502})}}));
  assert.equal(r.complete,false);assert.equal(r.verified_sources,3);
  assert.deepEqual(r.sources.github_issue_33,{status:'unknown',reason:'http_502',last_verified_at:null});
  assert.doesNotMatch(JSON.stringify(r),/secret upstream/);
});
test('network, timeout, redirect and unreadable answers map to fixed reasons',async()=>{
  const cases=[
    [()=>{throw new TypeError('connect ECONNREFUSED 10.0.0.1')},'network_error'],
    [()=>{throw new DOMException('slow','TimeoutError')},'timeout'],
    [()=>reply('<html>'),'invalid_json'],
    [()=>reply('x'.repeat(5000)),'body_too_large'],
    [()=>reply({error:'pilot_status_unavailable'},{status:503}),'http_503'],
  ];
  for(const [answer,reason] of cases){
    const r=await run(network({over:{'public_status':answer}}));
    assert.deepEqual(r.sources.pilot_counts,{status:'unknown',reason,last_verified_at:null});
    assert.equal(r.verified_sources,3);
  }
});
test('malformed or inconsistent counts are rejected',async()=>{
  const bad=[{submissions:-1},{registered_nodes:-1},{submissions:'0'},{accepted:1.5},{registered_nodes:null},{accepted:2,submissions:1},{checked_at:'soon'},{checked_at:undefined}];
  for(const change of bad){
    const r=await run(network({counts:{...COUNTS,...change}}));
    assert.equal(r.sources.pilot_counts.status,'unknown',JSON.stringify(change));
    assert.equal(r.sources.pilot_counts.reason,'invalid_counts');
  }
  for(const counts of [null,[],'ok']) assert.equal((await run(network({counts}))).sources.pilot_counts.status,'unknown');
});
test('a cached or future count is stale, not current',async()=>{
  const at=async checked_at=>(await run(network({counts:{...COUNTS,checked_at}}))).sources.pilot_counts;
  for(const t of ['2026-12-30T05:49:00Z','2026-12-30T06:11:00Z']) assert.equal((await at(t)).reason,'stale_counts',t);
  for(const t of ['2026-12-30T05:51:00Z','2026-12-30T06:09:00Z']) assert.equal((await at(t)).status,'verified',t);
});
test('the rejected count is not public, so it is neither reported nor inferred',async()=>{
  const {pilot_counts}=(await run(network({counts:{...COUNTS,submissions:5,awaiting_review:2,accepted:1,rejected:9}}))).sources;
  assert.deepEqual(pilot_counts,{status:'verified',registered_nodes:0,submissions:5,awaiting_review:2,accepted:1,available_tasks:0,last_verified_at:'2026-12-30T06:00:00.000Z'});
});
test('latest means latest: order, ties and the owner are handled',async()=>{
  const list=[note(5,'a','2026-12-10T00:00:00Z'),note(9,'Lesterhau','2026-12-29T00:00:00Z'),note(2,'b','2026-12-20T00:00:00Z'),
    note(8,'c','2026-12-20T00:00:00Z'),note(7,'d','2026-12-20T00:00:00Z'),note(1,'e','2026-12-01T00:00:00Z')];
  for(const order of [list,[...list].reverse()]){
    const i=(await run(network({threads:{29:order,33:[],34:[]}}))).sources.github_issue_29;
    assert.equal(i.latest_comment.id,9);assert.equal(i.latest_outside_comment.id,8);assert.equal(i.outside_comment_count,5);
  }
});
test('malformed, duplicate or future comments are rejected',async()=>{
  const bad=[[note(1),note(1)],[note(0)],[note('7')],[{...note(1),created_at:'yesterday'}],[note(1,'x','2026-12-31T00:00:00Z')],[null]];
  for(const list of bad){
    const r=await run(network({threads:{29:list,33:[],34:[]}}));
    assert.equal(r.sources.github_issue_29.reason,'invalid_comment',JSON.stringify(list));
  }
});
test('the wrong issue, an odd state, or too many comments is unknown',async()=>{
  for(const v of [{number:34,state:'open',comments:34},{number:33,state:'deleted',comments:34},{number:33,state:'open'},null]){
    const net=network();
    const r=await snapshot({now:NOW,fetchImpl:(url,o)=>/issues\/33$/.test(url)?Promise.resolve(reply(JSON.stringify(v))):net.fetchImpl(url,o)});
    assert.equal(r.sources.github_issue_33.reason,'invalid_issue',JSON.stringify(v));
  }
  const r=await run(network({threads:{29:many(2000),33:[],34:[]}}));
  assert.equal(r.sources.github_issue_29.reason,'too_many_pages');
});
test('a failed request is not retried',async()=>{
  const net=network({over:{'/issues/33/comments':()=>reply('',{status:502})}});
  await run(net);
  assert.equal(net.calls.filter(c=>c.url.includes('/33/comments')).length,1);
});
test('an incomplete comment list is retried once, then unknown',async()=>{
  const net=network({totals:{33:35}});
  const r=await run(net);
  assert.equal(r.sources.github_issue_33.reason,'count_mismatch');
  assert.equal(net.calls.filter(c=>c.url.includes('/33/comments')).length,2);
});
test('a comment arriving mid-read heals on the retry',async()=>{
  let asked=0;
  const net=network();
  const fetchImpl=(url,o)=>/issues\/33$/.test(url)?Promise.resolve(reply({number:33,state:'open',comments:++asked===1?33:34})):net.fetchImpl(url,o);
  const r=await snapshot({fetchImpl,now:NOW});
  assert.equal(r.sources.github_issue_33.status,'verified');assert.equal(asked,2);
});
test('a closed issue is still read and shown as closed',async()=>{
  const r=await run(network({state:{34:'closed'}}));
  assert.equal(r.sources.github_issue_34.status,'verified');
  assert.equal(r.sources.github_issue_34.state,'closed');
});
test('only GET requests, no redirects, and the token goes to GitHub alone',async()=>{
  const net=network();
  const r=await run(net,{token:'tok_test'});
  for(const {url,options} of net.calls){
    assert.equal(options.method,'GET');assert.equal(options.redirect,'error');assert.ok(options.signal);
    const auth=options.headers.authorization;
    if(url.startsWith('https://api.github.com/repos/Lesterhau/humanity-loop/issues/')) assert.equal(auth,'Bearer tok_test');
    else {assert.equal(url,COUNTS_URL);assert.equal(auth,undefined);}
  }
  assert.doesNotMatch(JSON.stringify(r),/tok_test/);
  const anonymous=network();await run(anonymous);
  assert.ok(anonymous.calls.every(c=>c.options.headers.authorization===undefined));
});
test('a failure keeps only the time of the last good read, never old values',async()=>{
  const good=await run(network());
  const down=network({over:{'public_status':()=>reply('',{status:500})}});
  const first=await snapshot({...down,now:NOW+3600000,previous:good});
  assert.deepEqual(first.sources.pilot_counts,{status:'unknown',reason:'http_500',last_verified_at:good.checked_at});
  const second=await snapshot({...down,now:NOW+7200000,previous:first});
  assert.equal(second.sources.pilot_counts.last_verified_at,good.checked_at);
});
test('receipt round-trips; a missing or damaged one is ignored',async()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'intake-')), file=path.join(dir,'deep/intake.json');
  assert.equal(readPrevious(file),null);
  const r=await run(network());writeReceipt(r,file);
  assert.deepEqual(readPrevious(file),r);
  fs.writeFileSync(file,'{"sources":');assert.equal(readPrevious(file),null);
  const next=await run(network({over:{'public_status':()=>reply('',{status:500})}}),{previous:{sources:{pilot_counts:{last_verified_at:'<script>'}}}});
  assert.equal(next.sources.pilot_counts.last_verified_at,null);
  fs.rmSync(dir,{recursive:true});
});
// Runs the real command line with a stubbed network, as the workflow does.
function stubFile(dir,down){
  const stub=path.join(dir,'stub.js');
  fs.writeFileSync(stub,`const fs=require('node:fs');globalThis.fetch=async(url,o)=>{
    fs.appendFileSync(${JSON.stringify(path.join(dir,'calls.log'))},JSON.stringify([url,o.headers.authorization||null])+'\\n');
    const json=(v,status=200)=>new Response(JSON.stringify(v),{status});
    if(url.includes('public_status')) return ${down}?json({},503):json({...${JSON.stringify(COUNTS)},checked_at:new Date().toISOString()});
    return json(url.includes('/comments')?[]:{number:Number(url.split('/').pop()),state:'open',comments:0});};`);
  return stub;
}
function cli(dir,{down=false,args=[],env={}}={}){
  return spawnSync(process.execPath,['-r',stubFile(dir,down),path.join(__dirname,'intake_snapshot.js'),...args],{encoding:'utf8',cwd:dir,
    env:{PATH:process.env.PATH,...env}});
}
test('command line: saves, reports failure by exit code, and keeps the last good time',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'intake-cli-')), file=path.join(dir,'runtime/intake/latest.json');
  const printed=cli(dir);
  assert.equal(printed.status,0,printed.stderr);assert.equal(JSON.parse(printed.stdout).complete,true);
  assert.deepEqual(fs.readdirSync(dir).sort(),['calls.log','stub.js'],'printing must not write a receipt');
  const good=cli(dir,{args:[file],env:{GITHUB_TOKEN:'tok_cli',GITHUB_EVENT_NAME:'schedule',GITHUB_RUN_ID:'7',GITHUB_SERVER_URL:'https://github.com',GITHUB_REPOSITORY:'o/r'}});
  assert.equal(good.status,0,good.stderr);
  const first=readPrevious(file);
  assert.equal(first.complete,true);assert.equal(first.trigger,'schedule');assert.equal(first.run_url,'https://github.com/o/r/actions/runs/7');
  const calls=fs.readFileSync(path.join(dir,'calls.log'),'utf8').trim().split('\n').map(JSON.parse);
  assert.ok(calls.some(([,auth])=>auth==='Bearer tok_cli'));
  assert.ok(calls.every(([url,auth])=>!auth||url.startsWith('https://api.github.com/')));
  const bad=cli(dir,{down:true,args:[file]});
  assert.equal(bad.status,1);assert.match(bad.stdout,/::warning::Intake source pilot_counts is UNKNOWN \(http_503\)/);
  assert.deepEqual(readPrevious(file).sources.pilot_counts,{status:'unknown',reason:'http_503',last_verified_at:first.checked_at});
  fs.rmSync(dir,{recursive:true});
});
test('a server that never answers is cut off after 8 seconds and reported as a timeout',async t=>{
  const server=require('node:http').createServer(()=>{}).listen(0);
  await new Promise(done=>server.once('listening',done));
  const real=AbortSignal.timeout, limits=new Set();
  t.after(()=>{AbortSignal.timeout=real;server.closeAllConnections();server.close();});
  AbortSignal.timeout=ms=>{limits.add(ms);return real.call(AbortSignal,100);}; // Shortened only so the test is quick.
  const slow=(url,o)=>url===COUNTS_URL?fetch('http://127.0.0.1:'+server.address().port,o):network().fetchImpl(url,o);
  const r=await snapshot({fetchImpl:slow,now:NOW});
  assert.equal(r.sources.pilot_counts.reason,'timeout');assert.deepEqual([...limits],[8000]);
});
test('pages and retries share one overall limit; what was read in time is kept',async()=>{
  const net=network();let pages=0;
  // Every page is full and quick, so only the overall limit can end this read.
  const endless=async(url,o)=>{
    if(!url.includes('/issues/33/comments')) return net.fetchImpl(url,o);
    pages++;await new Promise(done=>setTimeout(done,40));return reply(many(100,pages*1000));
  };
  const r=await snapshot({fetchImpl:endless,now:NOW,totalMs:200});
  assert.equal(r.sources.github_issue_33.reason,'timeout');assert.ok(pages>1&&pages<10,String(pages));
  assert.equal(r.verified_sources,3);
});
test('a hanging request is cut off by whatever overall time is left',async t=>{
  const real=AbortSignal.timeout, limits=[];
  t.after(()=>{AbortSignal.timeout=real;});
  AbortSignal.timeout=ms=>{limits.push(ms);return real.call(AbortSignal,ms);};
  await snapshot({...network(),now:NOW,totalMs:500});
  assert.ok(limits.length>0&&limits.every(ms=>ms>0&&ms<=500));
});
const WORKFLOW=fs.readFileSync(path.join(__dirname,'../.github/workflows/ops-sentinel.yml'),'utf8');
const STEP=WORKFLOW.split(/\n      - name: /).find(s=>s.startsWith('Deterministic intake receipt'));
test('the workflow step saves good and failed reads to main and leaves the main checkout alone',()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'intake-step-')), work=path.join(dir,'work');
  const env={PATH:process.env.PATH,HOME:dir,GIT_CONFIG_NOSYSTEM:'1'};
  const git=(...args)=>{const r=spawnSync('git',args,{cwd:fs.existsSync(work)?work:dir,env,encoding:'utf8'});assert.equal(r.status,0,r.stderr);return r.stdout;};
  git('init','-q','--bare','-b','main','remote.git');git('init','-q','-b','main','work');
  fs.mkdirSync(path.join(work,'scripts'));
  for(const f of ['intake_snapshot.js','contributor_intake_sla.js']) fs.copyFileSync(path.join(__dirname,f),path.join(work,'scripts',f));
  fs.writeFileSync(path.join(work,'watchdog.json'),'old');
  git('remote','add','origin',path.join(dir,'remote.git'));git('add','.');
  git('-c','user.name=t','-c','user.email=t@example.org','commit','-qm','start');git('push','-q','origin','main');
  fs.writeFileSync(path.join(work,'watchdog.json'),'changed by an earlier step');
  const script=STEP.slice(STEP.indexOf('run: |')+6).split('\n').map(line=>line.slice(10)).join('\n');
  const step=down=>{
    const temp=fs.mkdtempSync(path.join(dir,'runner-'));
    const r=spawnSync('bash',['-e','-c',script],{cwd:work,encoding:'utf8',env:{...env,RUNNER_TEMP:temp,NODE_OPTIONS:'-r '+stubFile(dir,down)}});
    git('fetch','-q','origin','main');
    return [r.status,JSON.parse(git('show','FETCH_HEAD:runtime/intake/latest.json'))];
  };
  const [ok,good]=step(false);
  assert.equal(ok,0);assert.equal(good.complete,true);
  const [failed,bad]=step(true);
  assert.equal(failed,1);assert.equal(bad.complete,false);
  assert.deepEqual(bad.sources.pilot_counts,{status:'unknown',reason:'http_503',last_verified_at:good.checked_at});
  assert.equal(git('status','--porcelain').trim(),'M watchdog.json');
  assert.equal(git('rev-list','--count','FETCH_HEAD').trim(),'3');
  assert.equal(git('log','-1','--format=%an','FETCH_HEAD').trim(),'github-actions[bot]');
  fs.rmSync(dir,{recursive:true,force:true});
});
test('the active watchdog adds no schedule, permission or secret, and guards the push to main',()=>{
  const [y,future]=WORKFLOW.split('  receipt-only:\n'), step=STEP;
  assert.deepEqual(WORKFLOW.match(/cron:.*/g),["cron: '41 * * * *'"]);
  assert.match(y,/permissions:\n  contents: write\n  issues: write\n\n/);
  assert.deepEqual([...new Set(y.match(/secrets\.[A-Z_]+/g))],['secrets.GITHUB_TOKEN']);
  // The new review-only job is hard-disabled; even if a later reviewed
  // revision enables it, alert continuity has a second fatal pre-token HOLD.
  assert.match(future,/^    if: false && \(github\.event_name == 'workflow_dispatch' \|\| github\.event_name == 'schedule'\)/m);
  assert.match(future,/permissions:\n      contents: read\n      issues: read/);
  const hold=future.indexOf('HOLD before remote promotion'), mint=future.indexOf('id: app_token');
  assert.ok(hold>=0&&mint>hold);
  assert.match(future.slice(hold,mint),/exit 1/);
  assert.doesNotMatch(future.slice(hold,mint),/continue-on-error: true/);
  assert.deepEqual([...new Set(future.slice(0,mint).match(/secrets\.[A-Z_]+/g))],['secrets.GITHUB_TOKEN']);
  assert.deepEqual([...new Set(future.match(/secrets\.[A-Z_]+/g))],['secrets.GITHUB_TOKEN','secrets.HL_SENTINEL_APP_PRIVATE_KEY']);
  assert.match(step,/if: \$\{\{ !cancelled\(\) && github\.ref == 'refs\/heads\/main' \}\}/);
  assert.match(step,/continue-on-error: true\n        timeout-minutes: 2\n/);
  assert.ok(y.indexOf('Deterministic intake receipt')>y.indexOf('- name: Persist daily or changed-state watchdog report'),
    'the watchdog report must be saved before this step can spend any of the job time');
  assert.ok(TOTAL_MS+30000<=120000,'reading must leave time to save within the 2-minute step limit');
  assert.match(step,/node scripts\/intake_snapshot\.js "\$tree\/runtime\/intake\/latest\.json"/);
});
