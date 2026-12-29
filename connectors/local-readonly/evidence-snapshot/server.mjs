import {readFileSync} from 'node:fs';
import {McpServer} from '@modelcontextprotocol/server';
import {StdioServerTransport} from '@modelcontextprotocol/server/stdio';
import {z} from 'zod';
const {ledgerBlob,snapshotCheckedOn,rows}=JSON.parse(readFileSync(new URL('./outcomes.json',import.meta.url),'utf8'));
const attributions = ['agency_confirmed_correction','agency_acknowledged_contribution','report_preceded_verified_change'];
const server=new McpServer({name:'humanity-loop-evidence-snapshot',version:'0.1.0'});
server.registerTool('find_verified_outcomes',{
  title:'Find public Humanity Loop outcome evidence',
  description:'Filter a dated curated ledger snapshot by exact win ID or evidence attribution. The listed agency implemented the correction. No measured reach or sole causation is implied.',
  inputSchema:z.strictObject({winId:z.string().regex(/^WIN-\d{3}$/).optional(),attribution:z.enum(attributions).optional()}),
  annotations:{readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false}
},async ({winId,attribution})=>({content:[{type:'text',text:JSON.stringify({
  snapshot:true,ledgerBlob,snapshotCheckedOn,
  ledger:'https://github.com/Lesterhau/humanity-loop/blob/ccf75dcf79825c2b47d329bbafee9e5ef864df60/WIN-LEDGER.md',
  records:rows.filter(r=>(!winId||r.winId===winId)&&(!attribution||r.attribution===attribution))
})}]}));
await server.connect(new StdioServerTransport());
