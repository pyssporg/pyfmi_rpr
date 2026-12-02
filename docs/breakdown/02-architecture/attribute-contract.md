---
id: INFO-002
type: info
title: Attribute contract
summary: "Which RPR attributes the FMU exposes, how the flat port maps to payload paths and types, and which leaves are omitted"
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

`src/pyfmi_rpr/sysml/rpr_entity.sysml` is the attribute source. Its
`EntityState` port is flat, one attribute per representable payload leaf, and
serves as both the `entityState` input and the `peerState` output.
`RprDeployment` carries the endpoint the master binds before initialization and
never becomes a wire field. `RprContract.version` names the contract the port
mirrors, `rpr.v2`.

The reasonable-attribute rule admits an RPR attribute only when it has a clear
FMI signal mapping and a documented RPR/DIS meaning. Deployment configuration
stays out of the payload, while identity, type, marking and force stay payload
fields, not configuration. A leaf the dialect cannot represent is omitted:
`spatial.dead_reckoning.parameters` is `bytes`, and the codec defaults it empty.

`schema_paths.py` maps each flat name to its payload path and type, and
`docs/rpr-mapping.md` owns the semantics. That table is not yet generated from
this contract: the current generator reads the committed proto descriptors, and
generating it from the attributes is `IMP-001`.
