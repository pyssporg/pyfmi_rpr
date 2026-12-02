---
id: INFO-001
type: info
title: Intent
summary: "pyfmi_rpr owns the RPR v2 attribute contract and produces the RPR communication FMU as a thin producer over pyfmi_interop"
date: 2026-12-02
status: current
---

# Intent

## Purpose

The maintainer deciding whether a change belongs in `pyfmi_rpr` uses this node
to judge it against the package boundary; without it, work drifts into runtime
bridging or a duplicate schema and build owner.

---

`pyfmi_rpr` owns the predefined RPR v2 protocol and produces the RPR
communication FMU. Protocol ownership is the RPR attribute contract: the
entity-state attributes the FMU exposes, their names, types and semantics, and
the documented RPR/DIS mapping. The wire schema is not that authority; it is
designed as a build output that `pyfmi_interop` emits and extends with its
communication artifacts when the FMU is built.

The package is designed as a thin producer over `pyfmi_interop`. It selects the
RPR payload contract and targets delegation of schema emission, code generation,
compilation and packaging; it is not a runtime bridge and not a second schema,
code-generation or build owner.

The boundary is fixed: no arbitrary architecture ingestion, no caller-chosen
part selector, no transport, socket loop or scheduler, no `pysos_*` dependency,
and no promise of exact `.proto` bytes. The Python representation of RPR data is
part of enabling use, but the contract itself belongs to the product layer and
is not defined here.
