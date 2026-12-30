# Software Index review proposal

The [charter](README.md) defines the scope. This first adoption has no predecessor selection.
Require protection of main, observed SCES validation and Domain fixtures jobs and authenticated
review of gate changes before substantive research. Terms for original material remain open.
This proposal establishes no external facts or product qualification.

## Scientific review

Publisher release archives, plan schedules, availability notices and deprecation histories are the starting points. Check exact editions and corrections.
Scope predicates to the dimensions in [the manifest](sces/adoption.json).
Documented claims require official documentation. Limit normative claims to governing
text and reported claims to the original study. Derive results from exact qualified
premises. Retain failed and disputed cases and seek independent counterevidence.

Distinguish the same release across regions, retired plans and feature add-ons. Separate an offered capability from an observed outcome.

## Proposed operations

- [offered](fixtures/offered/knowledge.json) — Match exact release, region and plan inside a half-open offering interval measured in days from the scenario epoch. The conflict case disputes `end`.
- [plan-support](fixtures/plan-support/knowledge.json) — Check a listed capability and seat ceiling under a specific plan and release. This assumes an independently resolved capability definition. The conflict case disputes `operations`.
- [match-product](fixtures/match-product/knowledge.json) — Resolve a product in its provider, type and package namespace. Display names may coincide. The conflict case disputes `provider`.
- [link-editions](fixtures/link-editions/knowledge.json) — Join a store edition to a desktop edition only for the publisher's exact directed cross-reference and its half-open validity window. The conflict case disputes `desktopEdition`.
- [trace-transfer](fixtures/trace-transfer/knowledge.json) — Link a package across namespaces only when both maintainer endpoints and namespaces match a recorded transfer. The first transferred release is inclusive. The conflict case disputes `nextOwner`.
- [accept-compiler-evidence](fixtures/accept-compiler-evidence/knowledge.json) — Screen evidence for the shipped compiler build, language edition, full support level and complete test scope. Passing this screen alone cannot certify conformance. The conflict case disputes `edition`.
- [resolve-bundled-runtime](fixtures/resolve-bundled-runtime/knowledge.json) — Check the runtime component and build against the manifest for the named suite release. A matching suite label alone gives no component version. The conflict case disputes `componentRelease`.
- [match-toolchain-build](fixtures/match-toolchain-build/knowledge.json) — Require the complete compiler, linker and assembler build identities for this bundle and target. A substituted component changes the toolchain. The conflict case disputes `linker`.
- [apply-list-schedule](fixtures/apply-list-schedule/knowledge.json) — Use the list schedule only for its plan, region, currency, tax basis and billing period inside the half-open offer window. This cannot establish a price paid. The conflict case disputes `taxBasis`.

The supported state models a premise inside a synthetic fixture only.
Source is SHA-256 of the compact, sorted JSON array containing the records array
and the sole operation definition, without a trailing newline. Recheck each premise
on correction, new edition, dispute, expiry or withdrawal.

## External scope

- Capability (R) for version-scoped capability declarations.
- Language (C) for implementation languages or language support.
- License (C) for licenses and exceptions.
- Software Design (C) for product claims a documented component structure.

R applies to the named combined output. C applies only when its condition is invoked.
Check the owner, edition, record revision, digest, rights, evidence and applicability
before using a peer. Missing or withdrawn premises withhold the dependent conclusion.

## Records and replay

Allocate opaque lowercase UUIDs without hyphens once. Use registry/entities/SHARD/ID.json
with the first two characters as SHARD. Retain prior IDs and directed changes.
Record leads in registry/candidates/, cutoffs and dispositions in registry/coverage/current.json
and immutable snapshots in registry/coverage/snapshots/. Store domain schemas in schemas/domain/,
plans in research/, SCES revisions in sces/records/ and permitted bytes in sces/artifacts/.

Use SCES at the [protected baseline](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710)
and the [SCIRS standard](https://github.com/software-commons/.github/tree/6f4a00c43d0fa31469294469ce9df0bf785f534f).
Use Python 3.12 with pinned SCES requirements and Commons Engine 1.1.1 at
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f`. With POLICY and STANDARD pointing to those checkouts
and BASE_SHA set to the trusted parent, run these commands in a POSIX shell.

```sh
python -I -B "$POLICY/tools/sces/validate.py" --repo . --base "$BASE_SHA" --repository software-commons/software-index
python -B -m unittest discover -s tests -v
for p in fixtures/*/; do
  python -B "$STANDARD/tools/qualification/knowledge.py" "$p" "${p}cases.json" --fixture
done
```

For a real selection freeze the source in an earlier commit, bind the exact report to
the protected knowledge workflow and replace the bootstrap restriction with active
selection verification. Require separate research, independent review and release
authority. Keep prior reports and reader pins available for historical replay.
