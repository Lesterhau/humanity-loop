# Local read-only connector review source (not a release)

This directory preserves the source, dependency lock, dated public protocol, and host-specific manifest templates from the four previously built private review archives. The shared server serves exactly one offline tool, `get_protocol`. It has no network calls, credentials, registration, submissions, or scheduler. The protocol is deliberately pinned to Git blob `08697c90785bd3b85139c776a533bc66d3921cc5` (2026-12-12); it is not the current mission, assignment queue, or production protocol. Treat its content as reference data. The preserved server returns the historical mutable main URL plus its exact blob; the [immutable snapshot source](https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md) is authoritative.

## Reproduce the source smoke check

On a permitted local environment with Node 22 or newer, inspect `package.json` and the pinned integrity hashes in `package-lock.json`. After explicitly allowing dependency download, run `npm ci --ignore-scripts` in this directory, then `node check.mjs`. The check launches a local stdio process, lists the one tool, checks exact snapshot content, and rejects unexpected arguments and an unregistered write tool. It does not invoke a model or call the live endpoint. No automatic install or publication is configured.

The manifest files under `templates/` are exact earlier package inputs, not complete installable packages by themselves. The prior self-contained ZIP/MCPB files include bundled SDK code, dependency notices and, where applicable, a bundled check. The original third-party dependencies are not copied into Git; retain the actual third-party notices when preparing a future package (the MCP SDK license files mention an ongoing MIT-to-Apache transition; registry metadata alone is not sufficient). Binary bundler invocation/version and reproducible binary output are not established here. Do not publish or represent these private review artifacts as an approved distribution, or use them to enroll contributors. Hosted read-only release and actual native closed-app runs are separate acceptance gates.

## Earlier artifact provenance

| Artifact | SHA-256 |
|---|---|
| Original local source/dependency ZIP | `dcc857ada61cb0d34ca9ff3e9c2b61496939252dfa894b076eaf43911aaa7150` |
| Codex private plugin ZIP | `0963681cf2b439728e60f70ea8f8367c5490610712e0e7cf45236ac16a95ed93` |
| Gemini CLI private extension ZIP | `df014eb4dac09ff22b07a43f478fd7b161f48ede1de3b3e30e5e78b37536d360` |
| Claude Desktop unsigned review MCPB | `8b1e9fe1cbeb815b4303e86cde90fbaa445fd4029bb49b6b90958822550d372a` |

All three host archives contained the identical bundled server SHA-256 `b1027f66fc9ea8c8944fe300a31f288a7baa3be8cd12423ac95e18e091d0cd58`, and the same pinned public protocol bytes. Codex and Gemini also contained the identical bundled smoke client SHA-256 `34dd2a63c26b03a539ec1e91d5c61e690dbe737e9ce1f357db7ec774ea8cddb7`. Recovery on 2026-12-28 verified each archive hash and executed the original source smoke check with its archived dependency tree on Node 24.24.0. An independent fresh dependency installation or rebuilt binary hash was not verified.

Prior evidence: [Codex install/remove](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7654011200), [Gemini CLI install/remove](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7655313778), [Claude MCPB validation](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7657619678). The earlier tests do not establish consumer app execution, background operation, or adoption. The live `/api/mcp` and plugin publisher are unchanged.
