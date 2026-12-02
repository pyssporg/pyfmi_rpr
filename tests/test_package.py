"""Package contract: version, pinned distributions, public API and imports."""

from __future__ import annotations

import importlib.metadata
import subprocess
import sys

import pytest

import pyfmi_rpr


def test_version() -> None:
    assert pyfmi_rpr.__version__ == "0.3.0"


def test_public_api() -> None:
    expected = {
        "FRAME_MODE",
        "PROTO_TYPES",
        "RprSerialization",
        "SCHEMA_PATHS",
        "__version__",
        "backend",
        "build_entity_fmu",
        "register",
        "rpr_entity",
    }
    assert set(pyfmi_rpr.__all__) == expected
    for name in expected:
        assert hasattr(pyfmi_rpr, name), name


def test_ir_and_wire_import() -> None:
    import pyfmi_interop
    import pyfmi_interop.schema
    import pyfmi_interop.wire

    assert pyfmi_interop.__version__ == "0.7.0"
    assert callable(pyfmi_interop.wire.encode)
    assert callable(pyfmi_interop.wire.decode)
    assert callable(pyfmi_interop.schema.build_schema)


def test_sysml_import() -> None:
    import pycps_sysml

    assert pycps_sysml.__version__ == "0.4.0"
    assert callable(pycps_sysml.load)
    assert callable(pycps_sysml.core_definitions)


def _distribution_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:  # pragma: no cover
        pytest.skip(f"{name} release wheel is not installed")


def test_pinned_ir_version() -> None:
    assert _distribution_version("pyfmi-interop") == "0.7.0"


def test_pinned_sysml_version() -> None:
    assert _distribution_version("pycps_sysml") == "0.4.0"


def test_messages_surface_is_available() -> None:
    from pyfmi_rpr import messages

    assert callable(messages.encode)
    assert callable(messages.decode)
    assert callable(messages.validate)
    assert messages.MESSAGE_TYPES["PhysicalEntity"] is messages.PhysicalEntity


def test_package_import_does_not_import_pysos() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys, pyfmi_rpr; "
            "print(sorted(m for m in sys.modules if m.startswith('pysos_')))",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    assert result.stdout.strip() == "[]"
