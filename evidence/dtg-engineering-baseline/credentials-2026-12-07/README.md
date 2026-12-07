---
layout: default
title: Credential Native Evidence
nav_exclude: true
---
# Credential native evidence — 7 December 2026

Subject: standalone `OpenVTC/dtg-credentials` at
`cbae70f8b4d3686b982e1358bf5bb389ea08a599`; retained generated lock SHA-256
`005ac82537244c460d47450bacdcdb553c6526d8595f64ff6320cc37daf41572`.
VTI's registry package with the same version string is a separate subject.

| Artifact | Purpose |
|---|---|
| [Local observations](observations.json) | Commands, exits, counts, source/lock and runner identity |
| [Local native archive](native-evidence.zip) | Complete observations/logs/metadata plus internal SHA256SUMS |
| [Local archive digest](archive.sha256) | Outer SHA-256 |
| [Hosted observations](hosted-observations.json) | Same runner in hosted Linux, distinct execution identity |
| [Hosted archive](hosted-evidence.zip) | Exact Actions artifact bytes |
| [Hosted archive metadata](hosted-archive.json) | Run/artifact identity and digest |
| [Coverage summary](coverage-summary.json) | Scope, command, source-file line counts and raw digest |
| [Compressed coverage JSON](coverage.json.gz) | Original coverage bytes, without rewriting their contents |

Both native runs executed 209 no-default and 232 all-features tests including doctests,
all-target Clippy with warnings denied, a real verifier-depth mutation and the restored
positive control. Counts overlap between profiles. A killed mutation means the named
test actually failed; compiler failure, timeout or missing tools cannot count.

The hosted runner revision names the PR merge checkout, while its artifact metadata
names the PR head. These are intentionally distinct. The executed runner's file digest
matches the retained runner source and is checked by the repository tests. These are
author-controlled executions, not independent reproduction or acceptance.

To verify an archive, check its outer digest, unzip it in a new directory and run
`sha256sum --check SHA256SUMS` there. The repository test reads archives without
extracting them, rejects modified observations under an unchanged manifest and checks
subject, lock, runner and executed controls. To inspect coverage, decompress
`coverage.json.gz` and compare SHA-256 with `coverage-summary.json`. Its branch counters
were not instrumented; they do not establish zero branch coverage.

Use the [reproduction guide](../../../experiments/dtg-engineering-baseline/README.md).
Evidence supports the bounded structural credential-verifier claims only. Hashes
establish copy identity, not execution authenticity, deployment security, current
permission, upstream conformance, privacy or independent certification.
