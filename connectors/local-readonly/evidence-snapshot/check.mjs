import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {Client} from '@modelcontextprotocol/client';
import {StdioClientTransport} from '@modelcontextprotocol/client/stdio';
const c=new Client({name:'evidence-local-check',version:'1.0.0'},{versionNegotiation:{mode:'auto'}});
try {
 await c.connect(new StdioClientTransport({command:process.execPath,args:[fileURLToPath(new URL('./server.mjs',import.meta.url))]}));
 const {tools}=await c.listTools();assert.deepEqual(tools.map(t=>t.name),['find_verified_outcomes']);
 const ask=async(args)=>{const r=await c.callTool({name:'find_verified_outcomes',arguments:args});if(r.isError)throw Error('invalid input');return JSON.parse(r.content[0].text);};
 const all=await ask({});assert.equal(all.records.length,4);assert.equal(all.snapshot,true);
 assert.equal(all.ledger,'https://github.com/Lesterhau/humanity-loop/blob/ccf75dcf79825c2b47d329bbafee9e5ef864df60/WIN-LEDGER.md');assert.equal(all.ledgerBlob,'d30aa1f08d4d0925075ae29e34ed51ea6db0525b');
 const cms=await ask({attribution:'agency_acknowledged_contribution'});assert.deepEqual(cms.records.map(r=>r.winId),['WIN-003']);
 const irs=await ask({winId:'WIN-004'});assert.equal(irs.records.length,1);assert.equal(irs.records[0].attribution,'report_preceded_verified_change');
 const mismatch=await ask({winId:'WIN-004',attribution:'agency_acknowledged_contribution'});assert.deepEqual(mismatch.records,[]);
 const unpublished=await ask({winId:'WIN-005'});assert.deepEqual(unpublished.records,[]);
 await assert.rejects(ask({url:'https://example.com'}),/invalid|unrecognized/i);
 console.log('PASS: live local MCP tool, 4 vetted records, exact attribution, combined filters, unpublished result excluded, no arbitrary URL input.');
} finally {await c.close();}
