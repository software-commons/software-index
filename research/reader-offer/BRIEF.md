# Does a named operation meet the requested capability?

**SW-READER-01, engineering plan 1.** Provisional, offline and targeted.
Source inspection and the earlier Capability experiment informed this plan.
Freeze these comparisons before the first run. The discovery cutoff is
2026-12-31T08:24:39Z. This exercise creates no registry or selection.

## Question and scope

Can a user rely on the operation name, the reader version or the presence of
a wheel to identify the requested effect? Compare Python API calls on one
synthetic project, with different rule declarations and external inputs.
Keep provider namespace software-commons, project commons-engine, distribution
software-commons-engine, exact source and artifact, CPython 3.12, host and
configuration separate. Use [the local adoption](../../ADOPTION.md) at
a1d1201a3c91840f92273b2779250090ca6e2e96. The repository reader remains
1.1.1. Run 1.2.1 as a separate comparison only.

- SCES-1.0 at ab26f278422772f2d9e5d4dd016407d14372a710, bundle
  14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce.
  SCIRS-2.0, action review and interpretation 1.0 at organization commit
  6f4a00c43d0fa31469294469ce9df0bf785f534f.
- Use the two candidate definitions from CAP-RELATIONS-01 revision 1 in
  Capability Index at 17c1d2504c16b5e6078d8d5a280e96eec5f6b873. Bind
  operation, variant, profile, revision, inputs and expected effect. They
  inform these checks as provisional descriptions. Only the governing
  profile and schema can settle requirements.
- Compare Git modules at a86b40ced8a6c064b47033a14bcfcbd16f16a35f and
  470fb88751e9dc857f0b447f59bbc6a450b6377a with a local 1.1.1 build and
  the 1.2.1 release digest respectively. Check the complete distribution
  digest and compare all Python module bytes before import. Compare raw
  discovery and responses within version, preserving discrepancies.
  Package and source are related, as are the two releases.

## Expected results

Use a string id of `ship`. In the synthetic `needs` graph, ship requires
verify and build. Verify requires audit. Use an unrelated `consult` link
from ship to an external record also named build. Each configuration requests
both the direct and closure effect. Hold the direct request's local name
`show` and the closure request's name `prepare` constant. Check discovery,
operation kind, declared relation, evidence and observed value separately.

| Configuration | Direct demand at show | Local closure demand at prepare |
| --- | --- | --- |
| local | needs, two local targets with details in either order | needs, build then audit then verify |
| renamed | show absent even though another name exposes traverse | same rooted order |
| repurposed | show now means dependencies | prepare now means traverse |
| exact | consult, resolve only the pinned peer build | same rooted order |
| missing | consult, unresolved despite the local build | same rooted order |
| different | consult, same peer id and edition but changed bytes, unresolved | same rooted order |
| withdrawn | consult, retain withdrawal even if the id resolves | same rooted order |
| disputed | consult, flag conflicting peer evidence | same rooted order |
| blocked | consult, as for exact | withdrawn operation, withhold its result |

Predict a disagreement on exact rooted order in 1.1.1 from the inspected
implementation. A valid precedence order can fail that stricter demand.
Grade the exact effect where the declared operation and premises permit.
Otherwise record the specific reason for withholding a comparison. Retain
responses even if the requested effect differs. Predict no approval. Keep
every product support declaration withheld independently of call results.

## Limits and follow-up

No search beyond these local public revisions and supplied wheels. Inspect
publisher documentation for the exact version separately from implementation
behavior. Record local Git rereads, hashes, observations and limitations.
They cannot establish original acquisition, current corrections or external
authenticity. Do not redistribute upstream files. Apply [NOTICE](../../NOTICE).
No testing of installs, command lines, other platforms, pricing, language
support, licenses, components, plans, seats, regions or offer windows.

Independent work would require protected adoption, exact owner releases and
claim revisions, usable rights, active evidence and an applicable predicate.
Obtain genuine capture logs before any material claim. A fresh execution
must reopen sources before reading the rationale, challenge both meanings of
order, variant substitutions, applicability, shared lineage, omissions and
withdrawals, then recompute outcomes and preserve separate receipts. Resolve
disputes and pass gates A through E and protected interpretation review on
the same candidate before seeking separate publication authority. Reassess
on corrected sources, policy, revisions, configuration, peer status, rights
or withdrawal. Preserve old bytes and decisions for historical replay. No
current qualification, independent review or validity period is assigned.
