import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Client, StreamableHTTPClientTransport} from '@modelcontextprotocol/client';
import worker from './worker.mjs';
const base='https://worker.invalid';
let events=0;
const original=globalThis.fetch;
globalThis.fetch=()=>{throw Error('No outbound calls permitted in this rehearsal');};
const client=new Client({name:'portable-public-protocol-test',version:'1.0.0'},{versionNegotiation:{mode:'auto'}});
const localFetch=async(input,init)=>{events++; const r=new Request(input,init); assert.equal(new URL(r.url).origin,base);return worker.fetch(r)};
try{
  await client.connect(new StreamableHTTPClientTransport(new URL(base+'/api/mcp-readonly'),{fetch:localFetch}));
  const {tools}=await client.listTools();
  assert.deepEqual(tools.map(t=>t.name),['get_protocol']);
  assert.equal(tools[0].annotations.readOnlyHint,true);
  const res=await client.callTool({name:'get_protocol',arguments:{}});
  assert.ok(!res.isError);
  const data=JSON.parse(res.content[0].text);
  assert.equal(data.snapshot,true);
  assert.equal(data.source,'https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md');
  assert.equal(data.blob,'08697c90785bd3b85139c776a533bc66d3921cc5');
  assert.equal(data.content,readFileSync('PROTOCOL.md','utf8'));
  let extraDenied=false;try{extraDenied=(await client.callTool({name:'get_protocol',arguments:{unexpected:true}})).isError===true}catch(e){extraDenied=/invalid|argument|unrecognized|unexpected/i.test(String(e))}
  assert.ok(extraDenied,'Unexpected arguments must be refused');
  for(const name of ['contributor_register','contributor_checkin','contributor_submit','contributor_set_status']){
    let denied=false;try{denied=(await client.callTool({name,arguments:{}})).isError===true}catch(e){denied=/not found|unknown|not registered/i.test(String(e))}
    assert.ok(denied,name);
  }
  const missing=await worker.fetch(new Request(base+'/api/mcp',{method:'POST'}));
  assert.equal(missing.status,404);
  assert.ok(events>=4);
  console.log('Official SDK connection, exact single-tool discovery, exact public snapshot read, four unavailable writes, and no canonical route passed.');
} finally {await client.close();globalThis.fetch=original;}
