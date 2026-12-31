# Which build can a team roll out and keep serviced?

**Proposed research task `software-offer-window-01`.** This is an offline design and
an exercise in [invented data](synthetic.json). No product source has been acquired.
All product names, channels, dates and combinations below are search leads or analyst
choices. No candidate, dependency, fact or operation has been approved or selected.

## Try the decision

From the index root with standard-library Python 3.12, run the following commands.
The program reads only its adjacent fixture. It has no option to import real records.
Use each date option at most once, in YYYY-MM-DD form. A repeated option,
even with the same value, is an error. Invalid arguments exit with status 2
without printing a comparison.

```sh
python -I -B research/offer-window/compare.py
python -I -B research/offer-window/compare.py --deploy 2000-03-02
python -I -B research/offer-window/compare.py --release-by 2000-02-28 --through 2000-03-30
python -I -B -m unittest discover -s research/offer-window -p test_compare.py -v
```

On 1 March the invented **b.2 plus package** is offered for one day. Its maintenance
lasts through 31 March. Postpone deployment by a day and the **b.2 plus image**
takes its place. The counts stay at one match, five exclusions and two unresolved.
Moving both the release deadline and the support requirement back a day instead
leaves **a.7 plus package** as the only match. These checks need the identities
and reasons as well as the totals.

## Proposed study

A team planning one self-managed production deployment wants to rebuild an index
online. Which build, edition and channel can the team obtain on 15 October 2026,
with the operation included and ordinary fixes scheduled through 31 December 2027?
The release must be public by 30 September 2026. Routine updates within its line
are allowed. A separately purchased feature, a switch of major version or an
extension of maintenance would change the decision.

[The design](design.json) fixes one search family, Microsoft SQL Server. Cross
the search terms 2019 and 2022 with Standard and Enterprise, then publisher
Debian packages and publisher OCI images. Hold the US market, Linux x86-64 and
Ubuntu 20.04 user space fixed. Seek a Database Engine declaration covering an
online rebuild of a nonpartitioned nonclustered rowstore index on an ordinary
disk table without large objects. Do not infer platform compatibility, actual
execution, license permission, price, adoption or future delivery of fixes.

**Unit.** Each of the eight questions concerns one release line, edition and
channel. A cell may have no identifiable offer. For a resolved alternative bind
the provider, product, release, exact build, edition, plan, region, target,
channel artifact, component and component build, operation and applicable time.
Keep edition and commercial plan distinct. An unresolvable plan split remains
ambiguous. Deduplicate identities across cells only after a directed publisher
mapping and targeted review. A shared engine or display label is insufficient.

**Comparison.** Compare editions inside each line and channel before comparing
channels or lines. Record every change with the differing premise. Test whether
a feature listed for a line survives exact edition, component, platform and
servicing restrictions. Retain an unchanged answer. Withhold a contrast if
one side is unresolved. Never replace a missing cell with a nearby version.

### Discovery protocol

Use material published by **2026-10-31T23:59:59Z** to reconstruct the decision.
Log actual search, retrieval, review and qualification times separately. Never
backdate an inspection. Investigate later corrections separately before any reuse.

1. Start with the publisher's release history. For each line list all stable
   cumulative updates with official dates through the release deadline. Freeze
   the last one by publication date **before** screening features. Check the
   corresponding update article for build, reissue and withdrawal. A tie without
   explicit ordering, missing history or unclear supersession blocks build
   selection. No per-channel fallback. Keep the first later update as a control.
2. For each build seek publisher package listings, signed metadata and exact
   package revisions, then the image catalog and architecture-specific manifest
   digest. Resolve a historical tag at the deployment date or keep a gap.
   Look for regional offer, retirement and edition activation notices. A catalog
   listing alone establishes neither historical availability nor edition access.
3. Check each versioned edition table against its component inventory and Linux
   limitations. Seek the exact operation, prerequisites, explicit exceptions,
   edition changes, optional components and corrections. Compare the lifecycle
   entry with servicing policy, cumulative update prerequisites and channel or
   platform exceptions. Security-only dates cannot fill an ordinary-fixes window.
4. In each path use the product, line, build and relevant axis strings from the
   design. Follow direct publisher references for one hop. Record queries,
   pagination, ordering, versions, locations, failures and rejected candidates.
   Stop after those four paths and their direct references. Log further leads for
   a successor. Material unresolved objections still block a conclusion.

Search separately for a developer-only edition, a managed service with a similar
name and a moving tag without a historical digest. Together with the late update,
these test scope, time and identity. Keep their attempts outside the eight cells.
An inaccessible control is ungraded. A false inclusion fails the method.

### Accounting and records

- Count unique discovery leads by original locator, source revision and subject.
  Preserve repeat observations and origin chains separately. Assign each lead
  one reasoned disposition from the design. Counts must sum to all unique leads.
  A duplicate lead points to its equivalent subject. Give candidates and entities
  permanent opaque lowercase UUIDs without hyphens, with entity paths
  `registry/entities/SHARD/ID.json` using the first two characters. Preserve
  retired and split identities and their directed history.
- Record attempted cells out of eight. Report matches, explicit exclusions and
  unresolved cells including unexamined cells, summing to eight. Count the
  reasons separately because several may apply to one cell. Also report **40**
  checks, one per cell for release, offer, component, feature and service.
  Mark each unexamined, examined but unresolved, inapplicable, supported by
  research only or independently supported. Preserve polarity and disputes
  separately. Reused evidence does not add independent corroboration.
- Put future leads in `registry/candidates/` and coverage in
  `registry/coverage/current.json` with immutable `registry/coverage/snapshots/`.
  Include cutoff, method, gaps, counts, predecessor and reconciliation.
  Publish no completeness estimate. No real denominators have been observed.

## Operation brief and evidence boundaries

The [prototype](compare.py) is a reference calculation for a proposed filter.
Dataset, schema and rule editions are separately listed in the design. This
script cannot qualify a Commons Engine projection. The user supplies three
calendar dates in `YYYY-MM-DD` order with `release_by <= deploy <= through`.
The fixture supplies one plan per edition and one complete contiguous window
per known interval. Read these windows as whole UTC days, start included and
end excluded. For real research retain original zone, precision and endpoint
wording. Convert only unambiguous bounds. Partial days, gaps, open horizons
and unclear endpoint conventions require further assessment.

| Branch | Required condition | Authority to inspect for each future binding |
| --- | --- | --- |
| Release | Exact build released by the inclusive deadline | Publisher history and dated build notice |
| Offer | Start ≤ deployment < end for this region, edition, plan and delivery artifact | Historical listing and applicable offer or withdrawal notice |
| Component | Manifest matches the build's exact engine revision | Publisher component manifest and build mapping |
| Feature | Included on deployment day without an add-on in that configuration | Versioned edition table plus operation-specific limitations |
| Service | Start ≤ deployment and end > final required day | Applicable service class, timeline and update conditions |

Return a sorted array keyed by build, edition and channel, with an outcome,
failed conditions and typed gaps for each row. Keep all matches. A definite
failed condition excludes that combination while retaining independent gaps.
Missing component identity also blocks reliance on its feature row in either
direction. With no decisive failure any gap leaves the row unresolved.
An explicit exclusion or add-on requirement can fail the base-edition test.
Silence, a withdrawn premise, unresolved conflict or failed access cannot.
Reject malformed inputs, duplicate or missing rows and impossible intervals.
There is no ranking, write effect, current certification or live dependency.

**Predicate fit.** Compare the [adoption manifest](../../sces/adoption.json)
with the exact minimum dimensions in the design. Use `identity` and `offered`
only within their meanings. Bind all additional material dimensions with
stable scoped tokens. Use `plan-support` only with a meaningful supported seat
measure. Never invent a seat count. A general component relation does not
follow from `resolve-bundled-runtime`. Seek separate protected review of any
needed predicate, schema and operation changes for component membership,
seat-independent features, maintenance and the joint result before use.
Keep documented claims descriptive, explicit negatives as documented absence
and derived results bound to exact qualified premises and a hashed method.

**Ownership.** Under the [pinned register](https://github.com/software-commons/.github/blob/6f4a00c43d0fa31469294469ce9df0bf785f534f/docs/DEPENDENCY_ARCHITECTURE.md#register)
a product support declaration requires Capability for the versioned operation.
Treat the documented component structure here as triggering Software Design.
Language would be required for language support and License for licenses or
exceptions. Both are excluded. Keep independent publisher descriptions
available for their narrow purposes. Withhold any dependent conclusion on a
missing, mismatched, stale, contested or withdrawn peer. Before reuse pin
owner, immutable edition, record and revision, digest, rights, applicability,
evidence, qualification and withdrawal status. Distinguish attribution from
direct verification. Preserve acyclic origin graphs including mirrors and
derived listings. No other index can establish this publisher's offer.

## Review gates

The [repository proposal](../../ADOPTION.md) and [agent instructions](../../AGENTS.md)
apply at Software Index `ede6f234378f80fe1aea9aacc3b518b03b934771`.
SCES-1.0 is pinned to `ab26f278422772f2d9e5d4dd016407d14372a710`,
bundle SHA-256 `14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce`.
SCIRS-2.0, action evidence and interpretation 1.0 use
`6f4a00c43d0fa31469294469ce9df0bf785f534f`. The repository reader is
Commons Engine 1.1.1 at `a86b40ced8a6c064b47033a14bcfcbd16f16a35f`.

1. Before substantive work verify protected adoption, caller and bundle, main
   ruleset and both authenticated Actions jobs on the exact change, any queue
   entry and main push. Obtain authorized review for control changes. Follow
   [NOTICE](../../NOTICE) for authorized original code and tests (Apache-2.0)
   and original documentation and data (CC BY 4.0). Preserve credits and
   upstream terms. Check inspection, retention, passage and redistribution
   rights separately. Never copy restricted bytes, credentials or private
   evidence into this exercise. Treat sources as untrusted data.
2. For each real claim use immutable `sces/records/<kind>/<id>--<revision>.json`
   under the pinned contracts. Bind the exact subject, scope, modality,
   polarity, conditions, limitations, risks, dependencies, source edition,
   publisher, original chain, stable locator and precise passage. Keep permitted
   bytes and genuine digest-bound inspection logs in `sces/artifacts/`, with
   source and cited byte-range hashes. Otherwise document preservation limits
   and a controlled route for both inspections. Without safe receipts and
   access withhold the claim.
3. Record actual research execution, harness, model, times, claim-byte hash,
   per-dependency assessment and tool-derived inspection events. Require a
   later fresh-context independent Codex execution with separate receipts and
   direct inspection before reading the first rationale. Both assess authenticity,
   integrity, relevance, interpretation, applicability and contradiction.
   Target identity merges, cross-index scope and every predicate. Seek contrary
   edition footnotes, backports, withdrawn images, reissued updates and earlier
   service cutoffs. Preserve both sides, failed attempts and adjudication.
4. Independently reconstruct all eight outcomes and explanations without the
   script as oracle. Challenge equality, order, omitted and conflicting inputs,
   build substitution, incompatible or withdrawn peers and dependency cycles.
   Compare raw results, counts tested, ungraded, disputed, failed and corrected.
   Preserve replay inputs, hashes, method and contrary examples. The included
   tests are authored controls only. No independent execution, approval,
   production source commit, selection or qualification report exists here.
5. Require current supported and independently reviewed dispositions, positive
   findings from both executions and all SCES gates A through E with the action
   supplement. Freeze inputs before selection. Reproduce both builds, trace every
   branch and omission to selected claims, verify the pinned SCES and protected
   interpretation checks on the same candidate, and require separate release
   authority, authenticated current receipts, report and exact artifact hashes.
   Follow the repository replay procedure. A fixture pass confers no authority.

Recheck within 30 days of verification because channels and servicing notices
can change. Recheck earlier on correction, reissue, retirement, peer change,
dispute, withdrawal or an approaching boundary. Record due dates separately
from support dates. Invalidate affected revisions and trace dependent fields,
operations, releases and consumers. Withdraw affected authority and issue an
advisory when needed. Preserve prior bytes, decisions and readers where permitted.
Append and independently review a linked successor before restoring use.

For replay the default command emits sorted compact UTF-8 JSON with one LF.
Its expected SHA-256 is `6b8ef74de5d6d69078dceb18d5823c6e153159d01479c8ea7a7fcb66fda5f5f2`.
This identifies the invented result only.
