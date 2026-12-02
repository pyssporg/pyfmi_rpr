---
id: INFO-004
type: info
title: Thin wrapper
summary: "RprSerialization selects the RPR payload; the current build path still owns codec and schema, and IMP-001 tracks delegation"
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
registry. It declares `format_id = 1`, a `format_version`, `payload_message =
"PhysicalEntity"` and `proto_package = "rpr.v2"`.

The one build path registers the selection, loads the bundled SysML with
`pycps_sysml`, lowers `RprEntity` to a `ModelDefinition` through
`_model_from_architecture`, then calls `pyfmi_interop.generate_model`,
`build_model` and `package_fmu`. There is no arbitrary architecture argument and
no public `part` option.

The current selection still emits `model_wire.cpp` and ships the static proto
tree, so the wrapper owns codec and schema detail; `IMP-001` owns the target of
resolving the RPR attributes only and delegating schema, codec, framing and
packaging.
