# SPDX-License-Identifier: MIT
"""Capture the Menu's real DSP uploads, using the engine's catalog producer."""
from pathlib import Path
import argparse,json,time
from common import work_root
from dsp_prepare import prepare as prepare_catalog,CaptureRequired

def prepare(work:Path,bios:Path,*,jobs=2,port=45474,captures:Path|None=None,library:Path|None=None):
    try:return prepare_catalog(work,bios,captures=captures)
    except CaptureRequired:
        from reference_build import ReferenceBuild
        from check_bios_composition import run_route
        generated=Path(json.loads((work/"reference/ipl.json").read_text())["generated"])
        library=library or work/"native/app/gcnllr-services/gcnllr-native-gx.dll"
        floor=ReferenceBuild(work,jobs,coverage=False,native_gx=library,dsp="lle")
        floor.configure(generated);floor.compile("gcn_boot")
        name="dsp-discovery-"+time.strftime("%Y%m%d-%H%M%S")
        session=run_route(work,bios,[],name,port,240,"lle")
        captures=session/"dsp-code"
    return prepare_catalog(work,bios,captures=captures)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work-root',required=True);p.add_argument('--bios',type=Path,required=True)
    p.add_argument('--captures',type=Path);p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--port',type=int,default=45474)
    a=p.parse_args();print(prepare(work_root(a.work_root),a.bios.resolve(),jobs=a.jobs,port=a.port,captures=a.captures))

if __name__=='__main__':main()
