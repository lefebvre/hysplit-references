#!/usr/bin/env python3
"""Run one Oklahoma HYSPLIT input variant in a new output directory."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new run directory")
    parser.add_argument("--model", type=Path, required=True, help="path to hycs_std")
    parser.add_argument("--mode", choices=("stage4", "nam", "wet-off"), default="stage4")
    args = parser.parse_args()

    model = args.model.resolve()
    if not model.is_file() or not os.access(model, os.X_OK):
        parser.error(f"not an executable model: {model}")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for name in ("met", "rain", "bdyfiles"):
        (output / name).symlink_to(HERE / name, target_is_directory=True)
    control = HERE / ("variants/CONTROL.wet_off" if args.mode == "wet-off" else "CONTROL")
    setup = HERE / ("SETUP.CFG" if args.mode == "stage4" else "variants/SETUP.nam_rain.CFG")
    for source, name in (
        (control, "CONTROL"), (setup, "SETUP.CFG"), (HERE / "ASCDATA.CFG", "ASCDATA.CFG"),
        (HERE / "raindata.txt", "raindata.txt"),
    ):
        shutil.copyfile(source, output / name)

    run_log = output / "run.log"
    env = {key: value for key, value in os.environ.items() if not key.startswith("HYSF_")}
    env.update(OMP_NUM_THREADS="1", GFORTRAN_CONVERT_UNIT="big_endian")
    with run_log.open("w") as stream:
        result = subprocess.run(
            [model], cwd=output, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, env=env,
        )
    if (result.returncode or "Complete Hysplit" not in run_log.read_text() or
            any(not (output / name).is_file() or (output / name).stat().st_size == 0
                for name in ("cdump", "PARDUMP"))):
        parser.exit(1, f"HYSPLIT did not complete. See {run_log} and {output / 'MESSAGE'}.\n")
    print(f"{args.mode} completed. Outputs are in {output}")


if __name__ == "__main__":
    main()
