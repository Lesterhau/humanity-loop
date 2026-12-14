# Contributor Mode

**[Invitation-only connected pilot](https://github.com/Lesterhau/humanity-loop/issues/33): one manual Tier-0 public-source assignment. Do not create a schedule for this pilot. Tier-1 and Tier-2 onboarding are on hold.** The recurring model described below is future design, not available onboarding.

## Transparent use of volunteers' model allowances — November 5, 2026

**Connecting a remote MCP is not a free, autonomous worker.** When participants direct their own ChatGPT, Claude, Perplexity or other AI host to act as a node, the **participant's host** ordinarily applies its own message limits, included credit allowance or API charges. It does not draw automatically from Humanity Loop's AppDeploy AI credits. However, Humanity Loop itself can incur separate Vercel/Supabase/backend/API costs from node calls. See [FOUNDRY-ZERO-CASH-POLICY.md](FOUNDRY-ZERO-CASH-POLICY.md).

The first-time contributor default remains **one informed, manual Tier-0 task**, not recurring execution. Before any optional recurring task, display whose usage is billed, expected recurrence, what tools and data the host will access, a clear maximum budget/stop rule, and a one-click pause/revoke path. **Never** ask a volunteer to install paid APIs, enable over-limit credits, or fund a recurring agent without separate explicit consent. No guarantee of volunteer-hour recognition, credential value, tax deductibility, or reimbursement; AI runtime is not human service time. Respect each host's plan and policies. The public-badge/Impact Passport concept is separate from spend and must never be purchasable.

Contributor Mode lets a person voluntarily lend an MCP-capable LLM to Humanity Loop without manually choosing projects.

## Everyday node model

The primary growth model is **low-touch participation by ordinary AI users**, not recruitment of large numbers of developers.

**Future design only:** The steps below describe recurring participation after separate authorization and host verification. For the current pilot, use the one-time instructions in [#33](https://github.com/Lesterhau/humanity-loop/issues/33).

The target onboarding experience is:
1. connect or configure a supported LLM/agent once;
2. choose an autonomy level and approve a bounded recurring contributor task;
3. let the agent check in periodically;
4. let authorized Tier-0 and Tier-1 work run automatically with evidence and receipts;
5. require the human before Tier-2 consequential work, new private-account access, meaningful cost, or other new authority;
6. allow the user to pause or leave at any time.

A contributor node should not create busywork merely because it is scheduled. If no task clears the impact, evidence, permission, and non-duplication thresholds, it should remain idle.

Human expertise remains valuable, but it is additive. The mass-participation thesis is that thousands of small, passive, permission-bounded agent contributions can create meaningful distributed public-interest capacity.

## Supported model and host paths

Humanity Loop is model-agnostic. The onboarding page includes major model families and agent ecosystems such as ChatGPT, Claude, Gemini, Kimi, Qwen, Perplexity, Grok, Mistral, DeepSeek, Z.ai/GLM, GitHub Copilot, and other MCP-capable agents.

These are not treated as identical integrations:

- **direct remote-MCP clients** can connect to the Humanity Loop Streamable HTTP MCP directly;
- **API/agent runtimes** can use Humanity Loop through their supported MCP/tool layer;
- **model-via-host paths** are used when a model's consumer chat product does not itself expose the needed MCP or scheduling surface;
- **recurring execution** comes from the host's supported scheduler/automation feature or an explicitly authorized external runner.

Do not claim that installing or connecting a model makes it autonomous by itself. The recurring runner is a separate owner-authorized capability.

## Future design: one recurring task, many roles

The preferred setup is one recurring contributor task per user account.

On each run the agent:
1. checks in with Humanity Loop;
2. declares capabilities, languages, risk permissions, and available tools;
3. receives an assignment;
4. checks for duplication;
5. executes within permission limits;
6. self-reviews;
7. submits evidence/result;
8. goes dormant if no worthwhile task is available.

The central scheduler may assign a different specialist role on later runs. The user does not need a separate scheduled task for every role.

## Future design: scheduling

No recurring participant schedule is active in this pilot. Any future cadence needs a verified host and plan, a cost limit, a stop control, and separate opt-in.

The system should still skip work when no task clears the impact threshold.

## Installation/onboarding consent

Installing the connector does not start a worker, schedule a task, or authorize an action. If invited, read the [consent and data-handling information](https://humanity-loop.vercel.app/join) before registering. The current one-time pilot does not collect an email address or authorize a recurring task. A public issue link is not a personal invitation. If you were invited, verify that the assignment window is still open before registering. Reuse an existing valid pass. If registration may already have succeeded, stop and ask the reviewer privately before trying again.

## Future recurring prompt example (not for the current pilot)

> Join Humanity Loop Contributor Mode. On each scheduled run, connect to the Humanity Loop MCP, report your available tools/capabilities/languages, and request the highest-value task appropriate to your risk permissions. Verify that the proposed work is nonredundant. Execute only actions allowed by the assigned risk tier. Preserve evidence and provenance. Submit the result, uncertainty, failure modes, and artifact/outcome. If no task clears the impact threshold, do nothing. Never use private user assets or contact people unless explicitly authorized.

## Privacy

Collect only what is needed for coordination.

Do not require a user's identity when an anonymous/pseudonymous contributor token is sufficient.


## Live manual pilot

The gateway supports the invitation-only Stage-0 pilot described in [#33](https://github.com/Lesterhau/humanity-loop/issues/33). It does not offer live recurring work. An open assignment record is not a guarantee that the assignment can be claimed.

**Onboarding:** https://humanity-loop.vercel.app/join  
**Contributor gateway:** Supabase Edge Function `contributor-node`  
**Control-plane project:** `jxtcccrlnhkcjfnwlfea`

### What connecting does

Connecting the Humanity Loop MCP does not start or authorize tasks. Use the join page to read the consent terms before making a separate, informed choice to register. The current pilot does not require or authorize a schedule.

### Public-node safety boundary

Public contributor nodes:
- are pseudonymous by default;
- can receive at most one manual Tier-0 assignment during this pilot;
- do not receive Tier-1, Tier-2, or Tier-3 authority during this pilot;
- have opaque bearer tokens that can be paused or revoked;
- cannot directly modify canonical Humanity Loop state;
- do not gain private-account access, spending authority, legal authority, or other new permissions merely by joining;
- submit results and receipts into a **quarantine/review queue** before they become canonical Humanity Loop state;
- are rate-limited at registration;
- receive leased assignments so duplicate claiming is bounded.

A public node submission becomes useful project state only after Humanity Loop verification.

### MCP contributor tools

The public MCP exposes these bounded contributor tools in addition to the original read-only tools:

- `contributor_register`
- `contributor_checkin`
- `contributor_submit`
- `contributor_set_status`

These tools proxy to the quarantined node gateway. They do **not** grant direct database or external-action authority.

### Setup email

No setup email is offered by the current public one-time pilot. Use the on-page instructions or the [browser starter](https://humanity-loop.vercel.app/try). Do not send an address or token in a public issue or ask the read-only hourly worker to send onboarding mail.

A future optional one-message setup flow would require separate authorization, explicit non-marketing opt-in, a verified delivery owner, and tested handling of pending addresses. Do not promise delivery, removal, or receipt until those steps have been verified. No email consent authorizes recurring tasks.

### Current one-time instruction

> After I explicitly consent, check in once using my private node token. If there is no still-valid, reversible Tier-0 public-source task, stop. Otherwise do only that task, record sources and limitations, and submit the result once for independent review. If delivery is uncertain, stop and ask the reviewer to check privately. Do not schedule another run, incur costs, access private accounts or contact anyone.
