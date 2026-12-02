---
id: INFO-005
type: info
title: Interface rationale
summary: "Why the public surface is attribute-first, has one build path, exposes two levels of use and delegates rather than duplicates"
date: 2026-12-02
status: current
---

# Interface rationale

## Purpose

The maintainer deciding why the public surface has this shape uses this node as
the rationale home; without it, a future change can copy a wire detail into the
public contract and leave two explanations of the same choice.

---

The public surface is attribute-first, not schema-first, because integrators
depend on RPR names and semantics rather than on a committed `.proto` that
`pyfmi_interop` may extend. One build path keeps the artifact reproducible and
removes an architecture or part selector. Two levels of use let a producer call
the builder or CLI while a payload consumer uses the Python representation to
construct, validate and encode RPR data without `protoc`. Delegation over
duplication keeps schema, codec, framing and packaging in `pyfmi_interop`, so
this package does not grow a parallel build API.

The capabilities these choices explain are `CP-001`, `CP-002` and `CP-003`.
This node is the rationale home; product nodes state the promise and do not
re-argue why it has this shape.
