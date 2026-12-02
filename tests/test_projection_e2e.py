"""Build the RPR entity FMU and verify the packaged protocol artifacts."""

from __future__ import annotations

import json
import shutil
import zipfile

import pytest

pytest.importorskip("pyfmi_interop")
pytest.importorskip("pycps_sysml")

from pyfmi_interop.packaging import platform_binary_dir  # noqa: E402

from pyfmi_rpr import build_entity_fmu  # noqa: E402

_TOOLS = ("cmake", "ninja", "g++", "protoc")


@pytest.mark.skipif(
    any(shutil.which(program) is None for program in _TOOLS),
    reason="the FMU build needs cmake, ninja, g++ and protoc on PATH",
)
def test_build_entity_fmu_packages_protocol_and_wire(tmp_path):
    fmu = build_entity_fmu(tmp_path)

    assert fmu.is_file()
    assert fmu.name == "RprEntity.fmu"
    assert fmu.stat().st_size > 0

    platform = platform_binary_dir()
    with zipfile.ZipFile(fmu) as archive:
        names = set(archive.namelist())
        wire = json.loads(
            archive.read(f"binaries/{platform}/wire.json")
        )
        proto = archive.read(
            f"binaries/{platform}/proto/rpr/v2/entity.proto"
        )

    assert wire["format"] == "rpr"
    assert wire["format_id"] == 1
    assert wire["payload_message"] == "PhysicalEntity"
    assert wire["proto_package"] == "rpr.v2"
    for name in ("entity.proto", "spatial.proto", "platform.proto"):
        assert f"binaries/{platform}/proto/rpr/v2/{name}" in names
    assert b"package rpr.v2;" in proto
    assert "resources/rpr_projection.json" not in names

    model = json.loads(
        (tmp_path / "model" / "model.json").read_text(encoding="utf-8")
    )
    assert model["name"] == "RprEntity"
    assert model["serialization"] == "rpr"
    assert model["interface"] == "RprEntity"
    assert (tmp_path / "model" / "model_wire.cpp").is_file()


def test_generate_only_skips_the_toolchain(tmp_path):
    model_dir = build_entity_fmu(tmp_path, build=False)

    assert model_dir == tmp_path / "model"
    assert (model_dir / "model_wire.cpp").is_file()
    assert (model_dir / "wire.json").is_file()
