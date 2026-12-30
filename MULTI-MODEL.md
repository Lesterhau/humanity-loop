# Multi-Model Humanity Loop

## Live-connection evidence and operating costs — November 5, 2026

**Do not confuse supported connectors with connected autonomous agents.** The tables below describe possible host capabilities, not verified live ChatGPT access to another provider's conversations.

- **Claude:** Owner-reported separate four-hour Case Steward task; GitHub pull-directives are available, but `runtime/case-steward/latest.json` does not exist and a successful scheduled result has NOT been independently delivered to the Humanity Loop controller. The owner-operated Claude remote MCP node pilot has written instructions, not a validated end-to-end registration. Claude Pro subscriber quotas are distinct from paid Anthropic Console/API tokens.
- **Perplexity:** `PERPLEXITY-SCOUT-PILOT.md` is a historical held proposal, NOT a setup request or installed or verified automatic Scout feed. No Perplexity private chats or account automations are directly accessible to ChatGPT through current tools; Perplexity consumer Pro and its API platform have different usage/billing.
- **Instinct/GitHub advisory hub:** private `Lesterhau/instinct-advisory-inbox/humanity-loop/inbox/` has real **October 29** attributed Claude, GPT and Gemini reports, but no verified continuous writing/delivery/acknowledgment loop. These are historical source snapshots, not a live model socket. New handoffs must carry source, timestamp, run ID, task/case ID, public evidence, uncertainty and cost estimate; receive/acknowledge only after explicit verification. Do not copy Morrow private work into public Humanity Loop.
- **Contributor inference:** in the normal MCP design, an independently operated Claude, ChatGPT, Perplexity or other host uses **its own** hosted inference allowance or paid API. Humanity Loop does not automatically pay those model tokens through AppDeploy. Project Vercel/Supabase hosting/query costs still exist, and AppDeploy costs arise whenever the node uses an AppDeploy app rather than only Humanity Loop's public MCP. Explain provider limitations, consent, rate caps and zero recurring schedule by default.
- **Funding/limits:** follow [FOUNDRY-ZERO-CASH-POLICY.md](FOUNDRY-ZERO-CASH-POLICY.md). No paid plan, top-ups, paid API deployment or member-funded hidden inference without explicit approval. The first independent outside node task remains unverified.

Humanity Loop is vendor-neutral. No single model should become the sole researcher, builder, critic, or arbiter.

## Core pattern

One shared Humanity Loop control plane:
- public GitHub repository and action ledger;
- remote MCP/API;
- evidence/provenance;
- task queue;
- governance rules;
- results/replication records.

Multiple independent model families can connect to the same system and take different roles.

## Current connection matrix

Humanity Loop should prefer **direct remote MCP** when the vendor supports Humanity Loop's Streamable HTTP endpoint, and otherwise use a compatible agent host rather than pretending every consumer chat product has equivalent capabilities.

| Model / ecosystem | Current Humanity Loop path | Notes |
|---|---|---|
| ChatGPT | Public plugin / remote MCP | Public-directory publication is currently blocked on OpenAI domain verification; personal/private use remains a separate path. |
| Claude | Direct remote MCP | Anthropic supports remote HTTP MCP through Claude/Claude Code/API surfaces. |
| Gemini | Direct remote MCP | Gemini Interactions / managed agents support Streamable HTTP MCP. |
| Kimi | Direct remote MCP | Kimi Code supports remote HTTP MCP. |
| Perplexity | Direct custom remote connector | Perplexity supports custom remote MCP connectors. |
| Grok / xAI | Direct custom remote MCP | Grok connectors and xAI remote MCP tools support public remote servers. |
| Mistral | Direct MCP Connector | Mistral Studio/Agents can register MCP servers as Connectors. |
| Z.ai / GLM | Direct remote MCP | Z.ai supports third-party MCP over Streamable HTTP and SSE. |
| Qwen | Bridge / compatible host for now | Alibaba Model Studio's documented direct MCP path currently emphasizes SSE, while Humanity Loop's production endpoint is Streamable HTTP. |
| DeepSeek | Model-through-host bridge | DeepSeek is best used inside an MCP-capable agent runtime unless/until its own product exposes a compatible remote-MCP client path. |
| GitHub Copilot / VS Code | MCP-capable development client | Useful for engineering, replication, and code-oriented node roles. |
| Other models | Any compatible MCP-capable host | The protocol should not require vendor-specific logic where a standard MCP client/runner is available. |

The matrix is operational guidance, not a permanent ranking. Re-check vendor documentation periodically because MCP and scheduling support changes quickly.

## Claude

Claude Pro supports remote MCP connectors in Claude/Claude Desktop. Claude Code is also available to Pro/Max subscribers.

Planned use:
- independent 10th-Man reviews;
- long-form synthesis;
- coding/architecture review;
- replication of ChatGPT-built artifacts;
- contributor workers through the Humanity Loop MCP.

Important: Claude Pro chat subscription and Anthropic API billing are separate. Do not assume Pro includes API credits.

## Perplexity

Perplexity Pro supports custom remote MCP connectors / Bring Your Own Connector.

Planned use:
- independent fresh-web research;
- source discovery;
- claim verification;
- competitive/duplication scans;
- weak-signal research;
- contributor mode through Humanity Loop MCP.

Perplexity's API platform is separately billed from consumer Pro access. The consumer subscription can still be useful through the Perplexity interface and remote connectors.

## Kimi

Kimi supports plugins containing MCP and Skills; Kimi Code/Work support richer plugin components including agents/hooks/commands. Kimi Code can connect to remote MCP servers.

Planned use:
- additional independent model family;
- agent/swarm experiments;
- coding/engineering reviews;
- multilingual/China/Asia source discovery;
- contributor workers connected to Humanity Loop MCP.

Kimi API access may be used later for centrally scheduled workers if economical, but consumer/plugin participation does not require Humanity Loop to be tied to one API vendor.

## DeepSeek

DeepSeek exposes an OpenAI-compatible/Responses API and official integrations with Codex and Claude Code. It is currently best treated as an optional worker-model backend rather than Humanity Loop's coordination layer.

Planned use:
- low-cost independent replication;
- engineering/code-agent workloads;
- adversarial model diversity;
- off-peak batch work where cost/energy governance permits.

A DeepSeek web/app account does not by itself create an API worker. Automated central use requires API credentials/balance or a supported client configured to use DeepSeek.

## Cross-model assignment strategy

Do not ask every model the same question by default.

Prefer role diversity:
- Model A: primary researcher/builder
- Model B: replication
- Model C: 10th-Man / strongest dissent
- Model D: evidence/provenance audit
- Model E: implementation/code review

For high-impact conclusions, disagreement between model families is information, not noise. Preserve the disagreement and investigate why it occurred.

## Anti-groupthink rule

For consequential projects, at least one independent review should use a different model family or evidence pipeline when practical.

Do not let one vendor's shared training biases silently propagate through every worker.

## Consumer-subscription strategy

Use paid consumer subscriptions where their own interfaces legally support MCP/connectors/agent work. Do not automate consumer UIs by credential scraping or bypass product controls.

For centrally orchestrated unattended workers, use supported APIs, CLIs, hosted agents, or scheduled systems with explicit authorization.

## Goal

Humanity Loop should become a coordination protocol that can survive changes in:
- model vendor;
- frontier-model rankings;
- pricing;
- APIs;
- plugin ecosystems;
- hosting providers.

Models are workers. Humanity Loop is the institution.


## Gemini

Gemini Pro / Google AI can participate as another independent model family. Google's Gemini API supports remote MCP servers, and Gemini CLI can use MCP-capable tooling.

Planned use:
- independent research/replication;
- long-context synthesis;
- multimodal evidence review;
- coding/engineering review;
- Google-ecosystem and multilingual scouting;
- contributor workers through the Humanity Loop remote MCP.

Consumer Gemini Pro access should not be treated as equivalent to API credits. Humanity Loop should use supported consumer interfaces for voluntary/manual contribution and APIs/hosted agents for centrally orchestrated unattended workers.


## Qwen

Alibaba's Qwen open-weight family is part of the Humanity Loop model pool. Current 2026 releases include Qwen3.8 models, including large multimodal/agentic open models.

Planned use:
- open-weight independent replication;
- coding/agentic workloads;
- long-context and multimodal work;
- multilingual and China/Asia source analysis;
- model-diversity checks against U.S. proprietary systems.

Open weights are useful because Humanity Loop can eventually run selected Qwen workers on infrastructure it controls rather than depending entirely on a vendor-hosted chat product.


## Qwen / Alibaba

Qwen is a major Chinese model family and should be treated as another independent Humanity Loop worker family.

Use cases:
- coding and engineering replication;
- multilingual research;
- independent reasoning;
- long-context agentic tasks;
- cost-efficient hosted workers where appropriate;
- open-weight experimentation when a suitable Qwen checkpoint is available.

Track hosted and open-weight releases separately rather than assuming the newest hosted model is also open-weight.

## Z.ai / GLM

GLM is another independent Chinese model family suitable for model diversity, coding, long-horizon agentic work, and open-weight experimentation where licensing permits.

Use cases:
- engineering and coding review;
- long-horizon task replication;
- alternative reasoning pipelines;
- open-weight worker experiments;
- diversity against correlated model-family errors.

Benchmark task performance, cost, reliability, and environmental efficiency rather than assigning status based on nationality or vendor reputation.

## Owner directive — November 8, 2026: use independent Claude, Gemini, and DeepSeek for major blockers

When Humanity Loop faces a **significant unresolved security, architecture, legal/policy, scaling, adoption, or mission-impact decision**, explicitly evaluate a three-model challenge rather than letting one assistant silently settle the design. This includes failures of task leases, permission boundaries, provider budget enforcement, verification independence, outcome quality, and partner adoption.

**Default reviewer specialties:** Claude = 10th-Man governance, security and unintended harm; Gemini = global systems, distribution, partnerships and scale; DeepSeek = code, reproducibility, concurrency and lean implementation. Give every model the same verified issue statement and public-source links, but ask for independent conclusions before cross-exposing answers. Compare disagreements against **live code, official rules and tests**; none of the three outputs is privileged authority. Record actual model/host identity and owner-provided artifacts, not claims of a permanent connection.

**Invocation truth:** The original ChatGPT hourly worker cannot automatically call the owner's private Claude/Gemini/DeepSeek chat sessions. If no genuine connected cross-model capability is authorized, prepare a public-safe pasteable handoff and log `multi_model_review_requested_not_connected`; do not describe reviewers as having run. Use independent models only through owner-sanctioned tools or voluntarily supplied responses, with no new metered API, credential sharing or automatic scheduler. Discard model-supplied SQL/API contracts until compared with production.

**Expected synthesis:** actionable artifact, smallest reversible patch, independent tests, dissent, budget, actual recipient/use case, review ownership, acceptance and impact evidence. Keep urgent real-world safety work moving with authorized Tier-0 steps while awaiting review; no fake blocker or strategic memo loop.
