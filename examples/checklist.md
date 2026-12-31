# When could a team start its review?

A team has 12 seats and wants the plan listing to include export.
It can review either of two regions. Its procurement policy might require
a matching list schedule. Separately, its caller must satisfy an anonymous
contract for batches from 1 through 100 items with a unique effect.
Which days pass every requested check?

**North has 30 such days if the caller has write permission and the team
requires the schedule.** Remove the schedule requirement and both regions
have 85 days. A read-only caller fails the separate contract.

| Region | Caller | Listing and offer | Also require contract | Also require contract and list |
| --- | --- | --- | --- | --- |
| North | Write | [5,90) | [5,90) | [5,35) |
| South | Write | [5,90) | [5,90) | None |
| Either | Read only | [5,90) | None | None |

These are synthetic checks. Each interval includes its first day and
excludes its end. The exercise assumes a shared day counter and matching
plan and region labels across the Software examples. The contract is a
separate screen. Its operation is unnamed. It supplies no definition of
export, product mapping, permission grant or evidence of actual execution.
Product support stays withheld, even for a row with four true answers.

## Try the boundary

Use the [local setup](../ADOPTION.md#records-and-replay) with Python 3.12.
From the Software Index root in a POSIX shell, set `READER` and `CAPABILITY`
to the absolute paths of trusted local checkouts of [Commons Engine][engine]
and [Capability Index][cap]. The first example runs without a Capability
checkout. Its local results remain available and its contract is missing.

~~~sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = a86b40ced8a6c064b47033a14bcfcbd16f16a35f
export PYTHONPATH="$READER"
python -B examples/checklist.py
test "$(git -C "$CAPABILITY" rev-parse HEAD)" = 17c1d2504c16b5e6078d8d5a280e96eec5f6b873
python -B examples/checklist.py --capability "$CAPABILITY"
python -B examples/checklist.py --capability "$CAPABILITY" --day 35
python -B examples/checklist.py --capability "$CAPABILITY" --seats 13
python -B examples/checklist.py --capability "$CAPABILITY" --items 101
python -B examples/checklist.py --capability "$CAPABILITY" --withdrawn apply-list-schedule
python -B examples/checklist.py --capability "$CAPABILITY" --day 8 --dispute satisfy-contract --json
python -B -m unittest discover -s tests -v
python -B tests/check_checklist_peers.py "$CAPABILITY"
~~~

Day 35 still has an [offer](../fixtures/offered/knowledge.json).
The [list schedule](../fixtures/apply-list-schedule/knowledge.json)
for monthly, tax-included `cr` in north stops before that day.
It has no release field. It cannot establish a quote or price paid.
Seat 13 fails the [listing](../fixtures/plan-support/knowledge.json)
while the contract stays unchanged. Item 101 fails the [contract][contract]
while the listing stays unchanged. Compare `--release 2.2`, `--plan basic`
or `--operation import` to challenge the default team plan at release 2.1.
A mismatch with the one example cannot rule out other offers.

## Inspect the checks

The [program](checklist.py) checks each file against its fixed raw SHA-256
before parsing it. Only the local Engine executes operations. The complete
run has 367 requests. It checks 91 days in two regions for the offer and
the schedule, plus one listing and two caller profiles. A single day has
seven requests. Each request runs once per report and supplies every
checklist that uses it.

In JSON, follow `listing`, `contracts` and each region's `calendar` into
`calls` by reference. Each call includes its inputs, reasons and full
available Engine answer. Use the operation name to find the file pin,
owner and canonical identity under `documents`. The last command producing
JSON above disputes the maximum. The read-only case still fails the write
requirement. It retains both `conflicting` and `false`.

Only explicit true answers with unqualified fixture status count here.
An empty interval list means no confirmed overlap in the days checked.
Inspect the reasons to separate negative checks from missing evidence.
Use `--stale` or `--withdrawn` with any document name to simulate a hold.
The dependent answers become unavailable. Other documents still run.
A changed edition or any other byte change also withholds the affected
input. No check here establishes freshness, authority or scientific validity.

Credit Software Commons Software Index contributors, Software Commons
Capability Index contributors and the Commons Engine contributors.
Retain the License Index attribution in the Engine notice. This example summarizes the linked synthetic records
and adds a separate comparison. Keep [our notice](../NOTICE), the
[Capability notice][cn], the [Engine notice][en], individual credits
and applicable terms, including [CC BY 4.0][by].

[engine]: https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f
[cap]: https://github.com/software-commons/capability-index/tree/17c1d2504c16b5e6078d8d5a280e96eec5f6b873
[contract]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/fixtures/satisfy-contract/knowledge.json
[cn]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/NOTICE
[en]: https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/NOTICE
[by]: https://creativecommons.org/licenses/by/4.0/
