---
id: INFO-001
type: info
title: Intent
summary: "pyfmi_rpr exists so integrators can exchange RPR entity state through a ready FMI 2.0 Co-Simulation FMU without owning the RPR wire contract"
date: 2026-12-02
status: current
---

# Intent

## Purpose

The integrator or maintainer uses this node to decide whether a proposed change
serves the RPR entity exchange vision; without it, the package drifts into
runtime bridging or generic FMU tooling.

---

`pyfmi_rpr` exists so an integrator can put an RPR entity into a simulation
without owning its schema, codec or wire contract. The product is an FMI 2.0
Co-Simulation FMU that publishes this entity's RPR state, exposes the state
received from peers, and carries the payload schema for that build. A Python
form lets a producer assemble, validate and inspect the payload without
`protoc`.

The users are the simulation integrator composing the FMU into a master and the
Python producer assembling or checking payloads. It gives them one predefined
RPR v2 entity contract, one artifact boundary and one payload representation;
generic FMU generation, codec, framing and packaging stay with
`pyfmi_interop`.

The goal is exchange of RPR-derived entity state through the FMU without a
second schema authority, a runtime bridge or a `pysos_*` dependency. The package does not adapt arbitrary architectures, choose a
caller-selected part, own transport, scheduling or live traffic, or promise a
fixed wire file set; those boundaries keep it an RPR producer rather than a
simulation framework.
