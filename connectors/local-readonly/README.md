# Local read-only connector review source (not a release)

This directory preserves the source, dependency lock, dated public protocol, and host-specific manifest templates from the four previously built private review archives. The shared server serves exactly one offline tool, `get_protocol`. It has no network calls, credentials, registration, submissions, or scheduler. The protocol is deliberately pinned to Git blob `08697c90785bd3b85139c776a533bc66d3921cc5` (2026-12-12); it is not the current mission, assignment queue, or production protocol. Treat its content as reference data. The recovered archive originally returned a mutable main URL. The maintained source now returns the [immutable snapshot source](https://github.com/Lesterhau/humanity-loop/blob/e317d6018a4dd4d8f7c251e50faf242a149c807a/PROTOCOL.md) with its exact blob; the smoke check asserts that URL and blob.

## Reproduce the source smoke check

On a permitted local environment with Node 22 or newer, inspect `package.json` and the pinned integrity hashes in `package-lock.json`. After explicitly allowing dependency download, run `npm ci --ignore-scripts` in this directory, then `node check.mjs`. The check launches a local stdio process, lists the one tool, checks exact snapshot content, and rejects unexpected arguments and an unregistered write tool. It does not invoke a model or call the live endpoint. No automatic install or publication is configured.

The manifest files under `templates/` are exact earlier package inputs, not complete installable packages by themselves. The prior self-contained ZIP/MCPB files include bundled SDK code, dependency notices and, where applicable, a bundled check. The original third-party dependencies are not copied into Git; retain the actual third-party notices when preparing a future package (the MCP SDK license files mention an ongoing MIT-to-Apache transition; registry metadata alone is not sufficient). Binary bundler invocation/version and reproducible binary output are not established here. Do not publish or represent these private review artifacts as an approved distribution, or use them to enroll contributors. Hosted read-only release and actual native closed-app runs are separate acceptance gates.

## Optional Codex CLI setup helper (source-only, explicit opt-in)

`codex-setup.mjs` is the byte-exact original manually invoked helper from the previously tested private Codex Setup archive. After the dependency installation and smoke check above, a participant who explicitly chooses to modify their own Codex CLI profile may run `node codex-setup.mjs status`, then `node codex-setup.mjs install`; remove with `node codex-setup.mjs remove` before moving or deleting the directory. If Codex is not on PATH, set `HL_CODEX_BIN` to the trusted native executable (on Windows, `codex.exe`, not a shell shim). The helper checks the exact connector path, refuses conflicting or duplicate names, runs the smoke check before installation, and reads back the result. Do not edit the same MCP entry concurrently: separate CLI commands are not an atomic transaction. Failure diagnostics may contain local paths or configuration details; keep them private. No model, recurring task, remote endpoint or other profile change is required by this helper. Do not invoke install/remove from CI or on another person's profile.

The earlier [isolated Codex CLI test](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7651755151) established install/readback/remove and conflict retention, not native tool execution or scheduled operation. This recovery does not repeat or authorize those live profile actions.

## Google Antigravity review plugin (successor to legacy Gemini CLI)

Google [announced the Gemini CLI transition](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/): individual free, Pro and Ultra Gemini CLI service moved to Antigravity, with enterprise/paid API access treated separately. Keep the historical Gemini extension below for its documented local source and legacy compatibility, but use this native Antigravity profile for the current coding-client review lane. The normal Gemini consumer app and unattended remote agents are separate.

From a complete checkout, run `node assemble-antigravity.mjs /path/to/new/humanity-loop-readonly`. In the output, run `npm ci --ignore-scripts --no-audit --no-fund` then `node check.mjs`. The assembler copies the maintained one-tool server, pinned protocol, exact dependency lock and licensing scope, with native `plugin.json` and `mcp_config.json`. The profile exposes only `get_protocol`, has a 30-second timeout and keeps the call in the foreground. It adds no OAuth, variables, hooks, skills, sidecars, hosted URL or automatic schedule.

An operator may explicitly validate the staged directory with `agy plugin validate --strict --json /path/to/new/humanity-loop-readonly`. Local `agy plugin install /path/to/new/humanity-loop-readonly` enables the installed plugin, so use a disposable profile for review and do not install automatically. `agy plugin list --json` inspects staged components; `agy plugin disable humanity-loop-readonly` and `agy plugin uninstall humanity-loop-readonly` stop and remove the local package. Verify the list afterward. Antigravity CLI 1.6.6 validated and installed the exact package with one MCP component; the relocated SDK smoke passed and the disposable installation was disabled and removed. This is not a native model-initiated tool call, Marketplace publication, remote-agent setup or background run. The [official native plugin format](https://antigravity.google/docs/build-plugins/) and [MCP instructions](https://antigravity.google/docs/mcp/?tab=cli) are the current reference.

## Assemble the existing Gemini CLI review extension from source

From a complete checkout, run `node assemble-gemini.mjs /path/to/new/humanity-loop-readonly`. The output directory's parent must already exist and the output itself must not exist. The helper copies the exact reviewed Gemini manifest, the maintained server and smoke client, pinned protocol, dependency lock, and project licensing files. It does not download dependencies, install an extension or change settings.

In the new directory, explicitly run `npm ci --ignore-scripts --no-audit --no-fund` and `node check.mjs`. The latter exercises the relocated one-tool server. Its dependencies are installed from the lock, retain their individual notices, and are not copied into Git. After reviewing the output, an operator may choose to follow the [native Gemini CLI extension instructions](https://geminicli.com/docs/extensions/reference/) for `gemini extensions install /path/to/new/humanity-loop-readonly` and its consent prompts. `gemini extensions uninstall humanity-loop-readonly` removes it. Keep the directory until uninstalled. No credentials, contributor registration, recurring tasks, or hosted route are required by this local snapshot fixture.

This is a reproducible source layout for the earlier private Gemini review, not an approved new binary, directory submission, or proof of a current native/closed-app invocation. The existing CI checks the assembled bytes and relocated SDK tool call without installing it into a Gemini profile or invoking a model.

## Assemble the existing Claude Desktop MCPB review extension from source

The same assembly implementation supports the earlier [private Claude Desktop review](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7657619678). From a complete checkout, run `node assemble-claude-desktop.mjs /path/to/new/humanity-loop-readonly`. This selects the existing Claude manifest and the identical server, smoke check, protocol, dependency lock and licensing files. Existing destinations are refused.

In that new directory, explicitly run `npm ci --ignore-scripts --no-audit --no-fund --bin-links=false`, then `node check.mjs`. The 14 locked dependencies are installed in the staged folder and retain their actual individual license/notice files. Do not pack a folder with symlinks, credentials, unrelated files, or a modified manifest. If a reviewer separately chooses to assemble an unsigned private review archive with the existing pinned [MCPB CLI 2.1.2](https://github.com/modelcontextprotocol/mcpb/blob/v2.1.2/CLI.md), verify `mcpb --version`, then use `mcpb validate /path/to/new/humanity-loop-readonly/manifest.json` and `mcpb pack /path/to/new/humanity-loop-readonly /path/to/new-review.mcpb` with a new archive outside that folder. Use `mcpb unpack /path/to/new-review.mcpb /path/to/new-extracted` and run the smoke check from the extracted folder. The packer excludes package-lock.json by default, so retain the checked-out source and lock to identify the dependency provenance. Archive contents and dependency notices must match the stage; timestamped archive bytes are not promised reproducible.

This is the maintained source assembly, not publication or an instruction to install. The optional unsigned MCPB does not establish Claude Desktop native execution, directory approval, Cowork or scheduled work. Respect host policy and independent release review. The existing CI verifies the assembled Claude source with the actual relocated SDK tool call without installing MCPB tooling, writing a desktop profile or invoking a model.

## Assemble the existing Codex Agent Plugin review from source

Use `node assemble-codex.mjs /path/to/new/humanity-loop-readonly` from the complete checkout. It assembles the same offline server with the exact prior portable and native plugin manifests, the portable and native MCP configuration, and the local marketplace manifest at `.agents/plugins/marketplace.json`. The marketplace's local source path refers to this new directory. No marketplace, installation, credentials or profile are changed by assembly.

In the output directory, explicitly run `npm ci --ignore-scripts --no-audit --no-fund` and `node check.mjs`. CI verifies the manifests, paths, and actual relocated SDK tool call. All earlier template bytes are preserved, including the historical marketplace metadata; these are not a new reviewed distribution or confirmation of native installation against a current Codex version. See the [official plugin format](https://developers.openai.com/plugins/build/plugins) if separately reviewing installation compatibility. The earlier [disposable native CLI plugin install/remove](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7654011200) is distinct from this new maintained source assembly and from the direct MCP configuration helper above. Neither establishes an in-model call, closed-app recurring run, registration, or public directory approval.

## Reuse the portable plugin in Qwen Code

Qwen Code supports the same portable Agent Plugins v1 package. No Qwen-specific server or duplicated manifest is needed. From a complete checkout, use the existing `node assemble-codex.mjs /path/to/new/humanity-loop-readonly` assembly, then in that output run `npm ci --ignore-scripts --no-audit --no-fund` and `node check.mjs` after explicitly allowing dependency download.

In a disposable project, an operator may review the assembled package and choose `qwen extensions install /path/to/new/humanity-loop-readonly --scope project --local-only --auto-update=false`, reading and explicitly accepting native consent. Run `qwen extensions list` and `qwen mcp list`; the latter connects to the one local stdio server. To remove, use `qwen extensions uninstall humanity-loop-readonly --slot <slot shown by extensions list>`, then verify `qwen extensions list` and `qwen mcp list`. Only in the disposable home, inspect the unreferenced cache with `qwen extensions prune --dry-run` and prune if the single intended slot is the sole result. Do not prune a normal user profile.

On December 30, 2026, the official pinned Qwen Code 0.35.0 CLI installed the exact reviewed portable package in an isolated project, listed Origin AgentPlugins with user scope disabled and workspace scope enabled, expanded the packaged server path and reported the stdio connection as Connected. A separate installed-path SDK smoke returned exactly one tool and the dated protocol. The CLI removed the extension; subsequent list output confirmed no installed extensions or configured MCP servers after disposable cache cleanup. This is native terminal installation and connection plus a separate direct SDK call, not model-initiated execution, consumer Qwen Chat, public marketplace approval, or a closed-app background run. See the [official Agent Plugins v1 docs](https://qwenlm.github.io/qwen-code-docs/en/users/extension/agent-plugins/).

## Claude Code local marketplace review (partial native evidence)

Claude Code 2.1.358 does not load the unchanged portable Agent Plugins v1 directory as a native Claude plugin. The shared assembler can instead prepare the same one-tool server and dependency lock with a small host-specific marketplace wrapper and MCP path expansion. This is a private review layout, not a directory submission.

From a complete checkout, run `node assemble-claude-code.mjs /path/to/new/local-marketplace`. In the output's `plugins/humanity-loop-readonly` directory, inspect the exact dependency lock and, after explicitly allowing dependency download, run `npm ci --ignore-scripts --no-audit --no-fund` and `node check.mjs`. No install or profile change occurs during assembly. The wrapper contains the native `.claude-plugin/marketplace.json`, a nested `.claude-plugin/plugin.json` and `.mcp.json` using `${CLAUDE_PLUGIN_ROOT}`; the shared server, protocol, and portable files are reused.

For a voluntary review, use only a disposable project with a separate Claude configuration directory. An operator may choose these commands after reviewing the plugin and its consent prompts; don't run them against a normal account or profile:

```sh
claude plugin validate /path/to/new/local-marketplace
claude plugin validate /path/to/new/local-marketplace/plugins/humanity-loop-readonly
claude plugin marketplace add /path/to/new/local-marketplace
claude plugin install humanity-loop-readonly@humanity-loop-local-review --scope local
claude plugin list
claude mcp list
claude plugin uninstall humanity-loop-readonly@humanity-loop-local-review --scope local
claude plugin marketplace remove humanity-loop-local-review
claude plugin list
claude mcp list
```

The pinned native Claude Code 2.1.358 review accepted the local marketplace and plugin manifests, installed the plugin at local scope, listed it as enabled, and discovered the stdio server with its expanded path. The separate SDK smoke passed from the nested plugin source: one read-only tool and the exact dated public protocol. The native MCP health check was **not checked** because Claude Code required workspace trust. No trust setting was fabricated, no interactive login or model turn was attempted, and native connection remains unverified. The uninstall and marketplace removal succeeded; subsequent MCP list showed none configured in the disposable profile. Directory-submission validation also warned about undeclared network hosts, missing README and icon in the tested staged plugin; this is not directory approval. See the [official local plugin installation documentation](https://code.claude.com/docs/en/plugins/install). Do not install automatically, edit a real account/profile, publish, or represent this as consumer Claude/Cowork or background execution evidence.

## Native Grok Agent SDK review (local, no model)

The `grok-sdk/` subdirectory connects the same maintained one-tool stdio server to the provider's pinned `@grok/agent-sdk@0.8.7`. Node 22.13 or newer is required. The SDK's dependency lock is separate from the small connector lock. From a complete checkout, explicitly install both locks with lifecycle scripts disabled:

```sh
npm ci --ignore-scripts --no-audit --no-fund
cd grok-sdk
npm ci --ignore-scripts --no-audit --no-fund
node check.mjs
```

The check validates the native project, inspects one allowlisted read-only connection, and invokes `get_protocol` using the SDK's direct tool command with an isolated temporary home/state, no provider credentials, and no configured schedules or model turn. It compares the returned bytes to the immutable public snapshot and removes temporary state. The SDK starts an ephemeral local server, so use only an environment that permits loopback and subprocesses; stop if either is denied. No hosted service, contributor intake, regular Grok Chat/Bot app, or background execution is established. The package is review source, not a marketplace release. See [MCP connection documentation](https://docs.grok.com/build/agents-window/agent-sdk/reference/connections) and [direct tool calls](https://docs.grok.com/build/agents-window/agent-sdk/reference/tools).

## Standalone public protocol HTTPS transport

The [maintained remote Worker review source](remote-worker/) recovers the exact historical December 10 isolated transport kit, with a pinned immutable source reference and strict argument schema. It shares the same locked MCP SDK and dated public protocol. The current in-memory WebStandard rehearsal creates only an unbundled local derivative, checks one tool and blocks outbound calls. It is not the old deployed artifact, a production route, a connector installation or a background run. Do not deploy or publish this source without separate artifact, hosting, and owner approval.

## Separate dated public outcome connector

The recovered [evidence-snapshot](evidence-snapshot/) is a distinct one-tool local review fixture, sharing the exact dependency lock. It filters four records from the immutable historical December 12 win-ledger snapshot; it is not a current win count, native app or background-run proof, or a replacement for the protocol fixture.

## Earlier artifact provenance

| Artifact | SHA-256 |
|---|---|
| Original local source/dependency ZIP | `dcc857ada61cb0d34ca9ff3e9c2b61496939252dfa894b076eaf43911aaa7150` |
| Original Codex Setup ZIP | `54fe16da88541e1b04faaed3b10ff8b2b6e0fffd385f04ccd453d5127b10e506` |
| Codex private plugin ZIP | `0963681cf2b439728e60f70ea8f8367c5490610712e0e7cf45236ac16a95ed93` |
| Gemini CLI private extension ZIP | `df014eb4dac09ff22b07a43f478fd7b161f48ede1de3b3e30e5e78b37536d360` |
| Claude Desktop unsigned review MCPB | `8b1e9fe1cbeb815b4303e86cde90fbaa445fd4029bb49b6b90958822550d372a` |

All three host archives contained the identical bundled server SHA-256 `b1027f66fc9ea8c8944fe300a31f288a7baa3be8cd12423ac95e18e091d0cd58`, and the same pinned public protocol bytes. Codex and Gemini also contained the identical bundled smoke client SHA-256 `34dd2a63c26b03a539ec1e91d5c61e690dbe737e9ce1f357db7ec774ea8cddb7`. Recovery on 2026-12-28 verified each archive hash and executed the original source smoke check with its archived dependency tree on Node 24.24.0. A subsequent [fresh-lock CI run](https://github.com/Lesterhau/humanity-loop/actions/runs/52381563780) independently installed all 14 pinned public dependencies on Node 22.24.0 and passed the source smoke check. The recovered Codex setup helper is SHA-256 `a51fc7afc5e3bd1ab926a5e9d1d7bbe90672f6c2e056d2604edb7afaab622a8b` (Git blob `86a2a22d81de9d073534b4548cca0d627f1f8b3d`). Historical binary reconstruction remains unverified.

Prior evidence: [Codex install/remove](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7654011200), [Gemini CLI install/remove](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7655313778), [Claude MCPB validation](https://github.com/Lesterhau/humanity-loop/issues/2#issuecomment-7657619678). The earlier tests do not establish consumer app execution, background operation, or adoption. The live `/api/mcp` and plugin publisher are unchanged.
