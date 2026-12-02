---
id: INFO-008
type: info
title: Import rules
summary: "The allowed and forbidden imports per module that keep pyfmi_rpr a thin producer instead of a bridge or a second build system"
date: 2026-12-02
status: current
---

# Import rules

## Purpose

The maintainer checking module boundaries uses this node to decide which
imports are allowed and which reveal a layering violation, because an
unchecked back-edge turns the package back into a bridge or a build owner.

---

This table records the current module-boundary rules, not a membership list: a
module may import only what its row allows, and a forbidden import is a layering
defect rather than a style choice.

| Module | May import | Must not import |
| --- | --- | --- |
| `src/pyfmi_rpr/proto/`, `src/pyfmi_rpr/_proto/` | protobuf runtime | pyfmi, pysos, transport |
| `messages` | `_proto`, protobuf runtime | pyfmi, pysos, sockets |
| `schema_paths` | standard library | pyfmi, pysos |
| `serialization` | `_proto`, `schema_paths`, protobuf runtime, `pyfmi_interop.ir`/`serialization` | pysos, sockets, clocks, build |
| `definitions` | standard library, `importlib.resources` | pyfmi, pysos |
| `build` | `definitions`, `serialization`, `pyfmi_interop`, `pycps_sysml` | pysos, sockets, run control |
| `cli` | `build`, `definitions`, `serialization` | pysos, transport |
| package `__init__` | `build`, `definitions`, `schema_paths`, `serialization` | pysos, sockets, scheduling |

The direction is one-way: no lower module may reach up into `build` or `cli`,
and no module may introduce a `pysos_*`, transport or scheduling dependency.
