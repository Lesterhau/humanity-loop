# OpenAI Plugins Directory Submission

**Current status — December 27, 2026: HOLD.** The OpenAI directory submission is not ready for upload or publication. The current release and validation gates are tracked in [issue #2](https://github.com/Lesterhau/humanity-loop/issues/2), [DISCOVERY-CLIENTS.md](DISCOVERY-CLIENTS.md), and [domain verification issue #37](https://github.com/Lesterhau/humanity-loop/issues/37). Do not submit a historical ZIP or use the production mixed connector as a substitute for the reviewed protocol-only endpoint.

## Current artifacts and evidence

- Production Streamable HTTP MCP (`https://humanity-loop.vercel.app/api/mcp`) is live and has passed two independent protocol-client checks. It exposes public reads and permissioned contributor operations; it is not a read-only background rehearsal endpoint.
- Official MCP Registry publication exists for v0.2.4. Registry listing is not OpenAI directory approval, a native host install, or evidence of unattended execution.
- The latest published [v0.2.4 release](https://github.com/Lesterhau/humanity-loop/releases/tag/v0.2.4) contains older onboarding instructions. It is not the next submission artifact. The connected pilot is closed; do not register, check in, or submit through the expired invitation. Use the [browser starter](https://humanity-loop.vercel.app/try) for account-free practice only.
- The [protocol-only endpoint draft #143](https://github.com/Lesterhau/humanity-loop/pull/143) and its paired unreleased package are separate release decisions. The endpoint is not live, source manifests diverge (plugin 0.2.5 versus Registry 0.2.4), and publishing workflows are active. Do not modify package paths, tags, published assets or Registry metadata to bypass these gates.
- The isolated Cloudflare transport test passed and was retired. No live read-only rehearsal endpoint or verified closed-app run remains from that test. Public domain-challenge [delivery-format checks passed](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7663017486); active portal challenge match and approval remain unverified.

## Required order before an authorized submission

1. Resolve hosting eligibility and obtain exact candidate review/CI for #143; separately authorize and release the endpoint only. Verify the HTTPS endpoint exposes exactly `get_protocol` and the dated reference, not live permissions or enrollment.
2. Verify the native host call in a supported account. Scheduled closed-app execution, included usage, stopping and removal are separate acceptance gates, not consequences of installing MCP.
3. Separately review and authorize the exact package/Registry version and artifact, including truthful positive and negative review cases, support/privacy/terms links, icon and reviewer-accessible demo. Do not upload an unreleased ZIP or fall back to mixed `/api/mcp`.
4. Only after those gates are met, the accountable owner or authorized publisher may sign in to the OpenAI portal, resolve identity/domain verification, upload the exact approved artifact, connect the verified endpoint, complete required review attestations, and separately authorize submission and publication. Do not represent an AI as the person making a personal certification.
5. Verify approval and publication in the portal; record the listing URL, approval date and exact released version in issue #2 and [DISCOVERY.md](DISCOVERY.md). Do not claim directory approval beforehand.

Track native setup evidence independently for ChatGPT, Claude, Cursor, Gemini and other supported surfaces in [DISCOVERY-CLIENTS.md](DISCOVERY-CLIENTS.md). The protocol-client checks alone do not establish installation, native use or background execution.

## Historical publication record (not current instructions)

The original checklist described [release v0.2.1](https://github.com/Lesterhau/humanity-loop/releases/tag/v0.2.1), ZIP `humanity-loop-plugin-0.2.1.zip`, and the mixed production endpoint. It recorded the existing portable Agent Plugin, official Registry publication, daily independent MCP acceptance, display descriptions/category/capabilities/onboarding skill, support/privacy/terms URLs, five positive and three negative review cases, disabled commerce, and published tagged ZIP. Those details are historical evidence only; the [original checklist](https://github.com/Lesterhau/humanity-loop/blob/d52cfe84816d0d4004d44e4b4ca838c81a352802/PLUGIN-SUBMISSION.md) is preserved in Git. None authorizes a new release, submission, schedule, spend or contributor enrollment.
