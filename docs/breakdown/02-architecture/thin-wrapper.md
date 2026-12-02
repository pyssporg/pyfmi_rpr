---
id: INFO-004
type: info
title: Thin wrapper
summary: "RprSerialization selects the RPR payload and one build path; generic generation, codec, framing and packaging belong to pyfmi_interop"
date: 2026-12-02
status: current
---

# Thin wrapper

## Purpose

The maintainer deciding how `pyfmi_rpr` delegates to `pyfmi_interop` uses this
node to keep one build path and no second schema or codec owner; without it, the
wrapper can absorb work that belongs to the serialization framework.

---

`RprSerialization` is the `rpr` selection in `pyfmi_interop`'s serialization
registry. It identifies the RPR payload contract and the one build path; it
takes no arbitrary architecture and exposes no caller-selected part.

The wrapper owns RPR-specific attribute resolution and the bundled definition.
The architecture boundary places generic model generation, codec emission,
framing and packaging with `pyfmi_interop`; the wrapper must not grow a second
build API or a second schema authority (`INFO-003`). The current selection still
duplicates schema and codec detail, and `IMP-001` records the open change.

The architecture decision is one RPR producer and one generic build owner, with
no runtime bridge (`INFO-006`, `CP-001`).
