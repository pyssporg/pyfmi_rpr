---
id: CP-003
type: capability
title: Built FMU
summary: "The RPR entity FMU an integrator receives: FMI 2.0 Co-Simulation interface, payload, and the schema that travels with the build"
date: 2026-12-02
status: current
---

# Built FMU

## Purpose

An integrator or master uses this node to know the artifact boundary it may
depend on, so it does not assume a fixed file set or a caller-chosen
architecture.

---

The artifact is an FMI 2.0 Co-Simulation FMU named `RprEntity.fmu` by default.
It exposes `entityState.*` inputs, `peerState.*` outputs and the `transport`,
`local_address` and `peer_address` parameters. The artifact is always the
bundled RPR entity; no caller-chosen architecture or part is part of the
product. `CP-001` owns the build entry point and `CP-002` owns the Python
payload representation.

| Part | Contract |
| --- | --- |
| Kind | FMI 2.0 Co-Simulation. |
| Default name | `RprEntity`; the build may replace it through `CP-001`'s entry point. |
| Inputs | `entityState.*` — the state this entity publishes. |
| Outputs | `peerState.*` — the state received from peers. |
| Parameters | `transport`, `local_address`, `peer_address`. |
| Payload | `rpr.v2.PhysicalEntity`; the wire envelope is not part of this product contract. |
| Schema | The schema for that build travels with the FMU; the exact file set is not promised. |

The schema carried by the archive is authoritative for that FMU, and a consumer
reads it from the artifact rather than assuming a fixed file list. The product
does not claim byte-identical FMU archives; payload encoding determinism is
`CP-002`'s promise.
