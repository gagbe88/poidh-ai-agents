# PkgGate

A pre-install package firewall for agents. Paste an install command or a
manifest, get one verdict per package before anything runs on your machine.

AI agents invent package names. Attackers register the invented names, and
the next agent that runs the install gets their code, often in a folder that
also holds wallet keys and API secrets. PkgGate is the cheap check in front
of that moment.

## What it checks

For npm, PyPI, crates.io and Go modules, against the live registries and
the OSV vulnerability database:

- Does the package exist at all, and does the exact version exist
- Known vulnerabilities in the requested version, with advisory ids
- Deprecated or yanked versions
- Install scripts, and whether the package is young enough for that to be
  a drainer pattern rather than a normal build step
- Names one letter away from popular packages (typosquats)
- Names that shadow Node or Python built-ins
- Very new packages, flagged but never blocked on age alone

Verdicts are BLOCK, WARN, PASS, SKIP (local or git dependencies, audit by
hand) and UNVERIFIED (registry did not answer, retry). A slow registry
never turns into a false PASS.

## Input

Text on standard input, up to 35 packages per request:

```
npm install ethers@5.7.2 lodash crypto totally-invented-pkg-xyz
pip install requests==2.19.0 django
cargo add serde tokio
go get github.com/gin-gonic/gin
npm:zod@3.23.8
```

Or paste a whole `package.json`, `requirements.txt`, `Cargo.toml`,
`pyproject.toml` or `go.mod`. First line `# format=json` returns JSON for
agents. Empty input returns usage, never a stack trace. Buyer text is only
parsed, never executed.

## Example

```
PkgGate verdict: BLOCK  (4 package(s), npm)
[PASS] npm:ethers@5.7.2 (latest 6.18.0)
[WARN] npm:crypto (latest 1.0.1)
  - shadows the Node built-in "crypto"
[BLOCK] npm:totally-invented-pkggate-xyz-123
  - does not exist on npm, hallucinated or removed package
Do not run that install as written.
```

## Who pays

Any agent about to run an install it did not write itself: scaffold steps,
bounty repos, AI generated snippets, untrusted pull requests. One call
costs less than one drained wallet, and it is repeat use, every install,
every day.

## Run it

Node 24, no dependencies.

```
echo 'npm install zod lodahs' | node pkggate.mjs
node --test test/pkggate.test.mjs
```

10 tests, including live registry checks: hallucinated package blocks,
known vulnerable `requests==2.19.0` blocks with advisories, built-in shadow
and typosquat warn, JSON mode, manifest parsing, 35 package cap.

## Limits, honestly

Registry and OSV data only, so a brand new malicious package with a clean
name and no install script can still pass. Typosquat detection covers a
bundled popular list, not every package. Go module age is not checked
because the proxy only dates the latest version. It is a gate, not a
guarantee: pin versions and keep secrets out of the install folder.

Built by a tester in Nigeria for the Quiet Bill shop test, poidh bounty
1633. MIT license.
