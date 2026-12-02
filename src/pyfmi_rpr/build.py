"""Build the predefined RPR entity communication FMU.

This is the only model-creation entry point in :mod:`pyfmi_rpr`.  It loads the
bundled ``rpr_entity.sysml`` definition with the SysML dialect, lowers it to a
:class:`~pyfmi_interop.ir.ModelDefinition`, registers the RPR serialization
backend, and hands the result to :mod:`pyfmi_interop` for code generation,
compilation and packaging.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from pyfmi_interop import BuildConfig, build_model, generate_model, package_fmu
from pyfmi_interop.core import DEFAULT_STRING_CAPACITY
from pyfmi_interop.ir import (
    DataType,
    Direction,
    ModelDefinition,
    Signal,
    assign_value_references,
    deterministic_guid,
)

from .definitions import rpr_entity
from .serialization import FRAME_MODE, backend, register, resolve_frame_mode

__all__ = ["build_entity_fmu"]

DEFAULT_NAME = "RprEntity"

_DATA_TYPES = {
    "real": DataType.REAL,
    "integer": DataType.INTEGER,
    "boolean": DataType.BOOLEAN,
    "string": DataType.STRING,
}

#: Ports of the bundled entity part and the direction each one exposes.
_SIGNAL_PORTS = (
    ("entityState", Direction.INPUT),
    ("peerState", Direction.OUTPUT),
)


def _identifier(text: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z_]", "_", text)
    if not cleaned:
        return DEFAULT_NAME
    if cleaned[0].isdigit():
        return f"_{cleaned}"
    return cleaned


def _load_architecture() -> Any:
    """Load the bundled definition with the SysML dialect only.

    The protocol is fixed, so this package does not need a generic SysML
    ingestion layer; the dialect plus its core definitions is enough to read
    the bundled file.
    """

    import pycps_sysml

    return pycps_sysml.load(rpr_entity(), pycps_sysml.core_definitions())


def _signal(
    name: str,
    attribute: Any,
    direction: Direction,
    *,
    initial: object | None = None,
) -> Signal:
    data_type = _DATA_TYPES[attribute.type_name.strip().lower()]
    return Signal(
        name=name,
        value_reference=1,
        data_type=data_type,
        direction=direction,
        initial=initial,
        capacity=DEFAULT_STRING_CAPACITY if data_type is DataType.STRING else 0,
    )


def _model_from_architecture(architecture: Any, *, name: str | None) -> ModelDefinition:
    """Lower the bundled ``RprEntity`` part to the FMI model definition.

    Parameters keep their authored defaults and bare names; the two signal
    ports are prefixed with the port name, exactly as the generated FMU
    exposes them (``entityState.<field>`` / ``peerState.<field>``).
    """

    try:
        definition = architecture.part_definitions[DEFAULT_NAME]
    except KeyError as error:
        raise ValueError(
            f"the bundled RPR definition must expose a {DEFAULT_NAME} part"
        ) from error

    signals: list[Signal] = []
    parameters = architecture.resolve_port(definition.ports["parameters"])
    if parameters is None:
        raise ValueError("the bundled RPR definition has no parameter port")
    for attribute in parameters.attributes.values():
        signals.append(
            _signal(
                attribute.name,
                attribute,
                Direction.PARAMETER,
                initial=attribute.value,
            )
        )

    for port_name, direction in _SIGNAL_PORTS:
        port = architecture.resolve_port(definition.ports[port_name])
        if port is None:
            raise ValueError(
                f"the bundled RPR definition has no {port_name!r} port"
            )
        for attribute in port.attributes.values():
            signals.append(
                _signal(f"{port_name}.{attribute.name}", attribute, direction)
            )

    model_name = _identifier(name or DEFAULT_NAME)
    return ModelDefinition(
        name=model_name,
        guid=deterministic_guid(model_name),
        step_size_s=None,
        realtime=False,
        signals=assign_value_references(signals),
        interface=definition.name,
    )


def build_entity_fmu(
    out_dir: str | Path,
    *,
    name: str | None = None,
    step_size_s: float | None = None,
    frame_mode: str = FRAME_MODE,
    build: bool = True,
    package: bool = True,
) -> Path:
    """Generate, build and package the RPR entity communication FMU.

    The bundled :func:`pyfmi_rpr.rpr_entity` definition is the only model
    source: there is no caller-supplied architecture or part selector.
    ``frame_mode`` must name a mode this backend can honour.

    Returns the FMU path when ``package`` is true, else the built library, else
    the generated model directory.
    """

    register()
    resolve_frame_mode(frame_mode)
    model = _model_from_architecture(_load_architecture(), name=name)
    if step_size_s is not None:
        from dataclasses import replace

        model = replace(model, step_size_s=step_size_s)

    root = Path(out_dir)
    model_dir = root / "model"
    build_dir = root / "build"
    generate_model(
        model,
        model_dir,
        config=BuildConfig(serialization=backend.name),
    )
    if not build:
        return model_dir

    library = build_model(model_dir, build_dir=build_dir)
    if not package:
        return library

    return package_fmu(model_dir, library, root / f"{model.name}.fmu")
