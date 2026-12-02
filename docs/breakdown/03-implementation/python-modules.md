---
id: INFO-007
type: info
title: Python modules
summary: "Which module owns each public Python export and what the current helper, schema and serialization modules still do locally"
date: 2026-12-02
status: current
---

# Python modules

## Purpose

The maintainer changing the package's Python surface uses this node to see
which module owns each export and which gap remains, because a change placed in
the wrong module breaks the published boundary.

---

The package splits its Python surface by role, and each module below owns a
different part of that boundary.

| Module | Owns now |
| --- | --- |
| `__init__` | Exports `FRAME_MODE`, `PROTO_TYPES`, `RprSerialization`, `SCHEMA_PATHS`, `__version__`, `backend`, `build_entity_fmu`, `register` and `rpr_entity`. |
| `messages.py` | Re-exports the generated types and adds constructors, `encode`, `decode`, `to_dict`, `from_dict` and `validate`. |
| `schema_paths.py` | Holds `SCHEMA_PATHS`, `PROTO_TYPES` and `OMITTED_BYTES`; the current generator reads committed proto descriptors, and the attribute-first target is `IMP-001`. |
| `serialization.py` | Holds `RprSerialization`, `backend`, `register` and `FRAME_MODE`; it currently copies the proto tree and emits `model_wire.cpp`. |
| `definitions.py` | Resolves the bundled SysML path. |
| `cli.py` | Exposes the `build` and `protocol` commands. |

The public interface is `CP-001`, the Python representation promise is
`CP-002`, and the build path is `INFO-004`.
