"""V5/R3 in the existing Garden. Positive replay and native exclusion are separate."""
import argparse
import contextlib
import fcntl
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile

import abgleich
import gegenprobe
from gegenprobe import require, sha

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
PACK = "d6ec72678fd284165436edb6bc1e710f2a62d8850f7c394a02cd14059b4b1d7a"
PREFIX = "HALVETH-RANG3-EXAKT/"
PINS = {
    "SHA256SUMS.txt": "a0957ea7cdfeb006bfa9d60b2aedc2b0c88b38a4698eb8187ffb535e307918c7",
    "basis/input.json": "4d0e2505247c25afab46325069dcd2a6bddf548345d8fcd4b94bb3e2d2aa7766",
    "basis/WEGE.json": "b96b13737bbb9ab02d88862f4d7a1d1ac3e9e81fe7c8c3a5e2ad694affba96c5",
    "STARTPLAENE.csv": "c0cccf099504ca19d0259437988538ded87a1b6fda5989d2211579e9257a41d4",
}
STEPS = ("zeugen", "prioritaet", "projektionen", "abschluss", "nahbereich")
BINDING = dict(pool="V5", field="GF(2)", archive=PACK, v5=gegenprobe.V5, inputs=PINS,
               K=76, rank=[1, 2, 3], starts=25, intermediate_K=79, near=12, far=13,
               support_threshold="floor(4*(f-1)/7)", seconds_per_completion=1800,
               cxx=["-std=c++17", "-O3", "-march=native", "-fopenmp"], threads=4,
               verifier="r3-2026-12-13.1", algorithm="HALVETH-RANG3-EXAKT/nachrechnen.py")


def unpack(path, root):
    with path.open("rb") as f:
        raw = f.read((16 << 20) + 1)
    require(sha(raw) == PACK, "R3 archive mismatch")
    with ZipFile(BytesIO(raw)) as z:
        entries = z.infolist()
        require(len(entries)==44 and sum(m.file_size for m in entries)<16<<20, "size")
        data = {}
        for m in entries:
            name = m.filename.removeprefix(PREFIX)
            require(m.filename.startswith(PREFIX) and name not in data and
                    not any(p in {"", ".", ".."} for p in name.split("/")) and
                    ":" not in name and "\\" not in name and
                    not stat.S_ISLNK(m.external_attr>>16), "archive member")
            data[name] = z.read(m)
    require(all(sha(data[k]) == v for k,v in PINS.items()), "pinned inputs")
    lines = data["SHA256SUMS.txt"].decode("ascii").splitlines()
    require(len(lines)==43 and sorted(lines)==sorted(
        sha(v)+"  "+k for k,v in data.items() if k!="SHA256SUMS.txt"), "manifest")
    for name,value in data.items():
        dest = root/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as f:
            f.write(value)


def bindings():
    files = [HERE/name for name in ("gegenprobe.py","abgleich.py","lauf.py","pruefstand.py")]
    files.append(PARENT/"garden_v5.py")
    return {p.name:sha(p.read_bytes()) for p in files}


def garden(root):
    sys.path.insert(0,str(PARENT))
    import garden_v5
    return garden_v5.garden(root),garden_v5.PINS


def folder(root):
    base = root
    for part in (".zero","garden","structure-r3"):
        base = base/part
        require(not base.is_symlink(),"linked queue")
    return base


def inputs(archive, v5):
    require(archive.is_file() and archive.stat().st_size<16<<20 and
            sha(archive.read_bytes())==PACK, "Exaktes R3-Archiv fehlt oder verändert")
    require(v5.is_file() and v5.stat().st_size<64<<20 and
            sha(v5.read_bytes())==gegenprobe.V5, "V5 fehlt oder verändert")


def queue(root, archive, v5, repeat):
    inputs(archive,v5)
    g,pins = garden(root)
    require(type(repeat) is int and 0<=repeat<=10**18,"repeat")
    compiler = Path(shutil.which("g++") or "NO_COMPILER").resolve(strict=True)
    env = dict(g.hardware(),threads=4,compiler=str(compiler),cxx_sha256=g.digest(compiler),
               cxx_version=subprocess.check_output([compiler,"--version"],text=True).splitlines()[0])
    common = dict(case="struktur",repetition_id=repeat,sha256=PACK,parameters=BINDING,
                  archive=str(archive),v5=str(v5),garden=str(root),garden_sha256=pins,
                  sources=bindings(),worker=str(HERE/"pruefstand.py"),hardware=env,
                  tools=dict(python=sys.executable,sha256=g.digest(sys.executable)),
                  budget=dict(cpu="0,2,4,6",threads=4,cycle_s=28800,wall_s=7200,
                              memory_mib=6144,log_mib=8,proof_mib=128,certificate_mib=32,
                              disk_reserve_mib=3072))
    return [dict(common,variant="R3-"+phase) for phase in STEPS]


def run(root, phase, v5, dest):
    log=dest/"replay.log"
    env=dict(os.environ, PYTHONOPTIMIZE="", PYTHONPATH="", CUDA_VISIBLE_DEVICES="",
             OMP_NUM_THREADS="4",OMP_DYNAMIC="FALSE")
    with log.open("x") as stream:
        if phase=="zeugen":
            argv=["pruefen.py"]
        else:
            argv=[str(HERE/"lauf.py"),phase,str(dest/"native")]
        subprocess.run([sys.executable,"-B","-u",*argv],cwd=root,stdout=stream,
                       stderr=subprocess.STDOUT,check=True,env=env)
    if phase=="zeugen":
        require("PASS source and log audit." in log.read_text(), "replay")
        return gegenprobe.verify(root,gegenprobe.pool_data(v5))
    if phase=="prioritaet":
        require("PASS 6 priority jobs" in log.read_text(),"priority")
        return {"group":95,"ids":[56,64,90,91,92,93]}
    require("PASS native replay "+phase in log.read_text(),phase)
    if phase=="nahbereich":
        return abgleich.near(root,dest/"native",log)
    if phase=="projektionen":
        return abgleich.projection(root,dest/"native")
    if phase=="abschluss":
        return abgleich.completion(root,dest/"native")
    raise ValueError(phase)


def worker():
    cwd=Path.cwd()
    j=json.loads((cwd/"job.json").read_bytes())
    root=Path(j["garden"])
    g,_=garden(root)
    archive,v5=Path(j["archive"]),Path(j["v5"])
    def validate():
        require(j in queue(root,archive,v5,j["repetition_id"]), "worker binding")
        require(cwd.parent==folder(root)/g.key(j) and cwd.name.isdigit(), "worker directory")
    validate()
    phase=j["variant"][3:]
    g.save(cwd/"checkpoint.json",dict(phase="R3_"+phase.upper()))
    with tempfile.TemporaryDirectory() as td:
        unpack(archive,Path(td))
        result=run(Path(td),phase,v5,cwd)
    validate()
    g.save(cwd/"details.json",result)
    g.save(cwd/"result.json",dict(execution="DONE",decision="R3_SECTION_VERIFIED",
           variant=j["variant"],source=PACK,detail_sha256=g.digest(cwd/"details.json"),
           log_sha256=g.digest(cwd/"replay.log")))


def inspect(g,base,jobs):
    status=base/"status.json"
    if not status.exists():
        return dict(phase="NOT_CHECKED", valid=[],missing=list(STEPS),full=False)
    s=g.load(status)
    valid=[]
    bad=[]
    for phase,j in zip(STEPS,jobs):
        dirname=base/g.key(j)
        dirs=[p for p in dirname.glob("*") if p.name.isdigit() and p.is_dir()]
        if not dirs:
            continue
        d=max(dirs,key=lambda p:int(p.name))
        if not (d/"complete.json").is_file():
            continue
        if not g.valid(d,j):
            bad.append(phase)
            continue
        r=g.load(d/"result.json")
        if (r.get("execution")!="DONE" or r.get("decision")!="R3_SECTION_VERIFIED" or
            r.get("source")!=PACK or r.get("variant")!=j["variant"] or
            g.digest(d/"details.json")!=r.get("detail_sha256") or
            g.digest(d/"replay.log")!=r.get("log_sha256")):
            bad.append(phase)
            continue
        valid.append(dict(phase=phase,job=g.key(j),attempt=d.name,receipt=g.digest(d/"complete.json"),
                          evidence=r["detail_sha256"]))
    missing=[p for p in STEPS if p not in [v["phase"] for v in valid]]
    same=s.get("cycle")==g.key([g.key(j) for j in jobs])
    complete=False
    if not same or bad:
        s["phase"]="INVALIDATED"
    elif s["phase"]=="DONE":
        saved=g.load(base/"results.json")
        complete=(not missing and not s["blocked"] and not s["timeouts"] and
                  s["done"]==s["total"]==len(STEPS) and saved["cycle"]==s["cycle"] and
                  [(x["id"],x["attempt"],x["marker"]) for x in saved["jobs"]]==
                  [(v["job"],v["attempt"],v["receipt"]) for v in valid])
        if not complete:
            s["phase"]="INVALIDATED"
    if s.get("running"):
        with (base/"active.lock").open("rb") as lock:
            try:
                fcntl.flock(lock,fcntl.LOCK_SH|fcntl.LOCK_NB)
            except BlockingIOError:
                pass
            else:
                s["phase"]="CONTROLLER_LOST"
    return dict(phase=s["phase"],cycle=s["cycle"],running=s.get("running"),
                next=s.get("next"),last_cycle_reused=s.get("reused"),blocked=s.get("blocked"),
                updated=s.get("updated"),pause_requested=(base/"pause").exists(),
                valid=valid,invalid=bad,missing=missing,full=complete)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("version","status","pruefen","start","weiter","pause"))
    parser.add_argument("--garden",type=Path,required=True)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--v5",type=Path,required=True)
    parser.add_argument("--messung",type=int)
    args=parser.parse_args()
    action=args.action
    if action!="start" and args.messung is not None:
        parser.error("--messung nur beim Start")
    root=args.garden.resolve(strict=True)
    archive,v5=args.archive.resolve(),args.v5.resolve()
    g,pins=garden(root)
    base=folder(root)
    inputs(archive,v5)
    info=dict(schema="halveth.r3.status.v1",action=action,source=str(HERE),binding=BINDING,
              sources=bindings(),garden_sources=pins,archive=str(archive),v5=str(v5),
              global_minimum="UNKNOWN",ranks_above_three="NOT_CHECKED")
    if action=="version":
        print(json.dumps(info,sort_keys=True))
        return 0
    req=base/"request.json"
    pause=base/"pause"
    rc=0
    if action=="pruefen":
        with tempfile.TemporaryDirectory() as td,tempfile.TemporaryDirectory() as logs:
            unpack(archive,Path(td))
            check=run(Path(td),"zeugen",v5,Path(logs))
            info["fresh"]=dict(witnesses=check["distinct"],edges=check["edges"],best=check["best"],
                               plan_order=check["plan_order_sha256"],equations="ANF+truth",
                               logs="REPLAYED",native_search=False)
    if action=="pause" and req.exists():
        pause.touch()
    if action in ("start","weiter"):
        base.mkdir(parents=True,exist_ok=True)
        with (base/"submit.lock").open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if action=="start":
                require(not pause.exists(),"Pausiert. Mit weiter fortsetzen.")
                jobs=queue(root,archive,v5,args.messung or 0)
                g.save(req,jobs)
            else:
                require(req.exists(),"Kein Auftrag")
                jobs=g.load(req)
                require(jobs==queue(root,archive,v5,jobs[0]["repetition_id"]), "Bindung verändert")
                pause.unlink(missing_ok=True)
            rc=g.process(base,jobs)
    if req.exists():
        jobs=g.load(req)
        info["measurement"]=jobs[0]["repetition_id"]
        current=queue(root,archive,v5,info["measurement"])
        state=inspect(g,base,current) if jobs==current else dict(phase="INVALIDATED",full=False)
    else:
        state=dict(phase="NOT_CHECKED",full=False,missing=list(STEPS))
    info["garden"]=state
    info["exclusion"]="EXCLUDED_FINITE" if state["full"] else "UNKNOWN"
    info["mode"]=("REPLAY_WITH_BOUND_RECEIPTS" if action=="pruefen" else
                  "GARDEN" if action in ("start","weiter") else "READBACK")
    if action in ("start","weiter"):
        info["new_sections"]=len(state.get("valid",[]))-(state.get("last_cycle_reused") or 0)
    print(json.dumps(info,sort_keys=True))
    return rc or (2 if state["phase"] in ("CONTROLLER_LOST","INVALIDATED","BLOCKED","INVALID_RESULT")
                  or (action in ("start","weiter") and not state["full"] and state["phase"]!="PAUSED") else 0)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    if len(sys.argv)==1 and Path("job.json").is_file():
        worker()
    else:
        raise SystemExit(main())
