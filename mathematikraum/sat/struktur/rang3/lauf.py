"""Observation adapter for the unmodified, separately pinned R3 package.
Run inside its validated temporary root. The controller checks hashes before launch.
"""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess as sp
import sys
import tempfile
import time

def digest(data):
    return hashlib.sha256(data).hexdigest()

def priority(folder):
    import nachrechnen as n
    n.sources()
    z=n.scalar((n.LOG/'projektionen.log').read_text().splitlines())
    jobs=n.partition(z)[95]
    ids=[j for j,t in enumerate(jobs) if t[0] in (49,281,624,640)]
    assert ids==[56,64,90,91,92,93]
    expected=n.audit_jobs(jobs,(n.LOG/'abschluss-95.log').read_text().splitlines())
    subset=[jobs[j] for j in ids]
    assert [t[:2] for t in subset]==[(49,2),(281,2),(624,2),(624,2),(640,2),(640,2)]
    # Restore the original IDs even on the wire, without changing the source kernel.
    lines=n.native_input(subset).splitlines()
    pos=291
    for j in ids:
        lines[pos]=str(j)+' '+lines[pos].split(' ',1)[1]
        pos+=3+int(lines[pos].split()[-1])
    assert pos==len(lines)
    data='\n'.join(lines)+'\n'
    exe=n.build('finish',folder)
    out=sp.check_output([exe,'1800'],input=data,text=True)
    ref=[f'{j} {jobs[j][0]} 2 EXCLUDED {expected[j][0]} {expected[j][1]}' for j in ids]
    assert sorted(out.splitlines())==sorted(ref)
    for j,line in zip(ids,ref):
        i,f,u=n.CASES[jobs[j][0]]
        print('95',line,'plan',i,'basis',u[1],u[2],u[4])
    print('PASS 6 priority jobs, included again in group 95')

def main():
    if not __debug__ or sys.flags.optimize:
        raise RuntimeError('Assertions required')
    phase=sys.argv[1]
    assert phase in ('prioritaet','projektionen','abschluss','nahbereich')
    dest=Path(sys.argv[2]).resolve()
    dest.mkdir(exist_ok=False)
    os.environ['OMP_NUM_THREADS']='4'
    os.environ['OMP_DYNAMIC']='FALSE'
    root=Path.cwd()
    assert digest((root/'basis/input.json').read_bytes())=='4d0e2505247c25afab46325069dcd2a6bddf548345d8fcd4b94bb3e2d2aa7766'
    assert digest((root/'basis/WEGE.json').read_bytes())=='b96b13737bbb9ab02d88862f4d7a1d1ac3e9e81fe7c8c3a5e2ad694affba96c5'
    manifest=(root/'SHA256SUMS.txt').read_text('ascii').splitlines()
    assert len(manifest)==43
    for row in manifest:
        sha,name=row.split('  ',1)
        assert (root/name).resolve().is_relative_to(root) and digest((root/name).read_bytes())==sha
    sys.path.insert(0,str(root))
    original=sp.run
    def observed(cmd,*args,**kwargs):
        name=Path(cmd[0]).name
        if name not in ('g++','projektionen','finish','fasern','rang2','rang3'):
            return original(cmd,*args,**kwargs)
        if name=='g++':
            assert list(cmd[1:5])==['-std=c++17','-O3','-march=native','-fopenmp'] and len(cmd)==8 and cmd[-2]=='-o'
        else:
            assert digest(Path(cmd[0]).read_bytes())==digest((dest/(name+'.elf')).read_bytes())
        start=time.monotonic()
        result=original(cmd,*args,**kwargs)
        if name=='g++':
            path=Path(cmd[-1])
            (dest/(path.name+'.elf')).write_bytes(path.read_bytes())
        # Preserve stdout, stderr and stdin even before the semantic comparison.
        key=name+'-'+str(len(list(dest.glob(name+'-*.json'))))
        row={'argv':[str(x) for x in cmd],'seconds':time.monotonic()-start,'rc':result.returncode}
        for part,data in [('in',kwargs.get('input')),('out',result.stdout),('err',result.stderr)]:
            if data is not None:
                raw=data.encode() if isinstance(data,str) else data
                row[part]=digest(raw)
                (dest/(key+'.'+part)).write_bytes(raw)
        (dest/(key+'.json')).write_text(json.dumps(row,sort_keys=True))
        return result
    sp.run=observed
    try:
        if phase=='prioritaet':
            with tempfile.TemporaryDirectory() as td:
                priority(Path(td))
        else:
            sys.argv=['nachrechnen.py','--teil',phase,'--threads','4']
            runpy.run_path('nachrechnen.py',run_name='__main__')
    finally:
        sp.run=original

if __name__=='__main__':
    main()
