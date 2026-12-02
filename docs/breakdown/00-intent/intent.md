---
id: INFO-001
type: info
title: Intent
summary: "Why pyfmi_rpr exists: own the predefined RPR v2 attribute contract and build the RPR communication FMU as a thin wrapper over pyfmi_interop"
date: 2026-12-02
status: current
---

# Intent

## Purpose

The maintainer uses this node to decide whether a change belongs in
`pyfmi_rpr`, and a change that makes it a runtime bridge or a second schema and
build owner is out of scope.

---

`pyfmi_rpr` owns the predefined RPR v2 protocol and produces the RPR
communication FMU. Protocol ownership is the RPR attribute contract: the
entity-state attributes the FMU exposes, their names, types and semantics, the
documented RPR/DIS mapping, and the bundled SysML definition that fixes them.

The actual wire `.proto` is a build output, not a committed authority. The
build emits it from the RPR attribute contract and lets `pyfmi_interop` add the
communication artifacts it needs: the payload wrapper, model-id signal,
reserved ranges, wire descriptor and framing metadata. The schema inside a
built FMU is therefore authoritative for that FMU, and it may contain more than
the RPR payload.

The package is a thin producer. It loads the bundled definition, lowers it with
`pycps_sysml`, selects the RPR payload contract, and hands schema emission,
code generation, compilation and packaging to `pyfmi_interop`. It is not a
runtime bridge, not a live traffic adapter, and not a second protobuf or FMI
code generator.

## Scope

| Belongs here | Belongs elsewhere |
| --- | --- |
| the RPR v2 attribute contract: entity-state fields, deployment parameters, contract version and their FMI mapping | the FMI IR, wire-schema emission, codec generation, wire envelope and packaging (`pyfmi_interop`) |
| the bundled `sysml/rpr_entity.sysml` definition and the RPR/DIS mapping | runtime transport backends, step scheduling and execution (`pyfmi_interop` runtime) |
| RPR message helpers and semantic validation over the generated payload | live federation state and any DIS or HLA codec outside the RPR vocabulary |
| the thin `build_entity_fmu` wrapper and the RPR serialization selection | assembling an `.ssp` from built FMUs (`pyssp_sysml`) |
| the documented "reasonable attribute" subset and its omissions | scenario authoring, launch and run control |
| the packaged definition and the Python helper surface | arbitrary architecture ingestion or a public `part` selector |

## Commitments

- **Attributes are the source.** The bundled SysML definition and its field
  semantics decide which RPR attributes the FMU exposes. `messages.py`, the
  mapping and the emitted schema follow; do not add a field by editing a
  committed wire `.proto`.
- **The wire schema is a build output.** The FMU build emits the `.proto` and
  `wire.json` and may include `pyfmi_interop` communication artifacts: the
  shared `Value` oneof, model-id signal, reserved ranges, descriptor or framing
  metadata. The schema inside a built FMU is authoritative for that FMU; no
  committed `.proto` is.
- **One thin build path.** `build_entity_fmu` loads the bundled `rpr_entity()`
  definition, lowers it with `pycps_sysml`, and delegates schema emission,
  codec generation, compilation and packaging to `pyfmi_interop`. There is no
  architecture argument and no `part` option.
- **Reasonable attributes only.** Expose an RPR attribute only when it has a
  clear FMI signal mapping and a documented RPR/DIS meaning. Deployment fields
  stay initialization configuration, and leaves the dialect cannot represent
  are omitted; the `bytes` dead-reckoning parameters are the current example.
- **No `pysos_*` dependency.** The protocol and the builder stand alone; no
  module under `src/`, `tests/` or `examples/` imports `pysos_rpr` or
  `pysos_interop`, and no compatibility shim reintroduces them.
- **No runtime behaviour.** There is no bridge, transport, socket loop, clock
  read, scheduler or frame adapter in this package.
- **Immutable sibling pins.** `pyfmi-interop` 0.7.0 and `pycps_sysml` 0.4.0 are
  pinned to exact release-wheel URLs, never to PyPI names or ranges.
- **Deterministic artifacts.** Regeneration, encoding and packaging produce
  stable bytes from equal inputs.

## Non-goals

- Owning a second protobuf emitter, FMI code generator, schema authority or
  build system beside `pyfmi_interop`.
- Pinning the exact `.proto` file set or bytes that a built FMU must carry.
- Translating live generic-wire traffic into RPR frames, or the reverse.
- Owning a transport, socket, run loop or master algorithm.
- Adapting an arbitrary SysML architecture or accepting a caller-chosen part.
- Defining a second entity model or caching protocol state.
- A runtime dependency on any `pysos_*` package.
- Scenario authoring, federation launch, port allocation or run control.

## Success

A consumer can read the RPR attribute contract and mapping, call
`build_entity_fmu`, and get an `RprEntity.fmu` whose FMI interface exposes
exactly the selected attributes and whose archive carries the build-emitted
schema and `wire.json` under its platform binary directory, including every
communication artifact `pyfmi_interop` adds.
