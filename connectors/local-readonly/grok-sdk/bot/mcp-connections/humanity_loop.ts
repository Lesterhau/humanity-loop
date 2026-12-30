import { fileURLToPath } from 'node:url';
import { defineConnection } from '@grok/agent-sdk/connections';

export default defineConnection({
  command: process.execPath,
  args: [fileURLToPath(new URL('../../../server.mjs', import.meta.url))],
  advertiseTools: true,
  tools: ['get_protocol'],
  effects: 'read'
});
