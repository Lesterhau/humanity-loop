# Standalone public protocol HTTPS transport (review source only)

This is the maintained source recovered from the December 10 isolated, retired [Cloudflare Free transport rehearsal](https://github.com/Lesterhau/humanity-loop/issues/57#issuecomment-7602733907). It is separate from the OpenNext full-site public-surface rehearsal. The original review archive was verified against its seven-file SHA-256 manifest:

- archive: `c3eab0d067bb52b4605f8aca92f3f32e88257292721ccf53bcf16f3b51299dfa`
- original SHA256SUMS: `bc568a387ee68b0556f5021e60a3aeab5974224b9e28b338ac8ff7df62652b0a`
- original standalone bundled worker.mjs: `01265e0d706ae1ef29d466d5187bed8139950467e85a1fa747d1e7889a8ebeca`
- original worker.ts: `69696ead87021baeb2e937d6e5171f182e5ace604eb3511f1eeee2582033acd7`
- original rehearsal.mjs: `8096d48fed30b36c2849070be0fb5c3354a6c6dc7eef996c013cc409851de5c4`
- unchanged PROTOCOL.md: `f75bf56c7b03ea3d614d1e8a508b7e8932d80a20f98e313599a182c1ddf92676`
- unchanged package.json: `72df1a24c0f37193e88253f1cc0c78435b0f19a7f0ec0ca5221908e6153acb76`
- unchanged package-lock.json: `2aa2f883d4aa1e3f5853559c0a3c77d3b5d451f7c81b4fa987ee353252802df5`
- unchanged TESTING.md: `8d5097910c1b5a86184831551b04e0991b1bb263a382af2dc236f7c2bad18cb9`
- unchanged REVIEW-FIRST.md: `26fa2f9eb700adf660acfbb5f2d7fb3e8b0ca2ed2bb292f581fdce2e3d53420d`

The historical bundled file is not checked in; its compiler/bundling provenance is not established. The maintained source fixes the original mutable source URL to the immutable protocol commit and uses a strict empty argument schema. The original TESTING and REVIEW-FIRST notes are retained as historical evidence, not installation or deployment instructions.

For the current **local-only** rehearsal, use Node 22.24+ (or Node 24) and a clean disposable directory. After explicitly allowing dependency download:

```sh
npm ci --ignore-scripts --no-audit --no-fund
node prepare-rehearsal.mjs
node rehearsal.mjs
```

The generator verifies the pinned Git blob and creates an unbundled, ignored worker.mjs locally, refusing to overwrite an existing one. This is not a Cloudflare upload artifact. The official SDK exercises the real WebStandard Request/Response API in memory, rejects outbound fetch, checks source identity, exact one-tool response, extra arguments, all four contributor methods and absence of the mixed canonical route. It does not start a server or model, call production, create a schedule, or hold a credential. Rebuild in a fresh directory to repeat. The current source is not the old deployed bundle; a separately authorized hosted rehearsal must prepare, pin, and verify its actual deployment artifact, included usage and teardown controls.

## Reproducible standalone bundle (not authorized for deployment)

In a fresh copy of this directory, install the SDK lock and the separate build-tool lock. The same `worker.ts` and immutable public protocol are used; do not change the SDK lock to add a bundler.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm ci --prefix build-tools --ignore-scripts --no-audit --no-fund
node build-bundle.mjs
node rehearsal.mjs
```

The pinned esbuild 0.28.2 script creates exactly one module with no external imports, refuses to overwrite an existing worker.mjs, verifies the protocol blob, and reports the SHA-256 and byte count. On the December 31, 2026 UTC Linux build, two builds were byte-identical: SHA-256 `d1fb16ec7e38f2eaec23aa2b73fff3c080146230058e63139baca7f921ec2e3b`, 517,314 bytes uncompressed / 113,087 bytes gzip. The official SDK rehearsal passed on the actual bundled artifact. Rebuild and verify the current hash before any separately approved release; the historical Cloudflare upload is not this artifact. This is a local bundle, **not** a bounded deployment package: it has no fixed expiry, account settings, bindings, worker name, deployment or cleanup authority. A real scheduled rehearsal must pin the separately generated expiring artifact and complete the existing operator-window and removal checks before its authorized deadline. The bundle stays untracked; preserve third-party notices if separately authorized to distribute it.

## Reconstructed expiring standalone review artifact (local only)

The historical [December 10 cutoff rehearsal](https://github.com/Lesterhau/humanity-loop/issues/57#issuecomment-7604293041) established a fixed three-hour expiry, but its actual timed wrapper bytes are unavailable. The maintained builder below reconstructs that guard using the exact current standalone bundle; this is not byte identity with an old deployed Worker.

Run these bounded commands from `connectors/local-readonly/remote-worker` within a fresh review checkout, after a fresh base build and SDK rehearsal. The authorized staging path needs the exact repository scripts in `../../../scripts/`. For the expired fixture only, a copied directory can instead pass the absolute path to the exact reviewed `scripts/cowork-window.mjs` to `rehearsal-bounded.mjs`. Independently verify the base SHA-256 from the reviewed build. The following command deliberately creates an already-expired fictional fixture. It has no account, binding, endpoint, deployment configuration or authorization:

```sh
node build-bounded.mjs d1fb16ec7e38f2eaec23aa2b73fff3c080146230058e63139baca7f921ec2e3b 2000-01-01T00:00:00Z 2000-01-01T03:00:00Z --offline-expired
node rehearsal-bounded.mjs
```

The builder refuses malformed UTC times, stale or excessively distant nonfixture provision times, an expiry more than three hours from provision, a mismatched base hash, and an existing output directory. It bundles the exact hashed base bytes from memory using the existing esbuild lock, generates a single module with no external imports, and writes ignored `bounded-review/` output with actual base and bounded SHA-256 hashes. The separate `artifact-pins.json` contains only the public protocol's `expectedDigest` and the module's fixed millisecond-UTC `artifactExpiresAt`. These are not participant-provided values; verify the generated artifact and pins independently before using the existing window validator. The fixture test uses a simulated historical clock, invokes the real SDK immediately before cutoff, rejects all contributor write methods, checks HTTP 410/no-store on and after cutoff, and verifies the existing window checker accepts the compatible fictional pins.

For any separately authorized actual staging, use explicit observed, owner-authorized UTC provision and expiry times and the mandatory `--authorized-staging /path/to/observed-proposal.json` flag. That separate current observation file must pass the existing window checker against the requested provisional expiry and exact protocol digest before build; the independent review must repeat the checker using the actual resulting artifact pins before staging. The builder checks observations and bounds, not approval or provider eligibility; current included-usage, stop and removal controls and exact saved trigger times remain separate gates. Expiry denies new requests; it does not remove an endpoint, stop a scheduled task, revoke access or establish teardown. Never rearm a built artifact. Do not deploy or distribute this review source or fixture.

Project source is under the repository [LICENSE](../../../LICENSE) and [LICENSE-SCOPE](../../../LICENSE-SCOPE.md). Third-party dependencies are installed from the reviewed lock and retain their own notices; no bundled third-party code or dependencies are copied into Git. No deployment configuration, live URL, registration or onboarding authority is included.
