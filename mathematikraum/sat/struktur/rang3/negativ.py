"""Fault injection after byte checks, using detached JSON values and log lines."""
import json
from pathlib import Path
import tempfile
import shutil
import sys
from gegenprobe import verify, pool_data, sha, require, rank
from abgleich import check_output, rows, normalized


def main(root, v5):
    result = {}
    def reject(name, fn, reason):
        try:
            fn()
        except ValueError as err:
            require(str(err)==reason, name+" rejected by unrelated rule: "+str(err))
            result[name] = str(err)
        else:
            raise RuntimeError(name + " accepted")
    require(rank([0,1,1,1<<63,1<<64,1<<127,(1<<127)|1])==4,"width")
    for record in (root/"SHA256SUMS.txt").read_text().splitlines():
        h,n=record.split('  ',1)
        require(sha((root/n).read_bytes())==h,"original")
    pool=pool_data(v5)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        shutil.copytree(root/"basis",tmp/"basis")
        graph=tmp/"basis/WEGE.json"
        data=json.loads(graph.read_bytes())
        raw=graph.read_bytes()
        # Flip the ANF constant in both copies to reach the actual equations.
        goals=pool["goals"][0]
        goals.remove(0) if 0 in goals else goals.append(0)
        data["goals"]=pool["goals"]
        graph.write_text(json.dumps(data))
        reject("goal",lambda:verify(tmp,pool),"ANF equation")
        graph.write_bytes(raw)
        pool=pool_data(v5)
        data=json.loads(raw)
        data["edges"][0][0]=1
        graph.write_text(json.dumps(data))
        reject("parent",lambda:verify(tmp,pool),"parent or mask")
        graph.write_bytes(raw)
        plan=pool["plans"][5]
        ix=next(i for i,v in enumerate(plan) if v and v!=1)
        plan[ix]^=1
        data=json.loads(raw)
        data["start"]=bytes(plan).hex()
        graph.write_text(json.dumps(data))
        reject("plan",lambda:verify(tmp,pool),"ANF equation")
    ref=rows(root/"protokoll/abschluss-95.log")
    for name,bad in [("id",["99999 "+ref[0].split(" ",1)[1]]+ref[1:]),
                     ("missing",ref[:-1]),("LIMIT",[ref[0].replace("EXCLUDED","LIMIT")]+ref[1:]),
                     ("HIT",[ref[0].replace("EXCLUDED","HIT")]+ref[1:]),
                     ("duplicate",[ref[1]]+ref[1:])]:
        reject(name,lambda:check_output(bad,ref),"incomplete, HIT, LIMIT or mismatch")
    # Change one row while keeping cardinality, old budget and the variable domain.
    from abgleich import load
    D=load(root)
    c,w,d,*s=map(int,rows(root/"protokoll/projektionen.log")[0].split())
    plan,f,U=D["cases"][c]
    p=D["plans"][str(plan)]
    A=D["A"]
    F=[a for a,v in zip(A,p) if v not in U]
    from gegenprobe import xor
    def check(support):
        rhs=xor(a for a,v in zip(A,p) if v in U and (U.index(v)&w).bit_count()%2)
        require(rank(F+[rhs^xor(A[i] for i in support)])==len(F),"syndrome")
    check(s)
    for j in range(290):
        if j not in s and not p[j] and rank(F+[A[s[-1]]^A[j]])>len(F):
            reject("support",lambda:check(s[:-1]+[j]),"syndrome")
            break
    require(len(result)==9,"fault count")
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
