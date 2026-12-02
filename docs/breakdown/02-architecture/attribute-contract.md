---
id: INFO-002
type: info
title: Attribute contract
summary: "Which RPR attributes the FMU exposes, the flat port to payload projection, and the leaves the dialect omits"
date: 2026-12-02
status: current
---

# Attribute contract

## Purpose

The maintainer deciding which RPR attributes the FMU exposes uses this node to
keep the bundled definition the source and the payload a documented projection;
without it, a field can be added by editing a committed wire file and
deployment configuration can leak onto the wire.

---

The bundled SysML definition is the attribute source. Its `EntityState` port is
flat, one attribute per representable payload leaf, and serves as both the
`entityState` input and the `peerState` output. `RprDeployment` carries the
endpoint the master binds before initialization and never becomes a wire field.
`RprContract.version` names the contract the port mirrors, `rpr.v2`.

The reasonable-attribute rule admits an RPR attribute only when it has a clear
FMI signal mapping and a documented RPR/DIS meaning. Deployment configuration
stays out of the payload, while identity, type, marking and force stay payload
fields. A leaf the dialect cannot represent is omitted;
`spatial.dead_reckoning.parameters` is the current omission.

The flat-to-payload mapping and its semantics are documented in
`docs/rpr-mapping.md`; `INFO-007` owns the generated table and `CP-003` owns the
artifact promise. The attribute contract is the source, not a committed wire
file.
