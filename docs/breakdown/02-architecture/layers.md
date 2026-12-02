---
id: INFO-002
type: info
title: Layers
summary: "How pyfmi_rpr defines the RPR attributes and delegates the wire schema, codec and packaging to pyfmi_interop"
date: 2026-12-02
status: current
---

# Layers

## Purpose

The maintainer uses this node to see which layer owns each RPR concern and to
keep `pyfmi_rpr` a thin wrapper over `pyfmi_interop`, not a second schema or
build system.

---

The package has two responsibilities: define the RPR v2 attribute contract and
produce the RPR communication FMU. Under the target contract, the wire schema
is produced during the build; no layer below `pyfmi_interop` owns a committed
`.proto` as the wire authority.

```
cli                         build | protocol
     |
  build                     load bundled SysML -> ModelDefinition -> FMU
     |
serialization               RPR selection in pyfmi_interop
     |
  schema_paths              flat attribute -> RPR payload path and type
     |
  messages                  RPR helpers and semantic validation
     |
rpr_entity.sysml            RPR attributes: entity state, deployment, contract
     |
pyfmi_interop               IR, schema emission, codec, envelope, packaging
```

`definitions.rpr_entity()` resolves `sysml/rpr_entity.sysml`, the attribute
source `build` lowers. The emitted `.proto` is a build output, not a second
committed authority.

## Attribute contract

`src/pyfmi_rpr/sysml/rpr_entity.sysml` is the source for which RPR attributes
are exposed. `EntityState` is the flat entity-state port used as both
`entityState` (input) and `peerState` (output); `RprDeployment` is
initialization configuration and never a wire field; `RprContract.version`
names the RPR contract the port mirrors.

The "reasonable attribute" rule is: expose an RPR attribute only when it has a
clear FMI signal mapping and a documented RPR/DIS meaning; keep deployment and
identity configuration out of the payload; omit leaves the FMI dialect cannot
represent. The current omission is `spatial.dead_reckoning.parameters`, a
`bytes` field the codec defaults to empty. `schema_paths.py` maps each flat
port name to the payload path and type, and `docs/rpr-mapping.md` owns the
semantics.

## Wire schema

In the target, `pyfmi_interop` emits the `.proto` and `wire.json` during
`generate_model`. The RPR payload message remains `rpr.v2.PhysicalEntity`, but
the emitted package may also carry `pyfmi_interop` communication artifacts:
the shared `Value` oneof, model-id signal, reserved field ranges, descriptor
metadata and framing fields. The archive carries the schema emitted for that
build under `binaries/<platform>/`.

The current implementation does not yet meet that contract:

- Now: `RprSerialization.schema_files` copies the committed
  `proto/rpr/v2/*.proto` tree, `emit_schema` writes those files, and
  `cmake_proto_sources` compiles that static tree. `generate_codec` also lives
  in this package.
- Target: emit the RPR payload schema from the attribute contract and let
  `pyfmi_interop` add its artifacts; the committed `.proto` tree becomes a
  development reference, not the FMU wire authority.
- Done when: the RPR selection no longer ships a static `.proto` tree or owns
  codec generation, and tests assert attribute coverage and generated schema
  presence rather than exact packaged proto bytes.

## Thin wrapper

`RprSerialization` is the `rpr` selection in `pyfmi_interop`'s serialization
registry. It declares `format_id = 1`, `format_version`, `payload_message =
"PhysicalEntity"` and `proto_package = "rpr.v2"`. Its target job is to select
the RPR payload contract and resolve FMI signals to RPR attributes; schema
emission, codec generation, the wire envelope and packaging belong to
`pyfmi_interop`.

`build_entity_fmu(out_dir, *, name=None, step_size_s=None,
frame_mode=FRAME_MODE, build=True, package=True)` is the only model-creation
entry point:

1. `register()` the RPR selection and validate `frame_mode`.
2. `pycps_sysml.load(rpr_entity(), pycps_sysml.core_definitions())` loads the
   bundled definition.
3. `component_interface` lowers the `RprEntity` part to a `ModelDefinition`;
   parameters, inputs and outputs keep their SysML causality.
4. `pyfmi_interop.generate_model` emits the model tree and wire schema.
5. `build_model` compiles, and `package_fmu` writes `<out_dir>/<name>.fmu`.

There is no arbitrary architecture argument and no `part` public option.

## Python helper surface

`messages.py` re-exports generated types and adds constructors, deterministic
`encode`, strict and non-strict `decode`, JSON conversion and `validate`.
`schema_paths.py` is generated from the attribute contract and carries
`SCHEMA_PATHS`, `PROTO_TYPES` and `OMITTED_BYTES`.

The committed `_proto/` bindings back this helper surface and the development
tests. They are not the authoritative wire schema of a built FMU; regeneration
through `tools/generate_bindings.sh` and `tools/generate_schema_paths.py` is a
development step, not part of the FMU build.

## CLI and package surface

`python -m pyfmi_rpr build --out DIR [--name NAME] [--step-size S]
[--frame-mode identity]` calls `build_entity_fmu` and prints the FMU path.
`python -m pyfmi_rpr protocol` prints the bundled SysML path.

`pyfmi_rpr.__init__` exports `build_entity_fmu`, `rpr_entity`,
`RprSerialization`, `backend`, `register`, `FRAME_MODE`, `SCHEMA_PATHS`,
`PROTO_TYPES` and `__version__`.

## Rules

| Module | May import | Must not import |
| --- | --- | --- |
| `proto/`, `_proto/` | protobuf runtime | pyfmi, pysos, transport |
| `messages` | `_proto`, protobuf runtime | pyfmi, pysos, sockets |
| `schema_paths` | standard library | pyfmi, pysos |
| `serialization` | `schema_paths`, `pyfmi_interop.ir/serialization`, committed `_proto` only while the selection remains local | pysos, sockets, clocks, build |
| `definitions` | standard library, `importlib.resources` | pyfmi, pysos |
| `build` | `definitions`, `serialization`, `pyfmi_interop`, `pycps_sysml` | pysos, sockets, run control |
| `cli` | `build`, `definitions`, `serialization` | pysos, transport |
| package `__init__` | `build`, `definitions`, `schema_paths`, `serialization` | pysos, sockets, scheduling |
