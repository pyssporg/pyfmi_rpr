---
id: CP-001
type: capability
title: Public interface
summary: "The Python and CLI entry points an integrator may rely on, and the behavior pyfmi_rpr commits to at that boundary"
date: 2026-12-02
status: current
---

# Public interface

## Purpose

The integrator uses this node to choose a supported entry point and to know
what `pyfmi_rpr` promises; unlisted surfaces are not promises.

---

`pyfmi_rpr` promises a small Python and CLI surface around the RPR v2
attribute contract; `CP-002` owns the Python representation and `CP-003` the
artifact. Schema, codec and packaging delegation is `IMP-001`; the current
selection still copies the committed proto tree and emits `model_wire.cpp`.

| Surface | Promise |
| --- | --- |
| `build_entity_fmu(out_dir, *, name=None, step_size_s=None, frame_mode="identity", build=True, package=True)` | Builds the bundled `RprEntity`; returns the model directory if `build=False`, else the library if `package=False`, else the FMU path. |
| `rpr_entity()` | Returns the packaged `sysml/rpr_entity.sysml` path. |
| `SCHEMA_PATHS`, `PROTO_TYPES`, `__version__` | Map each flat FMI attribute to its RPR payload path and leaf type; expose the installed distribution version. |
| `pyfmi_rpr.messages` | Re-exports the generated payload types and adds constructors, `encode`, `decode`, `to_dict`, `from_dict` and `validate`. |
| `RprSerialization`, `backend`, `register`, `FRAME_MODE` | Select and register the `rpr` payload contract in `pyfmi_interop`; `FRAME_MODE` is `"identity"`. |
| `python -m pyfmi_rpr build` / `protocol` | `build` calls `build_entity_fmu` with `--out`, `--name`, `--step-size` and `--frame-mode`; `protocol` prints the bundled SysML path. |

Behavior commitments:

- `register()` is idempotent, and importing `pyfmi_rpr` registers nothing.
- `frame_mode="exact"` is refused rather than approximated; `identity` passes
  values through.
- Generation, encoding and packaging are deterministic from equal inputs.
