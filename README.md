# pyfmi_rpr

`pyfmi_rpr` owns the predefined RPR v2 protocol and builds the RPR
communication FMU. It defines the reasonable RPR attributes to expose and is a
thin wrapper over `pyfmi_interop`: under the target contract the wire schema is
a build output, so it can carry the communication artifacts `pyfmi_interop`
needs. The current selection still copies the committed proto tree; `IMP-001`
tracks the target. The bundled
`src/pyfmi_rpr/sysml/rpr_entity.sysml` definition is the attribute source.

It is **not** a runtime bridge, does not adapt arbitrary models, and has no
`pysos_*` dependency.

Contributors read [`AGENTS.md`](AGENTS.md). The product promise starts at
[`docs/breakdown/01-product/INDEX.md`](docs/breakdown/01-product/INDEX.md), with
the actor scenarios under
[`docs/breakdown/01-product/use-cases/INDEX.md`](docs/breakdown/01-product/use-cases/INDEX.md);
start the breakdown at
[`docs/breakdown/INDEX.md`](docs/breakdown/INDEX.md) for the full stack and open
work.

## Install

Both siblings are pinned to immutable release wheels:

```bash
pip install -e ".[dev]"
```

This release was built and tested against `pyfmi-interop` 0.7.0 and
`pycps_sysml` 0.4.0. In a workspace checkout whose siblings are already
installed editable, use `pip install --no-deps -e .`.

## Build the FMU

```python
from pyfmi_rpr import build_entity_fmu

fmu = build_entity_fmu("out/")
```

`build_entity_fmu(out_dir, *, name=None, step_size_s=None, frame_mode="identity",
build=True, package=True)` writes a generated model tree under
`out_dir/model`; a full build also writes `out_dir/build` and the default
`out_dir/RprEntity.fmu`. It returns the model directory when `build=False`,
else the built library when `package=False`, else the FMU path.

The artifact is designed to carry the schema for its payload and `wire.json`
under `binaries/<platform>/`. The exact `.proto` is a build output: it carries
the RPR payload plus any `pyfmi_interop` communication artifacts, so the archive
is authoritative for that FMU rather than a fixed file list.

```text
binaries/linux64/RprEntity.so
binaries/linux64/wire.json
binaries/linux64/proto/...          # emitted schema, layout follows pyfmi_interop
```

Until the thin-wrapper change (`IMP-001`) lands, the `rpr` selection still
copies the committed `src/pyfmi_rpr/proto/rpr/v2/` tree and emits the codec;
that is the current path, not the target.

### CLI

```bash
python -m pyfmi_rpr build --out out/ --name RprEntity --step-size 0.01
python -m pyfmi_rpr protocol      # print the bundled SysML definition path
```

`--frame-mode` accepts `identity`: it passes values through unchanged and is an
interop stand-in, not an RPR conformance claim. `exact` is declared but refused
at runtime rather than approximated.

## Attribute and helper API

```python
from pyfmi_rpr import (
    FRAME_MODE, PROTO_TYPES, SCHEMA_PATHS, RprSerialization, __version__,
    backend, build_entity_fmu, register, rpr_entity,
)
from pyfmi_rpr import messages
```

- `messages` re-exports the generated protobuf types and adds constructors,
  `encode`, `decode`, `to_dict`, `from_dict` and `validate`.
- `SCHEMA_PATHS` maps every flat port attribute to its RPR payload path;
  `PROTO_TYPES` carries the proto leaf type.
- `RprSerialization` / `backend` is the `rpr` selection in `pyfmi_interop`'s
  serialization registry; `register()` installs it.
- `rpr_entity()` returns the packaged SysML definition path.

Semantic rules and the field mapping to RPR/DIS live in
[`docs/rpr-mapping.md`](docs/rpr-mapping.md); the Python representation
contract is
[`docs/breakdown/01-product/python-representation.md`](docs/breakdown/01-product/python-representation.md).

## Committed development artifacts

The committed bindings under `src/pyfmi_rpr/_proto/` and the generated
`src/pyfmi_rpr/schema_paths.py` support the Python helper surface and the
development tests. They are not the authoritative wire schema of a built FMU.

```bash
tools/generate_bindings.sh          # requires grpcio-tools
python tools/generate_schema_paths.py
```

## Development

```bash
python -m pytest
python -m ruff check src tests
```

The build test needs `cmake`, `ninja`, `g++` and `protoc`; it skips when one is
missing. Python >= 3.11, `src/` layout.
