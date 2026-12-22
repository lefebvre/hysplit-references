#!/usr/bin/env python3
"""Run a DC3 holdout using a new output directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
CASES=json.loads((HERE/"cases.json").read_text())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=CASES)
    parser.add_argument("output",type=Path)
    parser.add_argument("--model",type=Path,required=True)
    parser.add_argument("--mode",choices=("wet-off","native-rain","stage4"),default="wet-off")
    args=parser.parse_args()
    model=args.model.resolve()
    if not os.access(model, os.X_OK) or not model.is_file():
        parser.error(f"{model} is not an executable HYSPLIT model")
    case=CASES[args.case]
    inputs=HERE/args.case
    shared=HERE.parent/"oklahoma_hysplit"
    mode=args.mode
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    for name,path in (("met",inputs/"met"),("rain",inputs/"rain"),("bdyfiles",shared/"bdyfiles")):
        (output/name).symlink_to(path,target_is_directory=True)
    for src,name in ((shared/"ASCDATA.CFG","ASCDATA.CFG"),
                     (inputs/"CONTROL.wet_off" if mode=="wet-off" else inputs/"CONTROL","CONTROL")):
        shutil.copyfile(src,output/name)
    if mode=="stage4":
        (output/"raindata.txt").write_text((inputs/"rain/raindata.txt").read_text().replace("./\n","./rain/\n",1))
    (output/"SETUP.CFG").write_text((inputs/"SETUP.CFG").read_text().replace("KWET = 0",
                                       "KWET = 2" if mode=="stage4" else "KWET = 0"))
    env={key: value for key,value in os.environ.items() if not key.startswith("HYSF_")}
    env.update(OMP_NUM_THREADS="1",GFORTRAN_CONVERT_UNIT="big_endian")
    logfile=output/"run.log"
    with logfile.open("w") as log:
        result=subprocess.run([model],cwd=output,stdout=log,stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL,env=env)
    if (result.returncode or "Complete Hysplit" not in logfile.read_text() or
            any(not (output/name).is_file() or (output/name).stat().st_size==0
                for name in ("cdump","PARDUMP"))):
        parser.exit(1,f"HYSPLIT did not finish. See {logfile}\n")
    print(f"{case['name']} | {mode} | {output}")

if __name__=="__main__":
    main()
