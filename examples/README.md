# pyfmi_rpr examples

Build the predefined RPR entity definition shipped with `pyfmi_rpr`
(`pyfmi_rpr.rpr_entity()`) into a standalone FMI 2.0 CoSimulation FMU.

## Run

From the workspace root, in the workspace venv:

```bash
python repos/pyfmi_rpr/examples/build_entity_fmu.py
```

Expected output:

```text
FMU: build/examples/entity/RprEntity.fmu
```

`--out DIR` selects another output directory. The script is a thin wrapper over
`pyfmi_rpr.build_entity_fmu`.

## Setup

Needs `cmake`, `ninja`, `g++` and `protoc` on `PATH`, and the workspace venv:

```bash
python -m venv .venv-experimental
source .venv-experimental/bin/activate
pip install --no-deps -r requirements-experimental.txt
pip install -r requirements-thirdparty.txt
pip install --no-deps -e repos/pycps_sysml
pip install --no-deps -e repos/pyfmi_rpr
```

## What the definition encodes

`pyfmi_rpr.rpr_entity()` resolves the definition owned by this repo at
`src/pyfmi_rpr/sysml/rpr_entity.sysml`:

- **Build metadata.** `RprEntityMetadata :> FmuMetadata` carries
  `source = "RprEntity.fmu"` and `implementation = "CoSimulation"`.
- **Runtime signals.** `in port entityState : EntityState` is the state the
  model supplies and publishes; `out port peerState : EntityState` is the peer
  state received from the wire and exposed to the simulation. Both usages carry
  the same 30 flat attributes.
- **Deployment configuration.** `in port parameters : RprDeployment` carries
  `transport`, `local_address` and `peer_address` as initialization
  configuration; they never become wire fields.

### Wire contract

`pyfmi_rpr.serialization` reduces the definition to one payload message,
`rpr.v2.PhysicalEntity`. The FMU wraps those bytes in the PFMI wire envelope with
`PayloadFormat.PROTOBUF`. The 30 flat attributes of `EntityState` are exactly
the leaves pinned by `pyfmi_rpr.schema_paths`. A leaf carried in both
directions is encoded from its input member (published) and decoded into its
output member (subscribed).

`bytes` fields are not representable in the dialect, so
`spatial.dead_reckoning.parameters` is omitted and the codec defaults it to
empty.

The build emits the wire schema and `wire.json` under
`binaries/<platform>/`. The exact `.proto` is a build output: it carries the
RPR payload plus any `pyfmi_interop` communication artifacts. Until the
thin-wrapper change lands, the selection copies the committed proto tree.
