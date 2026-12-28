import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {Client} from '@modelcontextprotocol/client';
import {StdioClientTransport} from '@modelcontextprotocol/client/stdio';
const target=fileURLToPath(new URL('./server.mjs',import.meta.url));
const client = new Client({name:'hl-local-smoke',version:'1.0.0'},{versionNegotiation:{mode:'auto'}});
try {
  await client.connect(new StdioClientTransport({command:process.execPath,args:[target]}));
  const {tools}=await client.listTools();
  assert.deepEqual(tools.map(t=>t.name),['get_protocol']);
  assert.equal(tools[0].annotations.readOnlyHint,true);
  const result=await client.callTool({name:'get_protocol',arguments:{}});
  assert.equal(JSON.parse(result.content[0].text).content,readFileSync(new URL('./PROTOCOL.md',import.meta.url),'utf8'));
  for (const input of [{name:'get_protocol',arguments:{unexpected:true}},{name:'contributor_register',arguments:{}}]) {
    await assert.rejects(async()=>{
      const r=await client.callTool(input);
      if(r.isError)throw Error('Tool rejected');
    }, /rejected|unknown|not found|invalid|unrecognized|registered/i);
  }
  console.log('PASS: real stdio process, one tool, exact public bytes, invalid arguments and unregistered tool rejected.');
} finally {await client.close();}
