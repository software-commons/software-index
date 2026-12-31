# Does the reader expose the operation I need?

**Provisional engineering study SW-READER-01. Product support withheld.**
For a caller interested in immediate links, start by checking the document's
declared operation kind and relation. For prerequisites, check the exact order
as well. On our small project both reader versions returned all the prerequisites.
Only 1.2.1 finished the first branch before it started the second.

The [plan](BRIEF.md) separates two questions from
[Capability Index](https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/research/relation-contracts/README.md#L19-L44).
**Direct** means one hop with resolution and link evidence. **Closure** means
all local prerequisites in sorted depth-first order from the requested root,
prerequisites first, root omitted. We use the proposed rooted reading of
[interpretation 1.0](https://github.com/software-commons/.github/blob/6f4a00c43d0fa31469294469ce9df0bf785f534f/docs/standards/INTERPRETATION_1.md#L19-L23).
A traversal starting at the smallest reachable identifier can still satisfy the
weaker precedence test. No independent Capability definition is admitted here.

## What happened on one project?

Ship requires build and verify. Verify requires audit. Ship also consults a
separate project's build. Each configuration calls `show` for direct links and
`prepare` for prerequisites, with `{"id":"ship"}`. Both names are local to
the synthetic document. The same checks ran on Git modules and a wheel for
each version.

| Configuration | Direct request | Local prerequisite request |
| --- | --- | --- |
| local | Local build and verify, both resolved | Ordered list |
| renamed | The name failed. Discovery still listed traverse under inspect. | Ordered list |
| repurposed | Got dependencies | Got direct links |
| exact | Resolved external build | Ordered list |
| missing | External build unresolved | Ordered list |
| different | Same peer name and edition, different digest, unresolved | Ordered list |
| withdrawn | Resolved external id, status unresolved | Ordered list |
| disputed | Resolved external id, status conflicting | Ordered list |
| blocked | Resolved external build | Withdrawn operation, null value |

**Seven of eight returned lists per run qualified for the order comparison.**
The eighth came from `show` in the repurposed configuration. That call asked
for direct links, so we counted it as a wrong operation kind. The seven
`prepare` lists used the same graph under different conditions.
In 1.1.1 they read `audit, build, verify`. In 1.2.1
they read `build, audit, verify`. Build precedes verify alphabetically. Starting
at ship therefore finishes build before reaching audit. This is one counterexample,
without a shared prerequisite. It gives no prevalence estimate.

Of 18 calls per artifact, three direct answers matched the full expected
targets and seven lists were compared for order. Eight requests were set
aside for the requested effect because of an absent name (one), wrong kind
(two), missing or mismatched reference (two), withdrawn or disputed peer
(two) or withdrawn operation (one). Retain those cases when assessing
configuration. All 18 were checked for their expected behavior. Each run
gave 12 unqualified responses, four unresolved, one conflicting and one
unsupported name. No approvals were supplied. All four runs together made
72 calls. Source and wheel responses and discovery were identical within
each version.

The **exact**, **missing** and **different** configurations use the same
project bytes. Only the supplied reference changes. A local record named
build cannot replace the missing peer. In **withdrawn** and **disputed** the
project instead pins the changed peer exactly. Both readers returned its
label with `resolved` true and an empty unknown list. The evidence trace and
overall status still blocked reliance. Check both, even when the name and
value look right. The external peers are synthetic controls. They do not
stand in for a Capability Index release.

## What can Software Index infer?

| Material | Limited use here |
| --- | --- |
| [1.1.1 interface](https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/README.md#L38-L39) | Describes reference inputs, discovery and invocation. Those passages leave the exact rooted order open. Its [build instructions](https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/README.md#L18-L20) concern local builds. |
| [1.2.1 interface](https://github.com/software-commons/commons-engine/blob/470fb88751e9dc857f0b447f59bbc6a450b6377a/README.md#L71-L82) and [release note](https://github.com/software-commons/commons-engine/blob/470fb88751e9dc857f0b447f59bbc6a450b6377a/releases/1.2.1/README.md#L5-L13) | Describe rooted ordering for this reader. The compatibility note compares against 1.2.0. Keep its scope separate from the 1.1.1 comparison here. |
| Pinned modules and distributions | Permit this bounded Python API check. The older wheel is a local historical build. The newer one matches the [committed release checksum](https://github.com/software-commons/commons-engine/blob/470fb88751e9dc857f0b447f59bbc6a450b6377a/releases/1.2.1/SHA256SUMS). No installer or distribution service was tested. |

Under [the adopted guidance](../../ADOPTION.md#external-scope), a versioned
product declaration requires Capability. The cited descriptions remain
provisional. We have no admitted product offer, offer window, region, plan
or seat evidence. Leave both `offered` and `plan-support` unused. A
seat-independent predicate would need review. No inference about purchase,
availability, conformance, current distribution or general feature absence
follows. Observe the separate gates for language, license or component claims
if scope expands. A missing, mismatched or withdrawn required binding must
withhold the dependent conclusion. No selection or reader pin changes here.

## Repeat offline

Use CPython 3.12, Git and a parent directory `ROOT` containing local public
repositories `.github`, `commons-engine`, `capability-index` and
`software-index` with the commits in [sources.tsv](sources.tsv). Use a Git
version supporting `GIT_NO_LAZY_FETCH` and complete local objects. Run from
Software Index in a POSIX shell. Substitute the actual parent for ROOT.

```sh
p=research/reader-offer
python -ISB "$p/study.py" ROOT 1.1.1
python -ISB "$p/study.py" ROOT 1.2.1
python -ISB "$p/test_study.py" ROOT
```

These commands need no wheels. The wheel comparison is skipped until one
or both exact artifacts are supplied. Set `OLD` and `NEW` to their full paths.
To check only the release wheel, omit the local wheel argument.

```sh
python -ISB "$p/study.py" ROOT 1.1.1 --wheel "$OLD"
python -ISB "$p/study.py" ROOT 1.2.1 --wheel "$NEW"
python -ISB "$p/test_study.py" ROOT --local-wheel "$OLD" --release-wheel "$NEW"
```

The [probe](study.py) checks the source map, then reopens local Git blobs
without working-tree imports. It checks the exact wheel filename, SHA-256
and every Python module against Git before importing a temporary copy.
Each run uses one isolated process. A failed pin stops the run without a
comparison. The historical wheel digest is local to this exercise.

| Version and exact wheel name | Required SHA-256 |
| --- | --- |
| software_commons_engine-1.1.1-py3-none-any.whl | `f4002eb944e1aea346027a8c85a0a3a2dfbf8bf2325229259da65c56ad1cee47` |
| software_commons_engine-1.2.1-py3-none-any.whl | `23348dcad9fa1f8ce1faef6c4f9ee45b66bfba6e9c6c187ba6f30594338b65b1` |

The JSON report preserves declarations, requests, document and reference
identities, discovery, responses, evidence, errors and comparisons.
Each synthetic configuration is isolated. Its source digest covers the
document before adding `source`. Digests use compact sorted UTF-8 JSON with
one LF. The following stdout hashes cover the Windows CPython 3.12.16 runs
on 2026-12-31 from 08:28:47 through 08:28:52 UTC. Other environments may
change the report's host fields.

| Version | Import | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| 1.1.1 | Git | 49189 | `078caa296fe407b049b75de126f609e00a8c4e3bb37716d3cec70b94fa4e7cf7` |
| 1.1.1 | local wheel | 49251 | `2b6ee37afed47fdcddf77e4ee760127843adc614e9e3d59db11a7b6d029d71e0` |
| 1.2.1 | Git | 50336 | `cc23afe2921e77d991fde41f56fcade5eb5743546345fa77ddc204da364d8e94` |
| 1.2.1 | release digest | 50401 | `eee68a85811403125dc80e81f4db5060982cb44988f693c3001e8aec66464a0a` |

## Provenance

The source map records local blob rereads, inclusive one-based lines,
zero-based half-open byte spans and SHA-256 over the files and spans.
Repository names are under software-commons. Times describe local reads.
No acquisition receipt, independent assessment or current status check is
implied. The [tests](test_study.py) are authored checks.

Credit Software Commons Software Index, Capability Index and Commons Engine
contributors. The descriptions here summarize their named revisions. See
[Capability Index NOTICE](https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/NOTICE),
[Engine attribution](https://github.com/software-commons/commons-engine/blob/470fb88751e9dc857f0b447f59bbc6a450b6377a/ATTRIBUTION.md),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and our
[NOTICE](../../NOTICE). Keep the original licenses and notices with the
source and wheels, including License Index credit. None are redistributed
by this study.
