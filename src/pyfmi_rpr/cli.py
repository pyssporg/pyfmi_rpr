"""Command line entry points for building the RPR communication FMU."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .build import DEFAULT_NAME, build_entity_fmu
from .definitions import rpr_entity
from .serialization import FRAME_MODE, FRAME_MODES


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``pyfmi_rpr`` command line."""

    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            fmu = build_entity_fmu(
                args.out,
                name=args.name,
                step_size_s=args.step_size,
                frame_mode=args.frame_mode,
            )
            print(f"FMU: {fmu}")
            return 0
        if args.command == "protocol":
            print(rpr_entity())
            return 0
    except (OSError, ValueError, NotImplementedError) as exc:
        print(f"pyfmi_rpr: {exc}", file=sys.stderr)
        return 2
    parser.print_help()
    return 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pyfmi_rpr")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build = subparsers.add_parser(
        "build", help="build the RPR entity communication FMU"
    )
    build.add_argument(
        "--out",
        type=Path,
        required=True,
        help="output directory for the generated sources, build and FMU",
    )
    build.add_argument(
        "--name",
        default=None,
        help=f"FMU model name (default: {DEFAULT_NAME})",
    )
    build.add_argument(
        "--step-size",
        type=float,
        default=None,
        help="default experiment step size in seconds",
    )
    build.add_argument(
        "--frame-mode",
        choices=FRAME_MODES,
        default=FRAME_MODE,
        help=f"frame representation (default: {FRAME_MODE})",
    )

    subparsers.add_parser(
        "protocol", help="print the bundled RPR SysML definition path"
    )
    return parser
