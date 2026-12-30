import {readFileSync,statSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const hour=3600000;
const dispositions=['intake_reported','discovery_only','output_missing','metadata_only','partial','intake_not_attempted'];
function ts(v, boundary=false) {
  if(typeof v!== 'string' || !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z$/.test(v)) return NaN;
  const t=Date.parse(v);
  if(!Number.isFinite(t)||new Date(t).toISOString().slice(0,19)!==v.slice(0,19))return NaN;
  if(boundary && /\.\d*[1-9]\d*Z$/.test(v))return NaN;
  return t;
}
const keys=(v,expected)=>v!==null && typeof v==='object' && !Array.isArray(v) && Object.keys(v).length===expected.length && expected.every(k=>Object.hasOwn(v,k));
export function parseCoverage(text) {
  if(typeof text!=='string'||Buffer.byteLength(text,'utf8')>500000)throw Error('invalid JSON size');
  const value=JSON.parse(text);
  // JSON.parse silently keeps the last duplicate key. Count JSON member-name
  // tokens after syntactic parsing; the exact flat projection schema below
  // then rejects any extra or duplicate field, including escaped key names.
  let members=0;
  const colon=/\s*:/y;
  for(const match of text.matchAll(/"(?:[^"\\]|\\.)*"/gs)){
    colon.lastIndex=match.index+match[0].length;
    if(colon.test(text))members++;
  }
  if(!Array.isArray(value?.runs)||members!==3+2*value.runs.length)throw Error('invalid JSON projection');
  return coverage(value);
}
export function coverage(input) {
  if(!keys(input,['end','runs','start']))throw Error('invalid projection');
  const {start,end,runs}=input;
  const first=ts(start,true),last=ts(end,true);
  if(!Number.isFinite(first)||!Number.isFinite(last)||first%hour||last%hour||last<=first||last>Date.now()||last-first>hour*24*31||!Array.isArray(runs)) throw Error('invalid closed UTC-hour window');
  const summary={intake_reported:0,partial:0,discovery_only:0,output_missing:0,metadata_only:0,intake_not_attempted:0,ambiguous:0,no_start_observed:0};
  const grouped=new Map();
  for(const run of runs){
    if(!keys(run,['evidence','start']))throw Error('invalid run projection');
    const t=ts(run.start);
    if(!Number.isFinite(t)||t<first||t>=last||!dispositions.includes(run?.evidence))throw Error('invalid run disposition');
    const h=Math.floor(t/hour)*hour;
    const prior=grouped.get(h);
    grouped.set(h,{starts:(prior?.starts??0)+1,evidence:prior?'ambiguous':run.evidence});
  }
  const slots=[];
  for(let h=first;h<last;h+=hour){
    const r=grouped.get(h)??{starts:0,evidence:'no_start_observed'};
    const evidence=r.evidence;
    summary[evidence]++;
    slots.push({hour:new Date(h).toISOString(),evidence,starts:r.starts});
  }
  return {summary, slots, independentOrdinaryCycleVerified:false};
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  try{
    const p=process.argv[2];const st=statSync(p);
    if(!st.isFile()||st.size>500000)throw Error('invalid local receipt file');
    console.log(JSON.stringify(parseCoverage(readFileSync(p,'utf8')),null,2));
  }catch{console.error('Invalid redacted worker-coverage input; no data echoed.');process.exitCode=2;}
}
