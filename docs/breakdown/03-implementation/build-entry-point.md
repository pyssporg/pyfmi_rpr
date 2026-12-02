---
id: INFO-006
type: info
title: Build entry point
summary: "How build_entity_fmu turns the bundled RPR definition into a generated model, a built library and a packaged FMU"
date: 2026-12-02
status: current
---

# Build entry point

## Purpose

The maintainer changing the single model-creation path uses this node to see
every step from the bundled definition to the returned artifact, because an
edit that bypasses one step silently changes what the FMU contains.

---

`src/pyfmi_rpr/build.py` owns the only model-creation entry point,
`build_entity_fmu(out_dir, *, name=None, step_size_s=None,
frame_mode="identity", build=True, package=True)`, and it accepts no
architecture or part selector (`INFO-004`).

1. `register()` and `resolve_frame_mode(frame_mode)` run first, so an
   unsupported frame mode is refused before a model exists.
2. `_load_architecture()` calls
   `pycps_sysml.load(rpr_entity(), pycps_sysml.core_definitions())`.
3. `_model_from_architecture()` lowers the `RprEntity` part: the `parameters`
   port becomes parameters, then `entityState` becomes inputs and `peerState`
   becomes outputs, with value references assigned.
4. `pyfmi_interop.generate_model` runs with
   `BuildConfig(serialization="rpr")`; `build_model` then compiles the model
   and `package_fmu` writes the archive.
5. The return value is the model directory when `build=False`, the built
   library when `package=False`, and `<name>.fmu` otherwise.

A caller that needs a different model has no supported path through this
package.
