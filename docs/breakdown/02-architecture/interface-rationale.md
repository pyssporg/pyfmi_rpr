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

The public surface has four organizing choices:

1. Attribute-first, not schema-first: integrators depend on RPR names and
   semantics, while the built schema may be extended by `pyfmi_interop`
   (`INFO-002`, `INFO-003`).
2. One build path: the bundled RPR entity is the only model, with no
   architecture or part selector, so the artifact has one meaning and one
   reproducibility story (`INFO-004`, `CP-001`).
3. Two levels of use: a producer calls the builder or CLI, while a payload
   consumer uses the Python representation to construct, validate and encode
   data without `protoc` (`CP-001`, `CP-002`).
4. Delegation over duplication: schema, codec, framing and packaging stay in
   `pyfmi_interop`, so this package does not grow a parallel build API
   (`INFO-003`, `INFO-004`).

These choices explain `CP-001`, `CP-002` and `CP-003`. Product states the
promise; this node owns why the surface has this shape.
