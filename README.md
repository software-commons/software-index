# Software Index

Software Index is intended to identify available products and the capabilities actually offered in each configuration. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

This repository is in preparation for development. The descriptions and examples below describe intended scope; they do not assert that a dataset, implementation, research result, qualification process, or release exists.

## Purpose

Identify available products and the capabilities actually offered in each configuration. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown. Software Commons can reuse that reference across domains; engineers can use it to make decisions without conflating different meanings or contexts.

## Information coverage

The intended inventory includes: Applications, libraries, services, plugins, compilers, runtimes and toolchains as products. Include providers, releases, editions, plans, dependencies, support periods, declared limits, regional price schedules, availability and commercial terms. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes release archives, package catalogs, official product manuals, pricing schedules, deprecation notices and scoped verification.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Two plans of one product may have different user limits, support windows, and availability.
- A capability offered only by an add-on cannot be assumed available in a base edition.

## Scope and ownership boundaries

Own the product, plan and release once. Integration owns compatibility edges. Observation owns measured outcomes and adoption. Hypothetical products belong only to the scenario. References to entities governed elsewhere should identify the owner and immutable release or revision; they do not transfer authority. Distinguish an external source citation from a cross-index data dependency.

## Dependencies

Required inputs apply to the named cross-index output at the proposed scope, not to all independent research. Conditional inputs become necessary for the specific assertion or question that activates them. An external source can be consulted without requiring a Commons release.

### Required upstream data

- [capability-index](https://github.com/software-commons/capability-index) — version-scoped capability declarations.

### Conditional upstream data

- [license-index](https://github.com/software-commons/license-index) — licenses and exceptions.
- [language-index](https://github.com/software-commons/language-index) — implementation languages or language support.

### Independent external evidence

Release archives, package catalogs, official product manuals, pricing schedules, deprecation notices and scoped verification.

### Direct downstream consumers

- [runtime-index](https://github.com/software-commons/runtime-index) — engine product and release.
- [integration-index](https://github.com/software-commons/integration-index) — exact products, releases and plans.
- [observation-index](https://github.com/software-commons/observation-index) — product, price paid, adoption or benchmark.
- [software-atlas](https://github.com/software-commons/software-atlas) — actual alternatives.

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. This charter does not claim those controls have already been implemented or passed.

## Relationship to Software Atlas

[Software Atlas](https://github.com/software-commons/software-atlas) is intended to use independently versioned knowledge to compare existing alternatives and evaluate opportunities for improvement. For example, two plans of one product may have different user limits, support windows, and availability. Atlas would combine the applicable evidence with a user's requirements and scenario, retaining uncertainty rather than treating this example as a finding.

## Related repositories

- [capability-index](https://github.com/software-commons/capability-index) — Define what a solution must be able to do in terms that demand and supply can share.
- [license-index](https://github.com/software-commons/license-index) — Resolve which license text, exception and qualified terms apply to an identified license.
- [language-index](https://github.com/software-commons/language-index) — Describe languages, dialects and editions and the conditions under which features hold.
- [runtime-index](https://github.com/software-commons/runtime-index) — Identify versioned execution targets for comparing implementation behavior.
- [Software Commons governance](https://github.com/software-commons/.github) — shared mission, policies and standards.
