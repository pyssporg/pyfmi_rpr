---
id: EVAL-001
type: eval
title: Acceptance
summary: "The observable criteria that make a pyfmi_rpr build or release acceptable"
date: 2026-12-02
status: current
---

# Acceptance

## Purpose

The maintainer or integrator deciding whether a `pyfmi_rpr` build or release is
acceptable uses this node as the acceptance bar; without it, a green build that
misses a promised surface could ship.

---

Build or release is acceptable when every criterion below holds; each cites
its promise.

- Entry surface (`CP-001`): `build_entity_fmu` builds `RprEntity` and returns
  model dir, library or FMU per precedence; CLI: `build`, `protocol`.
- Registration (`CP-001`): `register()` is idempotent; import registers
  nothing; `exact` is refused and `identity` passes through.
- Payload surface (`CP-002`): construct, validate, encode, decode and
  JSON-roundtrip a representative entity without `protoc`; strict decode
  rejects unknown fields and malformed bytes raise the documented error.
- Artifact (`CP-003`): FMI 2.0 Co-Simulation with `entityState` inputs,
  `peerState` outputs and the endpoint parameters; the schema travels with the
  build, and the exact file set is not asserted.
- Attribute coverage (`INFO-002`): the exposed set and semantics match
  `docs/rpr-mapping.md`, including the documented omission.
- Determinism (`CP-002`): equal payload inputs produce equal bytes; archive
  byte-equality is not asserted.
- Boundary (`INFO-001`): no `pysos_*`, transport or scheduling import.

Evidence is the test suite; a release is acceptable when it passes and every
criterion has an observable check. No particular test command is required.
