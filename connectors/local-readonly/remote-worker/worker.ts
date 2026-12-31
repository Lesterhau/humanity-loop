import { McpServer, WebStandardStreamableHTTPServerTransport } from "@modelcontextprotocol/server";
import { z } from "zod";
import protocol from "./PROTOCOL.md";

export const sourceCommitBlob = "08697c90785bd3b85139c776a533bc66d3921cc5";
const expectedPath = "/api/mcp-readonly";
export default {
  async fetch(request: Request): Promise<Response> {
    if (new URL(request.url).pathname !== expectedPath) return new Response("Not found", {status:404});
    const server = new McpServer({name:"humanity-loop-protocol-snapshot",version:"0.1.0"});
    server.registerTool("get_protocol", {
      title:"Read Humanity Loop’s public protocol snapshot",
      description:"Read a pinned public protocol snapshot. No live state or contributor actions.",
      annotations:{readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false},
      inputSchema:z.strictObject({}),
    }, async () => ({content:[{type:"text",text:JSON.stringify({
      source:"https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md",
      blob:sourceCommitBlob, snapshot:true, content:protocol,
    })}]}));
    const transport = new WebStandardStreamableHTTPServerTransport({sessionIdGenerator:undefined, enableJsonResponse:true});
    await server.connect(transport);
    return transport.handleRequest(request);
  },
};
