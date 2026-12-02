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
built artifact. The public surface is the compatibility boundary; unlisted
names are not promises.

| Surface | Promise |
| --- | --- |
| `build_entity_fmu(out_dir, *, name=None, step_size_s=None, frame_mode="identity", build=True, package=True)` | Builds the bundled `RprEntity`; returns the model directory if `build=False`, else the library if `package=False`, else the FMU path. |
| `rpr_entity()` | Returns the packaged `sysml/rpr_entity.sysml` path. |
| `SCHEMA_PATHS`, `PROTO_TYPES`, `__version__` | Expose the flat attribute table and leaf types for inspection, plus the installed distribution version; `INFO-002` owns the mapping semantics. |
| `pyfmi_rpr.messages` | Re-exports the generated payload types and the helper surface whose contract is `CP-002`. |
| `RprSerialization`, `backend`, `register`, `FRAME_MODE` | Expose the `rpr` payload selection and its registration; `INFO-004` owns the delegation boundary. |
| `python -m pyfmi_rpr build` / `protocol` | `build` calls `build_entity_fmu` with `--out`, `--name`, `--step-size` and `--frame-mode`; `protocol` prints the bundled SysML path. |

Behavior commitments:

- `register()` is idempotent, and importing `pyfmi_rpr` registers nothing.
- `frame_mode="exact"` is refused rather than approximated; `identity` passes
  values through.
- Equal RPR payloads encode to equal bytes; byte-identical FMU archives are not
  claimed.
