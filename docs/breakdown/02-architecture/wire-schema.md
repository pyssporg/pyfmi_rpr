---
id: INFO-003
type: info
title: Wire schema
summary: "The RPR payload is rpr.v2.PhysicalEntity; the current selection copies a proto tree and IMP-001 targets a build-emitted schema"
date: 2026-12-02
status: current
---

# Wire schema

## Purpose

The maintainer deciding where the wire schema comes from uses this node to keep
the built FMU rather than a committed file as the authority; without it, a
development projection can be mistaken for the wire contract of every build.

---

The RPR payload message is `rpr.v2.PhysicalEntity`. The architecture target
treats the wire `.proto` and `wire.json` as build outputs, so `pyfmi_interop`
may add the shared `Value` oneof, the model-id signal, reserved ranges,
descriptor metadata and framing fields to the schema it emits.

The current selection still copies the committed `proto/rpr/v2/*.proto` tree:
`schema_files` returns that tree, `emit_schema` writes it plus `wire.json`, and
`cmake_proto_sources` compiles it. `IMP-001` owns the target of emitting the
payload schema from the attribute contract and delegating schema and codec
emission.

The schema inside a built FMU is authoritative for that FMU, and the exact file
set is not a stable promise. A consumer reads the schema the archive carries
under its platform binary directory rather than assuming the committed tree.
