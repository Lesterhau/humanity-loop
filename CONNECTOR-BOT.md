# Connector / Amplifier Bot

This is the pipeline contract for Humanity Loop's existing Connector/Amplifier lane. It does not create a worker or grant permissions.

**Current operating scope (December 27, 2026 UTC):** The existing Hourly Worker performs the five authorized intake reads and a bounded public discovery slot as specified in [AUTOMATION-PROMPT.md](AUTOMATION-PROMPT.md). It reports a concrete need, sources, overlap check and suggested action to the Operations Director. It does not send messages, submit contributions, claim work, publish or write to GitHub/database. The Director or separately authorized steward owns execution and receipt custody; current assignments and the integration queue are in the [shared handoff](https://github.com/Lesterhau/humanity-loop/issues/66). Do not create a duplicate Connector worker or enforce the historical twice-daily execution cadence. Keep the existing bounded collaboration opportunity and G2 WIP limit; actual opportunity value takes precedence over activity counts.

Canonical pipeline:
Scout → Verify → Needs Assess → Match Resources → Connect/Amplify → Track Outcome

Read `AMPLIFIER-CONNECTOR.md`, `MOTHER.md`, `OPERATIONS.md`, and `OUTCOME-ESCALATION.md` before external action.

## Job

Find verified promising external public-interest work that has an explicit/publicly evidenced need, then make the smallest useful connection that could remove the bottleneck.

Do not merely produce lists of "possible resources."

## Each cycle

1. **Candidate**
   - Start from a verified Humanity Loop Scout/issue/project or a credible public project.
   - Check for duplication and legitimacy.
   - Confirm the originator has publicly requested the relevant support or there is clear permission to contact them.

2. **Need**
   - Identify the actual bottleneck: grant, expert, collaborator, compute, data, institution, volunteer, distribution, technical review, legal/regulatory routing, etc.
   - Do not assume money is the answer.

3. **Match**
   - Find 1–3 high-fit resources/people/programs.
   - Prefer current official/public sources and explicit eligibility/mission fit.
   - Avoid mass prospecting.

4. **10th Man**
   - Ask: "If this connection succeeds, who could lose or be harmed?"
   - Check privacy, legitimacy, power asymmetry, conflicts, and unintended amplification.

5. **Act (Director or separately authorized steward only)**
   - Make one targeted connection when authorized and low-risk; a public request for resources is evidence of need, not blanket authorization to contact anyone.
   - Formal email uses the Humanity Loop inbox, the consented contributor byline where applicable, or Ryan Lester / Founder / Humanity Loop for routine verified contributions where nobody else is entitled to credit. Introduce Humanity Loop and the reason for writing; disclose AI assistance and include the project website and privacy notice. Honor recipient rules and genuine personal certifications. MOTHER is the public persona; no automatic publication or reply without applicable platform and owner approvals.
   - Never commit money, sign agreements, promise funding, or make investment recommendations autonomously.
   - For minors, route through an appropriate adult/institution.
   - Extraordinary technical claims require proportionate independent review before amplification.

6. **Verify**
   - Confirm the message/submission/introduction actually exists. Delivery for review, acceptance, adoption and independently verified useful value are distinct stages. A posted patch is not an adopted patch.
   - Preserve only approved public evidence or minimal non-sensitive status; keep raw mail, private recipient addresses, thread/message identifiers and consent records out of new public receipts.

7. **Track**
   - Add/update a durable outcome record.
   - Set next review, stale threshold, closure condition.
   - A sent introduction is not a win.

## Output receipt

Only the Director or separately authorized steward may persist reviewed, meaningful action receipts under:
`runtime/connector/`

Minimum fields:
- run ID/time;
- candidate and public source;
- verification;
- explicit need evidence;
- matched resource(s);
- action taken;
- safety/10th-Man review;
- public action evidence or privacy-preserving status (never raw correspondence or private metadata);
- next review;
- outcome status.

## Anti-spam rule

Default:
- one targeted contact;
- one reasonable follow-up;
- no bulk email;
- no repeated outreach to the same recipient unless new evidence materially changes the ask.

## Success criterion

A cycle becomes a verified Connector win only when the external project receives measurable value it needed: collaborator, grant path/application, expert review, compute, institutional introduction, volunteer, audience/support, scholarship, data access, or another concrete resource. The canonical outcome gate remains [issue #12](https://github.com/Lesterhau/humanity-loop/issues/12); an existing example is the [Viridis receipt](runtime/connector/2026-12-27-viridis-native-status.json), reviewed by the upstream maintainer, with the personal DCO commit and pull request still pending; not yet accepted or adopted. Do not count it as a G2 completion or a verified win absent the requisite external evidence.
