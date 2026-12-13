"""Check native input/output, including empty targets, against original coordinates."""
from collections import Counter
import csv
from itertools import combinations
import json
from pathlib import Path
from gegenprobe import sha, rank, require, xor


def ids(file):
    with file.open(encoding="utf-8-sig") as src:
        return {int(row["case"]) for row in csv.DictReader(src, delimiter=";")}


def load(root):
    return json.loads((root / "basis/input.json").read_bytes())


def rows(path):
    return path.read_text().splitlines()


def normalized(raw):
    out = []
    for line in raw:
        i,w,d,*s = map(int,line.split())
        require(0<=i<705 and 1<=w<=7 and d==len(set(s))==len(s)
                and all(0<=x<290 for x in s), "invalid support")
        out.append((i,w,d,*sorted(s)))
    return sorted(out)


def projection(root,folder):
    D = load(root)
    A = D["A"]
    data = rows(folder/"projektionen-1.in")
    logs = rows(folder/"projektionen-1.err")
    raw = rows(folder/"projektionen-1.out")
    z = normalized(raw)
    require(len(data)==len(logs)==705 and len(z)==38879 and
            z==normalized(rows(root/"protokoll/projektionen.log")), "projections")
    weights = {}
    for entry in logs:
        parts=entry.split()
        require(len(parts)==18 and parts[1]=="w0..11" and parts[14]=="probes"
                and parts[16]=="seconds","log fields")
        weights[int(parts[0])]=[*map(int,parts[2:14]),int(parts[15])]
    wref = {int(r.split()[0]):list(map(int,r.split()[1:]))
            for r in rows(root/"protokoll/gewichte.log")}
    require(set(weights)==set(wref)==set(range(705)),"IDs")
    counts = Counter((c,w) for c,w,*_ in z)
    records = []
    for ci,line in enumerate(data):
        j,n,m,f,*rest=map(int,line.split())
        plan,f0,u=D["cases"][ci]
        p=D["plans"][str(plan)]
        require((j,n,f)==(ci,213+f0,f0) and 0<=m<63 and len(rest)==2*n+7+f, "task")
        ix,Q,T,I=rest[:n],rest[n:2*n],rest[2*n:2*n+7],rest[2*n+7:]
        require(I==[i for i,v in enumerate(p) if v in u and v!=0]
                and sorted(ix)==[i for i,v in enumerate(p) if v in u], "columns")
        projected=[0]*290
        for a,b in zip(ix,Q):
            projected[a]=b
        require(max(Q+T)<(1<<64) and rank(Q)==42+f and
                rank(x | (y<<128) for x,y in zip(A,projected))==119, "quotient map")
        for w,t in enumerate(T,1):
            require(t==xor(projected[a] for a in I if (w & u.index(p[a])).bit_count()%2),
                    "right side")
        require(weights[ci][:-1]==wref[ci][:-1], "weight histogram")
        records.append(dict(case=ci, start=plan, basis=[u[1],u[2],u[4]], f=f,
                            T=4*(f-1)//7, input_sha256=sha((line+'\n').encode()),
                            counts=[counts[ci,w] for w in range(1,8)]))
    return dict(records=records, empty=4935-len(counts), supports=len(z),
                changed_probe_counts=sum(weights[c][-1]!=wref[c][-1] for c in weights))


def jobs(root):
    """Second construction: classify by support union and the missing functional."""
    D=load(root)
    old=ids(root/"basis/REKONSTRUIERT-135.csv")
    rest=ids(root/"basis/OFFENE-40.csv")
    require(len(old)==135 and len(rest)==40 and rest<old,"historic groups")
    pairs={40:[],95:[],570:[]}
    zs=[[[] for w in range(8)] for c in range(705)]
    for ci,w,d,*ix in normalized(rows(root/"protokoll/projektionen.log")):
        zs[ci][w].append(frozenset(ix))
    for ci,(start,f,u) in enumerate(D["cases"]):
        p=D["plans"][str(start)]
        I={j for j,v in enumerate(p) if v and v in u}
        F=tuple(j for j,v in enumerate(p) if v not in u)
        t=[xor(D["A"][i] for i in I if (u.index(p[i])&w).bit_count()%2) for w in range(8)]
        k=f-1
        L=4*k//7+1
        seen=set()
        group=40 if ci in rest else (95 if ci in old else 570)
        def record(kind,g,func):
            r=k-len(g)
            cap=f-14-len(I&g)
            require(0<=cap and 0<=(r if kind==2 else 2*r//3)<=8, "residual")
            pairs[group].append((ci,kind,r,cap,F,tuple(sorted(g)),tuple(t[w] for w in func)))
        for a in range(1,8):
            b,c=[w for w in range(1,8) if w!=a][:2]
            if c==a^b:
                c=next(w for w in range(c+1,8) if w not in (a,b,a^b))
            for s in zs[ci][a]:
                size=len(s)
                if 4*k-size>=6*L and 2*(k-size)//3>=L-size//2:
                    record(1,s,[b,c,b^c])
        for a,b in combinations(range(1,8),2):
            plane=frozenset((a,b,a^b))
            outside=[w for w in range(1,8) if w not in plane]
            for x in zs[ci][a]:
                for y in zs[ci][b]:
                    both=x|y
                    if len(both)>k or len(I&both)>f-14:
                        continue
                    if len(both)<=2*k-2*L and (plane,both) not in seen:
                        seen.add((plane,both))
                        record(2,both,[min(outside)])
                    for c in outside:
                        if c<=b:
                            continue
                        for z in zs[ci][c]:
                            total=both|z
                            require(len(total)>k or len(total&I)>f-14 or len(total-I)<13,
                                    "triple candidate needs reconstruction")
    for group in pairs.values():
        group.sort(key=lambda t:(-t[2],t[0],t[1],t[5],t[6]))
    return pairs


def check_output(lines, ref):
    require(len(lines)==len(ref) and sorted(lines)==sorted(ref) and
            all(len(x.split())==6 and x.split()[3]=="EXCLUDED" for x in lines), "incomplete, HIT, LIMIT or mismatch")


def completion(root,folder):
    D=load(root)
    derived=jobs(root)
    records=[]
    for n,g in enumerate((570,95,40)):
        tasks=derived[g]
        lines=rows(folder/f"finish-{n}.in")
        require(lines[0]==f"290 {len(tasks)}", "size")
        require(lines[1:291]==[f"{a>>64} {a%(2**64)}" for a in D["A"]],"product matrix")
        result=rows(folder/f"finish-{n}.out")
        expected=rows(root/f"protokoll/abschluss-{g}.log")
        check_output(result,expected)
        by_id={int(r.split()[0]):r for r in result}
        require(len(by_id)==len(tasks),"job IDs")
        off=291
        for j,(ci,kind,r,cap,F,giv,t) in enumerate(tasks):
            plan=D["cases"][ci][0]
            p=D["plans"][str(plan)]
            indices=sorted(set(range(290))-set(F)-set(giv))
            values=[a for i in indices for a in (i,int(p[i]>0))]
            payload=[j,ci,kind,r,cap,len(F),len(giv),len(indices),len(t),*F,*giv,*values]
            for a in t:
                payload.extend([a>>64,a%(2**64)])
            text='\n'.join(lines[off:off+3+len(t)])+'\n'
            require(list(map(int,text.split()))==payload,"job content")
            off+=3+len(t)
            q=by_id[j].split()
            require([int(i) for i in q[:3]]==[j,ci,kind],"job mapping")
            records.append(dict(group=g,id=j,case=ci,plan=plan,kind=kind,R=r,old_cap=cap,
                                input_sha256=sha(text.encode()),output=by_id[j]))
        require(off==len(lines),"trailing task")
    require(Counter(t["kind"] for t in records)=={1:1232,2:1044},"task types")
    return dict(records=records)


def near(root,folder,log):
    expected=rows(root/"protokoll/nahbereich.log")
    got=rows(log)
    j=got.index(expected[0])
    require(got[j:j+len(expected)]==expected, "near result mismatch")
    D=load(root)
    p=list(D["plans"].values())
    A=[f"{a>>64} {a%(2**64)}" for a in D["A"]]
    body=A+[" ".join(map(str,plan)) for plan in p]
    require(rows(folder/"fasern-0.in")==["290 25 7"]+body and rows(folder/"fasern-0.out")==[]
            and rows(folder/"fasern-0.err")==[expected[0].removeprefix("PASS rank 1 ")], "rank 1")
    require(rows(folder/"rang3-84.in")==["290 7 25"]+body, "rank 3 inputs")
    native=rows(folder/"rang3-84.out")
    starts3=["E "+" ".join(line.split()[2:]) for line in expected if line.startswith("Start ")]
    require(len(starts3)==25 and sorted(native)==sorted(starts3), "rank 3 per start")
    starts=list(range(25))
    result=[]
    for i,cap in enumerate((6,7,8)):
        inp=rows(folder/f"rang2-{i}.in")
        raw=rows(folder/f"rang2-{i}.out")
        require(len(raw)==len(starts) and inp==[f'290 7 {len(starts)}']+
                [f"{a>>64} {a%(2**64)}" for a in D["A"]]+
                [' '.join(map(str,p[k])) for k in starts],"rank-2 inputs")
        pending=[]
        for z,(k,line) in enumerate(zip(starts,raw)):
            v=line.split()
            require(v[0]=='E' and len(v)==13 and int(v[1])==z and int(v[2])==77
                    and int(v[3])==sum(a.bit_count() for a in p[k]) and
                    int(v[7])==int(int(v[6])<=cap) and int(v[11])==0,"rank-2 record")
            if v[7]=='0':
                pending.append(k)
            result.append(dict(plan=list(D["plans"])[k],cap=cap,output=line))
        starts=pending
    require(not starts,"rank-2 coverage")
    return dict(rank2=result, summary=expected)


if __name__=="__main__":
    import sys
    d,w=map(Path,sys.argv[1:3])
    root=d/"HALVETH-RANG3-EXAKT"
    for name in sys.argv[3:]:
        data={"projektionen":lambda:projection(root,d/name),
              "abschluss":lambda:completion(root,d/name),
              "nahbereich":lambda:near(root,d/name,w/(name+".log"))}[name]()
        (w/(name+".json")).write_text(json.dumps(data,sort_keys=True))
        print(name,len(data.get("records",[])),data.get("empty"),data.get("changed_probe_counts"))
