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
`local_address` and `peer_address` parameters. `CP-001` owns the build entry
point and `CP-002` owns the Python payload representation.

| Part | Contract |
| --- | --- |
| Kind | FMI 2.0 Co-Simulation. |
| Default name | `RprEntity`; `build_entity_fmu(name=...)` may replace it. |
| Inputs | `entityState.*` — the state this entity publishes. |
| Outputs | `peerState.*` — the state received from peers. |
| Parameters | `transport`, `local_address`, `peer_address`. |
| Payload | `rpr.v2.PhysicalEntity` inside the PFMI wire envelope. |
| Schema | The payload schema emitted for that build plus `wire.json`; the exact file set is not promised. |

The PFMI wire envelope carries the payload; its version is owned by
`pyfmi_interop` and is not pinned in this product contract. No arbitrary
architecture and no part selector are exposed. The build-emitted schema gap is
`IMP-001`.
