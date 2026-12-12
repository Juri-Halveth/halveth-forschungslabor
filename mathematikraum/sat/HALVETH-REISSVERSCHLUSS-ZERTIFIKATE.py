#!/usr/bin/env python3
"""HALVETH certificate sparsification: exact bounded checks and heuristic kernel search.
Standard library only. Does not read or modify any local project files.
Products are indexed (original equation, squarefree multiplier mask).
All certificates concern supplied equations f_i=0, not new measurements.
"""
import json, random, time, hashlib, platform
from itertools import combinations
from collections import Counter

SEED=20261211
WITNESS=[[0, 1, 2, 3, 4, 5, 13, 16, 17, 18, 37, 52, 67, 82], [3, 10, 18, 22, 25, 36, 50, 67, 69, 84, 88, 97, 98], [0, 16, 19, 21, 24, 25, 33, 35, 38, 56, 66, 84, 104], [0, 4, 10, 14, 18, 19, 21, 22, 35, 70, 73, 81, 88, 97, 100], [2, 11, 16, 22, 50, 81, 82, 88, 97, 98], [3, 6, 7, 9, 11, 34, 38, 44, 48, 66, 80, 98], [0, 1, 13, 16, 25, 28, 56, 69, 81, 82, 100, 104], [6, 14, 18, 22, 26, 28, 34, 42, 49, 52, 56, 67, 69, 88], [8, 10, 21, 22, 26, 33, 41, 49, 66, 73, 104], [0, 1, 13, 28, 35, 36, 37, 38, 41, 44, 68, 81, 112]]
ORIGINAL=[{'goal': [0, 1], 'factors': [[0, [0, 1, 2, 8, 10, 16, 17, 18, 33, 34, 40, 64, 65, 68, 72]], [1, [0, 1, 3, 5, 6, 17, 18, 20, 40, 65, 66, 68, 72]], [2, [1, 4, 16, 32]], [3, [1, 2, 4, 8, 32]], [4, [8, 32, 64]], [5, [4, 8]], [6, [2, 16]], [7, [1, 4, 16, 32]], [8, [1, 2, 8, 16, 32, 64]], [9, [2, 8, 16, 64]]]}, {'goal': [0, 2], 'factors': [[0, [1, 2, 3, 4, 5, 6, 8, 12, 16, 18, 33, 64, 65, 66]], [1, [4, 6, 8, 16, 17, 20, 64]], [2, [0, 32]], [3, [4, 8, 16, 32]], [4, [0, 1, 4, 8, 32, 64]], [5, [0, 1, 2, 16]], [6, [2]], [7, [1, 2, 4, 8, 64]], [8, [0, 1, 8, 16]], [9, [2, 16, 64]]]}, {'goal': [0, 4], 'factors': [[0, [1, 2, 8, 10, 17, 18, 32, 33, 34, 36, 64, 65, 72, 80]], [1, [0, 1, 2, 8, 9, 16, 20, 24, 33, 34, 40, 64, 65, 66, 68]], [2, [0, 2, 4, 8, 16, 32, 64]], [3, [4, 8, 16, 64]], [4, [0, 2, 4, 16, 64]], [5, [0, 2, 16, 32, 64]], [6, [4, 8, 32]], [7, [0, 1, 4, 8, 32, 64]], [8, [0, 64]], [9, [1, 2, 4, 8, 32, 64]]]}, {'goal': [0, 8], 'factors': [[0, [0, 1, 3, 4, 5, 10, 18, 24, 32, 34, 36, 40, 48, 64, 65, 66, 72, 80]], [1, [1, 2, 5, 9, 10, 17, 18, 20, 24, 33, 34, 40, 64, 65, 72]], [2, [0, 16, 32, 64]], [3, [2, 16, 32, 64]], [4, [0, 2, 32]], [5, [0, 4, 64]], [6, [0, 8]], [7, [1, 2, 4, 16, 64]], [8, [1, 8, 16, 32, 64]], [9, [1, 4, 8, 16, 32, 64]]]}, {'goal': [16], 'factors': [[0, [1, 9, 10, 12, 17, 18, 24, 34, 40, 64, 65, 68, 72, 80]], [1, [0, 4, 5, 8, 9, 10, 34, 40, 64, 68]], [2, [0, 4]], [3, [0, 2, 4, 32]], [4, [0, 1, 16, 32]], [5, [0, 1, 8, 16]], [6, [4, 16, 32, 64]], [7, [1, 8, 64]], [8, [0, 2, 16, 32, 64]], [9, [4, 8]]]}, {'goal': [32], 'factors': [[0, [0, 1, 4, 6, 10, 24, 33, 34, 48, 64, 68, 72]], [1, [1, 3, 6, 8, 9, 17, 18, 34, 40, 68, 72]], [2, [0, 4, 32]], [3, [1, 4]], [4, [4, 32]], [5, [0, 2, 8, 64]], [6, [4, 16, 32, 64]], [7, [1, 4, 8, 32, 64]], [8, [0, 1, 2, 16, 64]], [9, [2, 4, 8, 32]]]}, {'goal': [0, 64], 'factors': [[0, [0, 2, 3, 4, 5, 10, 16, 17, 18, 32, 34, 65, 66, 72]], [1, [1, 4, 6, 8, 10, 20, 40, 64]], [2, [0, 16, 64]], [3, [4, 8, 16, 32]], [4, [0, 1, 2, 8, 64]], [5, [0, 1]], [6, [2, 4, 64]], [7, [1, 4, 64]], [8, [0, 1, 4, 8, 16, 64]], [9, [0, 8, 64]]]}]

def indices(x):
    while x:
        t=x&-x; x^=t; yield t.bit_length()-1

def polyint(p):
    out=0
    for t in p: out^=1<<t
    return out

def product(p,m): return polyint(t|m for t in p)

def evalpoly(p,x): return sum(t&x==t for t in p)&1

def combine(columns,c):
    a=0
    for i in indices(c): a^=columns[i]
    return a

def basis(columns,order):
    rows={}; kernel=[]; work=0
    for i in order:
        a=columns[i]; c=1<<i
        while a:
            k=a.bit_length()-1
            if k not in rows:
                rows[k]=(a,c); break
            b,d=rows[k]; a^=b; c^=d; work+=1
        if not a: kernel.append(c)
    return rows,kernel,work

def solve(rows,goal):
    c=0
    while goal:
        k=goal.bit_length()-1
        if k not in rows:return None
        b,d=rows[k]; goal^=b; c^=d
    return c

def descend(c,moves,max_rounds=24):
    checks=0; improvements=0
    for _ in range(max_rounds):
        w=c.bit_count(); best=c
        for h in moves:
            z=c^h; k=z.bit_count(); checks+=1
            if k<w: best=z; w=k
        if best==c:break
        c=best; improvements+=1
    return c,checks,improvements

def optimize(columns,goals,start,restarts=48):
    rng=random.Random(SEED); order=list(range(len(columns)))
    best=start[:]; counts=Counter(); base,ker,work=basis(columns,order)
    counts['basis_xors']+=work
    for i,c in enumerate(best):
        best[i],a,b=descend(c,ker); counts['kernel_trials']+=a; counts['improvements']+=b
    for _ in range(restarts):
        rng.shuffle(order); rows,kk,w=basis(columns,order); counts['basis_xors']+=w
        for i,g in enumerate(goals):
            c=solve(rows,g); assert c is not None
            c,a,b=descend(c,kk,max_rounds=12); counts['kernel_trials']+=a; counts['improvements']+=b
            if c.bit_count()<best[i].bit_count():best[i]=c
    # Pair moves are computed in the original kernel basis. They remain kernel vectors.
    moves=list(dict.fromkeys(ker+[a^b for a,b in combinations(ker,2)]))
    counts['pair_move_pool']=len(moves)
    for i,c in enumerate(best):
        best[i],a,b=descend(c,moves,max_rounds=24); counts['kernel_trials']+=a; counts['improvements']+=b
        assert combine(columns,best[i])==goals[i]
        assert best[i].bit_count()<=start[i].bit_count()
    return best,len(base),len(ker),dict(counts)

def bounded_min(columns,goals,max_weight=4):
    """Exhaustive meet in middle for <=4 terms, not an unrestricted optimizer."""
    assert max_weight==4
    half={0:0}
    for i,a in enumerate(columns):
        c=1<<i
        if a not in half or c.bit_count()<half[a].bit_count():half[a]=c
    pairs=0
    for i,a in enumerate(columns):
        for k in range(i):
            b=a^columns[k]; c=(1<<i)|(1<<k); pairs+=1
            if b not in half or c.bit_count()<half[b].bit_count():half[b]=c
    results=[]; visits=0
    for goal in goals:
        best=None
        for a,c in half.items():
            visits+=1; d=half.get(a^goal)
            if d is not None:
                z=c^d
                if best is None or z.bit_count()<best.bit_count():best=z
        if best is not None:assert combine(columns,best)==goal
        results.append(best)
    return results,{'pair_candidates':pairs,'unique_half_syndromes':len(half),'join_visits':visits}

def exact_small(columns,goal):
    # Full subset search independent of the kernel heuristic.
    for w in range(len(columns)+1):
        for inds in combinations(range(len(columns)),w):
            a=0; c=0
            for i in inds:a^=columns[i]; c|=1<<i
            if a==goal:return c
    raise AssertionError('unreachable')

def factors(c,pairs):
    out={}
    for i in indices(c):
        k,m=pairs[i]; out.setdefault(k,[]).append(m)
    return [[k,sorted(v)] for k,v in sorted(out.items())]

def main():
    n=7; fs=WITNESS
    multipliers=[m for m in range(1<<n) if m.bit_count()<=2]
    pairs=[(i,m) for i in range(len(fs)) for m in multipliers]; ids={v:i for i,v in enumerate(pairs)}
    columns=[product(fs[i],m) for i,m in pairs]; goals=[polyint(v['goal']) for v in ORIGINAL]
    start=[]
    for cert,g in zip(ORIGINAL,goals):
        c=0
        for i,ms in cert['factors']:
            for m in ms:c^=1<<ids[i,m]
        assert combine(columns,c)==g; start.append(c)
    solutions=[x for x in range(1<<n) if not any(evalpoly(f,x) for f in fs)]
    assert solutions==[79]
    t=time.perf_counter(); best,rank,nullity,work=optimize(columns,goals,start); opt_ms=(time.perf_counter()-t)*1000
    t=time.perf_counter(); exact,mitm=bounded_min(columns,goals); exact_ms=(time.perf_counter()-t)*1000
    rows=[]
    for k,(g,c,d,e) in enumerate(zip(goals,start,best,exact)):
        if e is not None and e.bit_count()<d.bit_count():d=e
        f=factors(d,pairs)
        for x in range(1<<n):
            v=0
            for i,ms in f:v^=evalpoly(ms,x)&evalpoly(fs[i],x)
            assert v==evalpoly(ORIGINAL[k]['goal'],x)
        rows.append({'goal':ORIGINAL[k]['goal'],'original_terms':c.bit_count(),'optimized_terms':d.bit_count(),'lower_bound':e.bit_count() if e is not None else 5,'proven_minimum':e is not None,'factors':f})
    # Independent exhaustive tiny benchmarks of bounded exact search and heuristic.
    rng=random.Random(SEED); counts=Counter(); total_old=total_new=total_min=0
    for _ in range(120):
        m=rng.randint(7,14); dim=rng.randint(3,8); col=[rng.randrange(1<<dim) for _ in range(m)]
        initial=rng.randrange(1<<m); goal=combine(col,initial)
        rr,kk,_=basis(col,list(range(m))); c=solve(rr,goal); assert c is not None
        d,_,_=descend(c,kk+[a^b for a,b in combinations(kk,2)])
        opt=exact_small(col,goal); e=bounded_min(col,[goal])[0][0]
        assert (e is None)==(opt.bit_count()>4)
        if e is not None:assert e.bit_count()==opt.bit_count()
        assert combine(col,d)==goal and d.bit_count()>=opt.bit_count()
        counts['heuristic_optimal' if d.bit_count()==opt.bit_count() else 'heuristic_not_optimal']+=1
        counts['bounded_exact_found' if e is not None else 'bounded_exact_not_found']+=1
        total_old+=c.bit_count(); total_new+=d.bit_count(); total_min+=opt.bit_count()
    # Fixed negative control: local one/two kernel moves can get stuck.
    cc=[816,1010,940,483,521,243,498,268,195,913,634,70,358,591,654,964,449,937,32,35]
    gg=778; rr,kk,_=basis(cc,list(range(len(cc)))); c=solve(rr,gg)
    d,_,_=descend(c,kk+[a^b for a,b in combinations(kk,2)]); e=exact_small(cc,gg)
    assert combine(cc,d)==combine(cc,e)==gg and d.bit_count()==4 and e.bit_count()==3
    # Unique products across certificates: a shared replay can reuse these.
    shared_old=len({(i,m) for cert in ORIGINAL for i,ms in cert['factors'] for m in ms})
    shared_new=len({(i,m) for cert in rows for i,ms in cert['factors'] for m in ms})
    a=sum(x['original_terms'] for x in rows); b=sum(x['optimized_terms'] for x in rows)
    print(json.dumps({'experiment':'HALVETH bounded certificate sparsification','seed':SEED,'platform':platform.platform(),'witness_sha256':hashlib.sha256(json.dumps(fs,separators=(',',':')).encode()).hexdigest(),'witness':{'n':n,'solution':solutions[0],'product_columns':len(columns),'rank':rank,'nullity':nullity,'original_total_terms':a,'optimized_total_terms':b,'original_distinct_products':shared_old,'optimized_distinct_products':shared_new,'reduction_pct':100*(a-b)/a,'optimization_ms':opt_ms,'bounded_exact_ms':exact_ms,'optimization_work':work,'bounded_exact_work':mitm,'truth_table_identity_checks':len(rows)*(1<<n),'certificates':rows},'small_validation':{'cases':120,'counts':dict(counts),'basis_total_terms':total_old,'heuristic_total_terms':total_new,'exact_total_terms':total_min},'negative_control':{'columns':cc,'goal':gg,'initial_terms':c.bit_count(),'local_heuristic_terms':d.bit_count(),'exact_terms':e.bit_count()},'limits':'Degree <=2 original multipliers only. Kernel optimization is heuristic; exact meet-in-middle proves minimum only for weight <=4 or lower bound 5 otherwise. Tiny matrices synthetic and fully checked. Timings one run, separate from certificate validation. Not a general SAT solver. No modification of user files.','all_assertions_passed':True},indent=2))

if __name__=='__main__': main()
