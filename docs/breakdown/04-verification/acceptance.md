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

Acceptance is judged on observable outputs, not on internal structure. A build
or release is acceptable when every criterion below holds.

- RPR payload data is usable from Python through the exported generated message
  types and the helpers around them.
- `build_entity_fmu` builds the bundled `RprEntity` definition and returns
  according to its documented precedence: the model directory when `build` is
  false, else the built library when `package` is false, else the FMU path.
- The built FMU exposes `entityState` inputs, `peerState` outputs, and
  `transport`, `local_address` and `peer_address` parameters.
- The built FMU carries the payload schema emitted for that build and
  `wire.json`.
- The RPR attribute set and its semantics match `docs/rpr-mapping.md`.
- Equal inputs produce deterministic bytes.

No criterion requires a particular test command or internal implementation;
each is observable on the built artifact or its Python surface.
