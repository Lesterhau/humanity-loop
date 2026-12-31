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

Project source is under the repository [LICENSE](../../../LICENSE) and [LICENSE-SCOPE](../../../LICENSE-SCOPE.md). Third-party dependencies are installed from the reviewed lock and retain their own notices; no bundled third-party code or dependencies are copied into Git. No deployment configuration, live URL, registration or onboarding authority is included.
