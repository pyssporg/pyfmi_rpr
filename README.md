# pyfmi_rpr

`pyfmi_rpr` owns the predefined RPR v2 protocol and builds the RPR
communication FMU. It defines the reasonable RPR attributes to expose and is a
thin wrapper over `pyfmi_interop`: the wire `.proto` is emitted during the FMU
build, so it can carry the communication artifacts `pyfmi_interop` needs. The
bundled `src/pyfmi_rpr/sysml/rpr_entity.sysml` definition is the attribute
source.

It is **not** a runtime bridge, does not adapt arbitrary models, and has no
`pysos_*` dependency.

Contributors read [`AGENTS.md`](AGENTS.md); current contracts live in
[`docs/breakdown/02-architecture/layers.md`](docs/breakdown/02-architecture/layers.md).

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
`out_dir/model`, a build tree under `out_dir/build`, and the default
`out_dir/RprEntity.fmu`. It returns the FMU path when `package=True`, else the
built library, else the model directory.

The build emits the wire schema and `wire.json` under
`binaries/<platform>/`. The exact `.proto` is a build output: it carries the
RPR payload plus any `pyfmi_interop` communication artifacts, so the archive is
authoritative for that FMU rather than a fixed file list.

```text
binaries/linux64/RprEntity.so
binaries/linux64/wire.json
binaries/linux64/proto/...          # emitted schema, layout follows pyfmi_interop
```

Until the thin-wrapper change lands, the `rpr` selection still copies the
committed `src/pyfmi_rpr/proto/rpr/v2/` tree and emits the codec; the
architecture node records that gap.

### CLI

```bash
python -m pyfmi_rpr build --out out/ --name RprEntity --step-size 0.01
python -m pyfmi_rpr protocol      # print the bundled SysML definition path
```

`--frame-mode` accepts only `identity`: it passes values through unchanged and
is an interop stand-in, not an RPR conformance claim.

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
[`docs/rpr-mapping.md`](docs/rpr-mapping.md).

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
