---
layout: default
title: Pinned advisory graph scope
nav_exclude: true
---
# Pinned advisory graph scope, 16 December 2026

The [hosted run](https://github.com/sankarshanmukhopadhyay/trust-protocol-interop-lab/actions/runs/49782850072)
executed PR #276 head `60574ba8711a612b33645b641ea224615c66132c` with cargo-audit
0.23.0, Rust 1.95.0 and RustSec/advisory-db at
`7720381ba9643c278c87f0a39c94c5e129d1522d`. It reused the frozen
credential and VTI source revisions and lock digests in each `scope.json`.
Artifacts `16993087207` (credentials) and `16992426933` (VTI) were downloaded;
their outer SHA-256 digests and every internal `SHA256SUMS` entry were verified.
The archives below preserve the exact raw JSON, stderr, dependency graphs and
derived rows even after the hosted artifacts expire.

| Archive | SHA-256 |
|---|---|
| `credentials.zip` | `c08f049aa56742208a6fc6b20e192ab8dbe1c699df893d69949059920483f46f` |
| `vti.zip` | `6ed87d8cc20d1e5b2eda3944d4110f0778ea986cf7ba3b44db2904474f9436a4` |

The credential scan records one vulnerability signal, one unmaintained warning
and four yanked package warnings, all matched by name/version in both selected
normal/build graphs. The VTI full-lock scan records 19 vulnerability signals:
three matched in the selected Linux VTA `rest` normal/build graph and 16 did not.
Of its six unmaintained and ten unsound warnings, two and one respectively matched
that graph; four yanked warnings also matched. These are scanner signals, not
confirmed defects or independent reproduction. Advisory IDs, versions and exact
profile membership are in the archived `scope.json` files.

The prior 7 December scan had one yanked warning per lock; the later rerun reports
four per lock despite the same frozen advisory database and source locks. The
registry's yanked state may have changed, but that cause was not verified. Do not
merge these observations into one epoch or infer advisory identity solely from
matching vulnerability counts.

Graph inclusion does not establish compilation, vulnerable API reachability,
exploitability or a deployment effect; normal/build graphs also include build-time
dependencies. Outside-graph status is specific to the named Linux selection and
does not clear other targets, features, dev/test dependencies or the whole VTI
workspace. The scanner uses its frozen database, so these artifacts do not describe
the current advisory universe. Cargo-deny policy failures still need separate
package-level disposition. The Lab owns this scoped observation; upstream owners
retain remediation and risk acceptance authority.
