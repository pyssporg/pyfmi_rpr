"""End to end over AF_UNIX: a built FMU publishes a decodable RPR frame.

The frame crosses a real ``AF_UNIX`` datagram socket owned by the C++ transport
inside ``RprEntity.fmu``.  A stdlib socket receives the bytes, the
``pyfmi_interop`` envelope is decoded, and the RPR payload is decoded with
:mod:`pyfmi_rpr.messages`.
"""

from __future__ import annotations

import os
import shutil
import socket
import uuid

import pytest

fmpy = pytest.importorskip("fmpy")
pytest.importorskip("pyfmi_interop")
pytest.importorskip("pycps_sysml")

from fmpy.fmi2 import FMU2Slave  # noqa: E402
from pyfmi_interop.wire import PayloadFormat  # noqa: E402
from pyfmi_interop.wire import decode as decode_wire  # noqa: E402

from pyfmi_rpr import build_entity_fmu, messages  # noqa: E402

pytestmark = pytest.mark.skipif(
    any(
        shutil.which(program) is None
        for program in ("cmake", "ninja", "g++", "protoc")
    ),
    reason="the FMU build needs cmake, ninja, g++ and protoc on PATH",
)

_INTEGERS = {
    "entityState.entity_identifier_site": 11,
    "entityState.entity_identifier_application": 22,
    "entityState.entity_identifier_entity": 33,
    "entityState.force": 2,
    "entityState.marking_character_set": 1,
    "entityState.spatial_dead_reckoning_algorithm": 4,
}
_REALS = {
    "entityState.spatial_world_location_x": 1000.0,
    "entityState.spatial_world_location_y": -2000.0,
    "entityState.spatial_world_location_z": 300.0,
}


@pytest.fixture(scope="module")
def entity_fmu(tmp_path_factory) -> str:
    """Build the entity FMU with the transport archive currently installed."""

    return str(build_entity_fmu(tmp_path_factory.mktemp("entity")))


def _abstract_name(prefix: str) -> str:
    return f"@{prefix}-{os.getpid()}-{uuid.uuid4().hex}"


def _python_address(name: str) -> str:
    """Map the runtime's ``@name`` abstract notation to Linux's NUL prefix."""

    assert name.startswith("@")
    return "\0" + name[1:]


def _set_inputs(fmu: FMU2Slave, variables) -> None:
    by_name = {variable.name: variable for variable in variables}
    fmu.setInteger(
        [by_name[name].valueReference for name in _INTEGERS],
        list(_INTEGERS.values()),
    )
    fmu.setReal(
        [by_name[name].valueReference for name in _REALS],
        list(_REALS.values()),
    )
    fmu.setString(
        [by_name["entityState.marking_characters"].valueReference],
        ["E2E"],
    )


def test_entity_fmu_publishes_a_decodable_frame_over_unix(
    entity_fmu, tmp_path
) -> None:
    model_description = fmpy.read_model_description(entity_fmu)
    by_name = {
        variable.name: variable for variable in model_description.modelVariables
    }
    receiver_name = _abstract_name("rpr-recv")
    sender_name = _abstract_name("rpr-send")

    fmu = FMU2Slave(
        guid=model_description.guid,
        unzipDirectory=fmpy.extract(entity_fmu, str(tmp_path / "unpacked")),
        modelIdentifier=model_description.coSimulation.modelIdentifier,
        instanceName="unix-e2e",
    )
    receiver = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
    try:
        receiver.bind(_python_address(receiver_name))
        receiver.settimeout(5.0)

        fmu.instantiate()
        fmu.setupExperiment(startTime=0.0)
        fmu.setString(
            [
                by_name["transport"].valueReference,
                by_name["local_address"].valueReference,
                by_name["peer_address"].valueReference,
            ],
            ["unix", sender_name, receiver_name],
        )
        fmu.enterInitializationMode()
        fmu.exitInitializationMode()

        _set_inputs(fmu, model_description.modelVariables)
        fmu.doStep(
            currentCommunicationPoint=0.0, communicationStepSize=0.1
        )

        raw = receiver.recv(65536)
    finally:
        receiver.close()
        fmu.terminate()
        fmu.freeInstance()

    frame = decode_wire(raw)
    assert PayloadFormat(frame.header.payload_format) is PayloadFormat.PROTOBUF

    entity = messages.decode(messages.PhysicalEntity, frame.payload)
    assert messages.validate(entity) == []
    assert (
        entity.base.entity_identifier.site,
        entity.base.entity_identifier.application,
        entity.base.entity_identifier.entity,
    ) == (11, 22, 33)
    assert entity.base.marking.characters == "E2E"
    assert entity.base.force == messages.Force.FORCE_OPPOSING
    assert entity.spatial.world_location.x == pytest.approx(1000.0)
    assert entity.spatial.world_location.y == pytest.approx(-2000.0)
    assert entity.spatial.world_location.z == pytest.approx(300.0)
