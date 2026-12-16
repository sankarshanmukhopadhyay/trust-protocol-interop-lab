---
layout: default
title: Locked Engineering Baseline
nav_exclude: true
---
# DTG/VTI locked engineering baseline

WP02/#261 and WP03/#262 of [programme #259](https://github.com/sankarshanmukhopadhyay/trust-protocol-interop-lab/issues/259).
TPIL owns bounded observations and local oracle definitions. Upstream owns normative
interpretation and remediation. All specification baselines here are working drafts.

## Invariants and claim boundaries

`invariants.json` is the prioritized clause/entry-point/oracle register: 21 records,
six initially admitted executable claims and 15 explicitly deferred candidates.
The 18 handover candidates retain their identifiers. Added credential and Trust Task
claims distinguish structural chain verification from proof verification, live
revocation, authenticated presenter identity and governing action authority.
A valid VDC appointment does not grant permission. VAC chain checks likewise assume
that callers separately establish proof/status and current presenter key control.

Each admitted row names frozen normative and executable subjects, scope/preconditions,
positive, negative, boundary, indeterminate and false-success oracles. Deferred rows
have rationale, owner and reopening conditions. Structural validation cannot judge
whether all analytical mappings are adequate; the source review and limitations
remain substantive acceptance inputs.

VTI-APV-014 is a SHOULD with a governed exception under APV-022, not an unconditional
consent MUST. The thirty-day document expiry horizon comes from the pinned
VTI-OPS-028. Deployment skew is not a universal constant. No immediate revocation
latency is invented. Appendix F is informative, not an exemption or runtime result.

```sh
python experiments/dtg-engineering-baseline/validate.py
python -m unittest tests.test_dtg_engineering_invariants -v
```

With all five frozen checkouts under one directory (names `vti-spec`, `cred-spec`,
`task-spec`, `vti`, `dtg-credentials`), additionally verify HEADs, exact clause hashes
and entry symbols:

```sh
python experiments/dtg-engineering-baseline/validate.py --source-root /tmp/dtg-sources
```

## Native reproduction

Use disposable Linux with Git, Python, Rust **1.95.0**, Clippy, a C compiler,
`pkg-config` and the D-Bus development libraries. See upstream CONTRIBUTING for
additional build prerequisites. Use one or two build jobs (`--build-jobs 1` for constrained runners); VTI may need substantial disk
and compile time. Do not replace locked dependencies or disable assertions to obtain
success. Source acquisition and lock identities are recorded in the
[WP01 inventory](../../analysis/dtg-engineering-wp01-inventory-2026-11-24.md).

1. Acquire `OpenVTC/dtg-credentials` at `cbae70f8b4d3686b982e1358bf5bb389ea08a599`.
   Copy the repository-owned generated lock from
   `../dtg-engineering-inventory/locks/dtg-credentials-cbae70f8.Cargo.lock`
   into its checkout as `Cargo.lock`; the runner verifies its exact digest.
2. Acquire `OpenVTC/verifiable-trust-infrastructure` at
   `2316fbd2f64a5e33f7fff06df7efec2aec4f269c`; retain its tracked lock unchanged.
3. From a TPIL checkout run:

```sh
python experiments/dtg-engineering-baseline/run.py \
  --target credentials --checkout /tmp/dtg-sources/dtg-credentials \
  --output /tmp/credential-baseline
python experiments/dtg-engineering-baseline/run.py \
  --target vti --checkout /tmp/dtg-sources/vti --output /tmp/vti-baseline
(cd /tmp/credential-baseline && sha256sum --check SHA256SUMS)
(cd /tmp/vti-baseline && sha256sum --check SHA256SUMS)
```

Output directories must not exist. `--build-jobs` is bounded to 1 or 2; changing it affects compile scheduling, not test oracles. Commands have a default 2400-second timeout,
configurable within 1..3600 seconds. A zero-test success cannot establish test coverage.
The runner reuses WP01 command capture and records tool versions, actual runner
revision and file digest, target/lock identity, exits, timestamps, environment,
profiles and output hashes. `observations.json` is a command-observation summary,
not a new conformance schema or an Interop Case maturity promotion.

Credentials run no-default and all-features native tests, all-target Clippy, and one
mutation of the real authority depth guard. The mutation must produce a failing
named test, not a compilation failure, missing compiler or timeout. Original bytes
are restored in `finally`, the same test must then pass, and source/lock integrity
is checked again. Run only on a disposable checkout; interruption by SIGKILL cannot
execute Python cleanup, so discard that checkout after such an interruption.

VTI runs the Linux VTA `rest` profile's library tests, canonical `it` integration
modules for idempotent effects and accepted-ID persistence, and library Clippy. That
profile does not establish other transports, VTC administration, mobile or TEE behavior.
Existing integration tests inspect effect counts and reopen retained stores after
controlled shutdown. The interrupted-outcome case injects an InFlight record after
an effect and adjusts its creation time; it tests the native response to that state,
not an actual OS crash window. Those assertions, not HTTP success alone, are the
relevant evidence. Every executed test
must still be mapped to the bounded oracle; a successful suite is not blanket compliance.

Unsafe-word inventory is a source census (including comments), not confirmed unsafe
execution or a vulnerability count. Whole-workspace/platform testing, dependency
advisory/license analysis, coverage percentages, deployment secret scanning and
independent reproduction remain explicitly outside this runner. Their status must
be dispositioned in WP03 before G1; omission here does not satisfy that gate.

## Attribution correction

The existing September A/B family has separate frozen targets. Its corrected producer
checks workflow/member/manifest identity, actual checkout and capture/export agreement;
see [workflow rationalisation](../../docs/workflow-rationalisation.md). Those targets
are not substituted for the November baseline above. Historical mismatched exports
remain quarantined; new runs receive new provenance and do not relabel history.


The native baseline workflow is a separate execution class from WP01 acquisition:
it compiles and tests target code under bounded resources, retains blocked results,
and never promotes acquisition success to runtime assurance. It uses the same runner
and lock identities as the commands above. Native results are uploaded even when a
command fails; the job remains unsuccessful in that case.

The VTA library build and test execution have separate command budgets. A failed
prebuild leaves the library suite unexecuted and the baseline unsuccessful. The
VTA Clippy command follows the pinned upstream `rest` lane with `--all-targets`
and warnings denied. Earlier `--lib` lint results remain historical observations.

## Advisory graph scope

The `DTG engineering advisory graph scope` workflow reruns cargo-audit 0.23.0
against the frozen RustSec database revision and exact target locks. It captures
selected Linux dependency graphs for the credential no-default/all-features profiles
and the VTA `rest` profile, with normal/build edges. Each result records the source
revision, lock digest, database revision, raw report and graph digests, advisory
identifier, package/version and selected graph membership. CI runs parser failure
controls; the hosted workflow retains its raw inputs and output with SHA256SUMS for
30 days, including partial outputs if the job fails. The successful pinned run is
also retained under [advisory evidence](../../evidence/dtg-engineering-baseline/advisory-2026-12-16/README.md).

From a clean checkout with Rust 1.95.0 and cargo-audit 0.23.0 installed, rerun the
workflow via GitHub Actions at a fixed TPIL commit. The exact commands and graph
profiles are in `.github/workflows/dtg-engineering-advisory-scope.yml`. Preserve
the original December scan and compare the new report to it; a matching count is
not proof of matching package or advisory identities. Graph inclusion establishes
dependency membership only. Cargo features, target-specific compilation, vulnerable
API reachability, deployment configuration, exploitability, and cargo-deny policy
judgments still require a reasoned per-signal disposition in #262. Missing, changed
or unparsed scanner results fail the workflow rather than yielding a clean result.
