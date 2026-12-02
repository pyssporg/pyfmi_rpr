"""The predefined RPR protocol and its communication FMU builder.

``pyfmi_rpr`` owns the RPR v2 attribute contract: the bundled SysML definition,
the flat attribute table and the RPR/DIS mapping. It builds one artifact, the
RPR entity communication FMU, as a thin wrapper over :mod:`pyfmi_interop`; the
wire schema is a build output and may include interop communication artifacts.

This package is not a runtime bridge, does not adapt arbitrary models, and has
no dependency on any ``pysos_*`` package.
"""

from __future__ import annotations

from .build import build_entity_fmu
from .definitions import rpr_entity
from .schema_paths import PROTO_TYPES, SCHEMA_PATHS
from .serialization import FRAME_MODE, RprSerialization, backend, register

__version__ = "0.3.0"

__all__ = [
    "FRAME_MODE",
    "PROTO_TYPES",
    "RprSerialization",
    "SCHEMA_PATHS",
    "__version__",
    "backend",
    "build_entity_fmu",
    "register",
    "rpr_entity",
]
