---
id: INFO-007
type: info
title: Python modules
summary: "Which module owns each public Python export, and which committed development artifacts support the helper surface"
date: 2026-12-02
status: current
---

# Python modules

## Purpose

The maintainer changing the package's Python surface uses this node to see
which module owns each export and which development artifact supports it,
because a change placed in the wrong module breaks the published boundary.

---

The package splits its Python surface by role, and each module below owns a
different part of that boundary.

| Module | Owns now |
| --- | --- |
| `__init__` | Exports `FRAME_MODE`, `PROTO_TYPES`, `RprSerialization`, `SCHEMA_PATHS`, `__version__`, `backend`, `build_entity_fmu`, `register` and `rpr_entity`. |
| `messages.py` | Re-exports the generated types and adds constructors, `encode`, `decode`, `to_dict`, `from_dict` and `validate`. |
| `schema_paths.py` | Holds `SCHEMA_PATHS`, `PROTO_TYPES` and `OMITTED_BYTES`; generated from committed proto descriptors by `tools/generate_schema_paths.py`. |
| `serialization.py` | Holds `RprSerialization`, `backend`, `register` and `FRAME_MODE`; the current selection copies `proto/rpr/v2` and emits `model_wire.cpp`. |
| `definitions.py` | Resolves the bundled SysML path. |
| `cli.py` | Exposes the `build` and `protocol` commands. |

The committed development projection and bindings live under
`src/pyfmi_rpr/proto/` and `src/pyfmi_rpr/_proto/`;
`tools/generate_bindings.sh` and `tools/generate_schema_paths.py` regenerate
them. They support the helper surface and the development tests, and none is
the wire authority for a built FMU.

The public interface is `CP-001`, the Python representation promise is
`CP-002`, and the build path is `INFO-006`. The delegation change is `IMP-001`.
