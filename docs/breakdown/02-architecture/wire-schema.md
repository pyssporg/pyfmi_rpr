---
id: INFO-003
type: info
title: Wire schema
summary: "The RPR payload is rpr.v2.PhysicalEntity, and the schema inside a built FMU is the authority for that build"
date: 2026-12-02
status: current
---

# Wire schema

## Purpose

The maintainer deciding where the wire schema comes from uses this node to keep
the built FMU rather than a committed file as the authority; without it, a
development projection can be mistaken for the wire contract of every build.

---

The RPR payload message is `rpr.v2.PhysicalEntity`. The schema inside a built FMU
is authoritative for that FMU; it is a build output, not a committed file, so
`pyfmi_interop` may add the wire envelope, shared values, model-id signal,
reserved ranges, descriptor metadata and framing fields to the schema it emits.

The selection resolves RPR attributes; schema and codec emission are currently
its responsibility as well, not a separate seam. The exact file set is not a
stable promise; a consumer reads the schema the archive carries under its
platform binary directory rather than assuming the committed tree.

`INFO-002` owns the attribute contract, `INFO-004` owns the delegation boundary
and `CP-003` owns the artifact promise. The current selection still carries
schema and codec detail; `IMP-001` records the delegation change.
