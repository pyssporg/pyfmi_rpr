# AGENTS

## Vision first (required)

Before you read code, edit files, or plan a change, read:

**`docs/breakdown/00-intent/intent.md`**

It states why this repository exists, what it commits to, and what it refuses
to become. Judge every change against it. If a change conflicts with the
intent, stop and surface the conflict; do not implement it silently.

## Repository focus

`pyfmi_rpr` owns the predefined RPR v2 protocol and builds the RPR
communication FMU as a thin wrapper over `pyfmi_interop`. It defines the
reasonable RPR attributes; under the target contract the wire schema is a build
output and may include `pyfmi_interop` communication artifacts. The current
selection still copies the committed proto tree and emits the codec; `IMP-001`
tracks the target. It is not a runtime bridge and it adapts no arbitrary model.

- `src/pyfmi_rpr/sysml/rpr_entity.sysml` — the attribute source: entity state,
  deployment configuration and the RPR contract version.
- `src/pyfmi_rpr/proto/rpr/v2/` — the committed development projection of the
  payload vocabulary (`entity.proto`, `spatial.proto`, `platform.proto`); not
  the wire authority for a built FMU.
- `src/pyfmi_rpr/_proto/` — committed bindings for the Python helper surface;
  never edit them by hand. Regenerate with `tools/generate_bindings.sh`.
- `messages.py` — the public Python surface over the generated bindings:
  constructors, encode/decode, JSON conversion and semantic validation.
- `schema_paths.py` — generated flat attribute table and payload types, pinned
  by `tools/generate_schema_paths.py`.
- `serialization.py` — the `rpr` selection in `pyfmi_interop`'s registry. The
  thin-wrapper target is to resolve RPR attributes and delegate schema and
  codec emission; it currently still ships the committed proto tree and emits
  the codec.
- `build.py` — `build_entity_fmu(out_dir, ...)`, the only model-creation entry
  point. It loads the bundled `rpr_entity()` definition with `pycps_sysml`,
  lowers it to a `ModelDefinition`, registers the selection, then generates,
  builds and packages with `pyfmi_interop`.
- `definitions.py` — `rpr_entity()` returns the packaged
  `sysml/rpr_entity.sysml` path.
- `cli.py` — `python -m pyfmi_rpr build|protocol`.
- Dependencies are exactly `pyfmi-interop` 0.7.0, `pycps_sysml` 0.4.0 (both
  immutable release-wheel URLs) and the protobuf runtime.

## Hard constraints

- **Attributes are the source.** The bundled SysML definition and its field
  semantics decide which RPR attributes the FMU exposes. `messages.py`, the
  mapping and the emitted schema follow; a field is not added by editing a
  committed wire `.proto`.
- **The wire schema is a build output under the target.** The FMU build emits
  the `.proto` and `wire.json` and may include `pyfmi_interop` artifacts: the
  shared `Value` oneof, model-id signal, reserved ranges, descriptor or framing
  metadata. Until `IMP-001` lands, the selection copies the committed tree; no
  committed `.proto` is the wire authority for a built FMU.
- **Do not reimplement `pyfmi_interop`.** Schema emission, codec generation,
  the wire envelope and packaging belong to that package. `pyfmi_rpr` selects
  the RPR payload contract and resolves attributes to the payload.
- **No second schema authority.** Do not hand-write message-shaped dataclasses
  that mirror the payload, and do not make a committed `.proto` the source of
  truth for a built FMU; construct and consume the generated messages.
- **Build, do not bridge.** This package does not translate live traffic, own
  a transport, schedule steps, or adapt an arbitrary architecture. Those are
  runtime and orchestrator concerns elsewhere.
- **No `pysos_*` dependency.** Nothing under `src/`, `tests/` or `examples/`
  imports `pysos_rpr` or `pysos_interop`; there is no compatibility shim.
- **Sibling pins are immutable release-wheel URLs.** Do not relax them to PyPI
  names or version ranges; a sibling rebuild must not silently change this
  package.
- **Bundled definition only.** `build_entity_fmu` takes no architecture or
  `part` argument; it builds `rpr_entity()` and nothing else.
- **Deterministic bytes.** Generation, encoding and packaging read no clock;
  equal inputs produce equal output.

## Code guidelines

- `src/` layout, Python >= 3.11, line length 100, ruff `E`, `F`, `I`, `B`.
- Frozen dataclasses and explicit arguments; no hidden global state.
- Tests pin the package contract: version, the exact sibling distribution
  versions, the public API, RPR attribute coverage and wire compatibility. The
  current suite still pins the copied `.proto` tree; reduce that to
  generated-schema presence when the build-emitted schema lands.

## Environment

- Install: `pip install -e ".[dev]"` (or `--no-deps` inside a workspace where
  the pinned sibling wheels are already present).
- Tests: `python -m pytest`; lint: `python -m ruff check src tests`.
- Tests that need the toolchain skip when `cmake`, `ninja`, `g++` or `protoc`
  is missing.
