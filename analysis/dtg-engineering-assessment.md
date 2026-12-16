---
layout: default
title: DTG/VTI Engineering Assessment
nav_exclude: true
---
# DTG/VTI engineering assessment

Programme [#259](https://github.com/sankarshanmukhopadhyay/trust-protocol-interop-lab/issues/259),
initial frozen epoch; reconciliation dated 7 December 2026.

## Established outcome and limits

WP01 is accepted and merged in #272. The stale PR/issue descriptions have been
reconciled against executed acquisition, retained locks and final-head CI. The final
historical inventory archive was downloaded and all 161 manifest entries verified.
Inventory resolution is not a native-build, runtime, conformance or independent
assurance claim.

The evidence-attribution defect is corrected and merged in #273. Inspection of the
actual historical #244 producer head `21e771980e8a8c61cb654471774f4f432d41aa33`
confirmed its mechanism: a workflow input selected `3551ceda`, adapters were rewritten
to that input, but the characterization and manifest retained `76eae3f`; capture
provenance was derived from the manifest without checking context identities. Valid
file hashes could therefore accompany incorrect target attribution.

The corrected boundary checks explicit workflow inputs, member and manifest,
actual checkout origin/HEAD, source-lock integrity and cleanliness, context identity,
capture and export. Additional author-side negative controls exposed acceptance of
altered observer descriptors, observation summaries and bundle schemas by the new
export guard. These are now rejected as well; experimental-design attribution is
preserved. This is a local evidence-validation correction, not an upstream defect.
It refuses stale output directories and unsupported targets.
Task/status manifests now explicitly characterize their existing September workflow
target. This does not change the frozen November engineering epoch. New captures
supersede attribution only for their own executions. Historical mismatched exports
remain quarantined; their bytes and historical results are not relabelled.

All eight affected workflows passed at final #273 head `d52049b`: required repository
assurance, task, status, Track A, policy, vetted admission, composed A/B and Dogwood.
The policy specialist DPIP/RAHP path remains separate; the generic runner still
refuses it. Status remains a must-detect positive control and task remains a
must-not-emerge observation. Neither result establishes privacy PASS or RAHP GREEN.

## Source and oracle scope

The [WP02 register](../experiments/dtg-engineering-baseline/invariants.json) contains
21 records: the 18 preserved seed IDs plus two credential-chain claims and one
Trust Task proof claim. Six are admitted to initial baseline examination; 15 remain
explicitly deferred with rationale, owner and reopening condition. Register validation
was executed against all five frozen source checkouts, including exact VTI clause
hashes and target entry symbols. This is structural/source reconciliation, not an
automated judgment of every analytical mapping.

The admitted claims distinguish structural VDC appointment checks, VAC authority
attenuation, document freshness, keyed effects/retention, unknown keyed outcomes and
proof enforcement. They do not equate a signature with authority, an appointment with
permission, a supplied presenter identifier with a key-control ceremony, or component
success with composition success. Proof verification, status, completed acceptance
and current action authority remain independent obligations where applicable.

VTI-APV-014 is a SHOULD with a governed APV-022 exception. The thirty-day expiry
horizon is normative at the pinned VTI draft; maximum age and permitted skew are
applied according to their distinct contracts. No universal instant-revocation
threshold is invented. Informative Appendix F is not a waiver or proof of runtime
behavior.

The standalone credential crate and VTI's registry dependency both say 0.14.0 but are
separate sources with different dependency graphs. Standalone observations below
cannot be transferred to the VTI instance on version-string equality.

## Executed native evidence

| Observation | Evidence and interpretation |
|---|---|
| Standalone no-default tests | 209 passed including doctests, exact retained lock |
| Standalone all-features tests | 232 passed including doctests; overlapping profile, not 232 additional independent assertions |
| Standalone Clippy | All targets/features, warnings denied, passed |
| Authority-depth mutation | Removing the actual depth guard caused the named verifier test to fail; compilation failure or timeout cannot count as killing this mutation |
| Restored positive control | Original bytes restored; the same named test passed; source and lock reverified |
| Separate hosted credential run | Same commands and controls passed on hosted Linux; author-controlled reproduction in another environment, not independent reproduction |
| Selected coverage | `authority.rs` 149/184 lines; `delegation.rs` 114/155 lines across two selected integration suites; branch coverage unmeasured |
| Initial VTA rest build | Parallel build terminated by SIGKILL while compiling generated specification crates; cause not established as an upstream defect |
| Hosted VTA retry | Locked `rest` build completed. The library command timed out with 1,883 reported passes out of 2,103 scheduled tests and no final suite verdict. All 11 idempotency and 3 accepted-ID integration tests passed. Clippy exited 101 with 25 errors. |

[Retained local and hosted credential observations](../evidence/dtg-engineering-baseline/credentials-2026-12-07/README.md)
include exact command exits, runner revisions/digest, tool versions, timestamps,
profiles and source/lock identity. ZIP archives retain full logs and dependency
metadata; internal SHA256SUMS and outer digests are checked in required CI, including
an altered-observation negative control. The raw coverage JSON is retained compressed
with its original-byte digest. Hash validity establishes copy identity, not authentic
execution or independent assurance.

Use the [baseline reproduction guide](../experiments/dtg-engineering-baseline/README.md).
Native execution reuses WP01 command capture. A distinct native workflow provides
bounded compilation/test execution, always retaining failed observations; it does not
replace or reinterpret acquisition evidence. Zero executed tests cannot establish
coverage. Compiler process groups and build concurrency are bounded.

The VTI restart tests reopen stores after controlled shutdown. Its interrupted-effect
case seeds an InFlight record after a completed effect and adjusts its creation
time. Even when executed, that case establishes the native reaction to the seeded
state, not atomicity or durability at an actual OS crash window. WP09 must preserve
this distinction. This consumer-path review narrowed the oracle before admission.

The [hosted retry](https://github.com/sankarshanmukhopadhyay/trust-protocol-interop-lab/actions/runs/47752289763) retained artifact `16032948023`. I verified the archive SHA-256 and every listed file digest. The partial library count is diagnostic only. Clippy diagnostics include unused items and needless returns. The Lab exercised `--lib`, while the pinned upstream `rest` lint lane uses `--all-targets`. Keep the failed result and evaluate that lane separately before deciding whether failures extend to the upstream contract.

Hosted run [47760469234](https://github.com/sankarshanmukhopadhyay/trust-protocol-interop-lab/actions/runs/47760469234) validated PR head `73867f1868694004950a9f974464ef5e04583abf`. Both archive SHA-256 digests and all manifest entries verified. VTI artifact `16037295915` records 2,102 library, 11 idempotency and 3 accepted-ID tests passed, with successful locked prebuild and upstream-aligned `rest` Clippy. Credential artifact `16034516465` records 209 no-default and 232 all-feature tests passed, successful Clippy and the expected mutation failure followed by a passing restored control. Both report verified source and lock integrity. The earlier timeout and `--lib` lint failure remain attributable to their original invocation.

## Supplemental analysis disposition

[Redacted analysis](../evidence/dtg-engineering-baseline/supplemental-analysis.json)
records tool versions, exact commands, database revision, raw-report digests and
judgments. Cargo-audit's full-lock inventory reports one credential and 19 VTI package
advisory signals. These counts include graph members outside the selected runtime
profile and are not vulnerability or exploit counts for a deployment.

Cargo-deny reused the pinned upstream all-features policy unchanged. License, source
and ban checks reported zero errors; advisory checking failed with three unignored
package/version signals. Documented upstream ignores were not added or weakened to
obtain PASS. Local build-script records select the `simd` backend, narrowing the
backend-dependent arithmetic signal for those observed builds; this does not clear
other backends or deployments. The optional TLS-path signal requires corresponding
enabled configuration. Applicability beyond the exercised profile remains unresolved
under #262, owned locally by `sankarshanmukhopadhyay`; upstream remediation and risk
acceptance remain with their competent authorities. No upstream disclosure or change
was performed.

A redacted limited secret-pattern census examined tracked text. Its 12 matches were
example identifiers, synthetic fixtures or private-key format markers. It does not
establish that every possible secret type or historical secret is absent. Retained
native outputs contain synthetic test execution and a controlled mutation failure,
not production keys/configuration. Unsafe-word inventory is likewise a source census,
not a finding count.

For advisory reproduction, install cargo-audit 0.23.0 and cargo-deny 0.20.0 with their
own locked tool dependencies. Acquire `RustSec/advisory-db` at
`7720381ba9643c278c87f0a39c94c5e129d1522d`; use cargo-audit `--db <checkout> --no-fetch`
with the target's frozen Cargo.lock. Preserve the scan date/DB separately from the
November implementation epoch. Full scanner narratives are not required to interpret
the safe status here; their hashes identify the author-side originals.

## Gate and later-work disposition

G1 remains open pending per-signal advisory applicability and acceptance of the
bounded later-work admission decisions below. No later work package is admitted
merely because its issue is open.

The [retained graph-scope rerun](../evidence/dtg-engineering-baseline/advisory-2026-12-16/README.md)
binds individual cargo-audit signals to pinned package/version and selected Linux
normal/build dependency graphs. The credential vulnerability signal matches both
selected graphs. Three of 19 VTI vulnerability signals match the VTA `rest` graph;
16 are outside that selected graph. The matched VTI signals include two versions of
curve25519-dalek and crypto-bigint; a dependency match does not prove that the
vulnerable API is used. The observed `simd` backend narrows one local configuration
only. The new yanked-warning count differs from the earlier scan; the prior
observation is preserved. Cargo-deny's three unignored package/version policy
signals still lack a retained per-signal mapping. WP03 retains applicability and
upstream risk acceptance as unresolved, with `sankarshanmukhopadhyay` owning the
Lab's further source/path examination. No upstream vulnerability finding or risk
acceptance is inferred from scanner output.

### Provisional G1 execution decisions

These decisions select the next bounded experiments; they do not satisfy G1 or
prejudge their results. A package is admitted only for the stated claim and oracle.

| Child | Decision | Claim and evidence boundary |
|---|---|---|
| #263 WP04 | Defer | No measured runtime workload or correctness observer; reopen for a named consumer latency/resource proposition. Build duration is not throughput. |
| #264 WP05 | Reuse, defer expansion | Existing credential depth mutation and negative vectors establish sensitivity for that one guard, not general parser or property coverage. Reopen for a named untested parser/logic invariant. |
| #265 WP06 | Admit bounded experiment | Test competing same-key Trust Task requests through the pinned VTA `rest` entry point; observe durable effect count and replay result. Eleven sequential idempotency tests do not settle a conflicting schedule. |
| #266 WP07 | Defer broad security exercise | Retain the unresolved dependency signals in #262 and proof/authority controls as scoped observations. Admit a new boundary test only for a named exploit precondition through an exercised path; handle sensitive results privately. |
| #267 WP08 | Defer | No instantiated external dependency and specified recovery contract for this baseline. Reopen on a named fault boundary and observable degraded outcome. |
| #268 WP09 | Admit bounded experiment | Interrupt a disposable VTA process around the same-key effect persistence boundary; after restart compare durable state, response and effect count. Seeded InFlight plus controlled reopen does not establish crash behavior. If the harness cannot place and observe the interruption, report blocked, not PASS. |
| #269 WP10 | Defer composition claim | Component results have no composed consumer/effect observer or effective-authority timeline. Reopen when an executable path with both is selected; do not promote component PASS. |

The admitted WP06 and WP09 experiments share a persistence boundary but require
different controls: a deterministic conflicting schedule and a real process
interruption. Their observations may be reused across children only when the exact
claim, configuration and consumer path match. WP11 must preserve independent
reproduction as unestablished; WP12 must retain the absence of a comparable second
implementation baseline until one is justified. These decisions limit the initial
epoch without cancelling the deferred claims or implying that they were tested.

| WP | Decision required after baseline reconciliation |
|---|---|
| WP04 performance | Name a workload and correctness observer before measuring; compilation duration is not service throughput |
| WP05 logic/fuzz | Reuse executed credential boundary/negative vectors; admit additional fuzzing only for a named parser/oracle gap |
| WP06 concurrency | Require a controlled conflicting schedule and durable-effect oracle; sequential idempotency tests alone do not establish race safety |
| WP07 security | Reuse proof/authority boundary controls; distinguish source, native and deployment evidence; keep sensitive details private |
| WP08 resilience | Require an instantiated dependency/fault boundary; do not infer network resilience from component tests |
| WP09 recovery | Native accepted-ID/idempotency restart and interrupted-effect tests must execute before crediting their persistence claims |
| WP10 composition | Require an actual composed consumer/effect observer and effective-authority timeline; no component-to-composition promotion |

Each unresolved scope remains under its existing child issue and maintainer owner;
no new tracker is required. WP11 independent reproduction status and WP12 comparison
remain unestablished. A second execution environment is not a second implementation
baseline, and neither provides independent approval by itself. No material-change
trigger should silently update the frozen pins or retained lock.

## Acceptance and release boundary

WP01 merge and evidence production are established. WP02 has a reviewable, validated
source/oracle catalogue. WP03 has executed credential evidence and a canonical runner,
with VTI and analysis residuals still visible. Programme #259 is not complete, and
G2–G4 are not satisfied by this report. Required repository checks, actual native
results and authorized acceptance remain separate. No upstream conformance,
production readiness, deployment-wide security/privacy, independent certification or
portfolio assurance rating is asserted.

Decision: commit-only. No release is warranted for an incomplete assessment epoch.
