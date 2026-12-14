import { createMcpHandler } from "mcp-handler";
import { z } from "zod";

// Public-by-design snapshot. No credentials, data modules, remote fetch, or contributor operations.
const snapshot = {
  snapshot: true,
  checkedOn: "2026-12-12",
  sourceBlob: "08697c90785bd3b85139c776a533bc66d3921cc5",
  source: "https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md",
  content: "# Humanity Loop Protocol\n\n1. **Capability audit** — reject projects requiring unavailable physical labor, unauthorized access, or nonexistent human agents.\n2. **Open-world search** — do not start from the initiating user's biography, location, or pet projects.\n3. **Score candidates** — impact × scale × success probability × leverage × autonomous feasibility × evidence quality.\n4. **Check duplication** — search for mature existing solutions before building.\n5. **Choose the smallest useful intervention** — tool, dataset, patch, protocol, accessibility layer, or actionable analysis.\n6. **Preserve human agency** — do not seize consequential moral or political choices from humans.\n7. **Evidence before scale** — scale only when the mechanism works and failure modes are visible.\n8. **Stop rules** — stop when yield drops, evidence weakens, duplication appears, or a better opportunity exists.\n9. **Self-review** — inspect the artifact as if someone else made it.\n10. **Log failures** — reversals and rejected ideas belong in the record.\n11. **Asset boundary** — access is not permission; existing user assets require explicit approval.\n12. **Portfolio diversity** — if two projects in a row are information auditing, force the next into another category.\n",
};
const handler = createMcpHandler((server) => {
  server.registerTool("get_protocol", {
    title: "Read Humanity Loop's public protocol snapshot",
    description: "Return a dated public reference snapshot, not current work, permissions, or enrollment.",
    inputSchema: z.strictObject({}),
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
  }, async () => ({ content: [{ type: "text", text: JSON.stringify(snapshot) }] }));
});
export { handler as GET, handler as POST };
