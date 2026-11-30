# Consolidate hosted coverage and harden local exact-revision gate

Base 201e0c89c24d0712afb7e0faaeea67218442a683. Local candidate only.

## Goal and scope
Remove one duplicate Python 3.11 full-suite execution by placing the
existing coverage run and artifact in the required test job. Preserve
85% floor, required test/symbol-catalog names, events, permissions,
compatibility versions, package and container checks. Increase only test
timeout to 20 minutes; keep quality typing under the public hash lock.
Extend the local gate from six to ten checks, record integrity and
durations, refuse visible dirty trees and receipt overwrite.
No application behavior, dependencies, branch rule, deployment,
source rights or authority change. No paid usage or CI dispatch.

## Impact and acceptance
| Surface | Change | Verification |
| --- | --- | --- |
| ci.yml | move coverage and artifact | structural comparison, hosted matrix pending |
| quality.yml | locked typing install | preserve package/container jobs |
| local_quality_gate.py | schema 2 and exact revision checks | focused mocked and real gate |
| test_local_quality_gate.py | failure and integrity regressions | full pytest |
| docs | current procedure and limits | catalog, atlas, evidence, capabilities |

Original isolated OPT02 structural validation rejected ten mutations.
OPT03 isolated validation passed 21 mocked tests and a small Git fixture.
Hashes of candidate patches and source artifacts were checked before
application. Local full gate and hosted checks require new exact-head
evidence. No measured runner saving yet. Moving coverage may increase
required-check latency even if total runner work falls. The quality job
keeps its name; external artifact consumers must use CI workflow.
Rollback: revert these focused workflow/gate/doc changes. Old receipt
schema remains historical; no rewrite or reinterpretation of old passes.
Inventory is informational, not installed-file attestation. No hostile
sandbox or hard descendant termination guarantee. Do not publish or
merge without coordination with active review work.
