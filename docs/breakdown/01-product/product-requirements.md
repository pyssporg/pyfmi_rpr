---
id: REQ-001
type: requirement
title: Product requirements
summary: The externally checkable promises a pyfmi_rpr build must satisfy, each owned by one capability leaf.
date: 2026-12-02
status: current
---

# Product requirements

## Purpose

The integrator or maintainer uses this node as the product-level requirement
envelope; without it, use cases and capabilities can drift without a shared
acceptance bar.

---

The product must deliver three externally checkable promises; each is owned by
one capability leaf, and `EVAL-001` accepts a build only when all three hold.

| Requirement | Promise | Owner |
| --- | --- | --- |
| Build entry | A caller can build the bundled RPR entity FMU through one supported Python or CLI entry point, with no architecture or part argument. | `CP-001` |
| Payload representation | A Python caller can construct, validate, deterministically encode and strictly decode RPR payloads without running `protoc`. | `CP-002` |
| Artifact contract | The built FMU is FMI 2.0 Co-Simulation with `entityState` inputs, `peerState` outputs, deployment parameters and the schema for that build. | `CP-003` |

The requirements are not a second specification: the table states the shared
acceptance shape, while each owning leaf states the promise and `CP-004`,
`CP-005` and `CP-006` show the actor-visible paths. A build that satisfies one
row but fails another is not acceptable.

The product boundary is also a requirement: no arbitrary architecture
ingestion, runtime bridging, transport ownership, scheduling or `pysos_*`
dependency. That boundary is owned by `INFO-001` and must remain true when the
three capability promises are met.
