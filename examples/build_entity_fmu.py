"""Build the predefined RPR entity definition into a standalone CS FMU."""

from __future__ import annotations

import argparse
from pathlib import Path

from pyfmi_rpr import build_entity_fmu

DEFAULT_OUT = Path("build") / "examples" / "entity"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help=f"output directory (default: {DEFAULT_OUT})",
    )
    args = parser.parse_args(argv)

    print(f"FMU: {build_entity_fmu(args.out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
