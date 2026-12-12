#!/usr/bin/env python3
"""Joint Boolean certificate support optimization, deterministic, stdlib only.
No external data needed. No original project files accessed or modified.
Input polynomials and certificates from the historical 7-bit witness.
"""
import json, random, time, hashlib, platform
from statistics import median
from itertools import combinations
from collections import Counter
from functools import reduce
from operator import or_, xor
SEED=20261211
WITNESS=[[0, 1, 2, 3, 4, 5, 13, 16, 17, 18, 37, 52, 67, 82], [3, 10, 18, 22, 25, 36, 50, 67, 69, 84, 88, 97, 98], [0, 16, 19, 21, 24, 25, 33, 35, 38, 56, 66, 84, 104], [0, 4, 10, 14, 18, 19, 21, 22, 35, 70, 73, 81, 88, 97, 100], [2, 11, 16, 22, 50, 81, 82, 88, 97, 98], [3, 6, 7, 9, 11, 34, 38, 44, 48, 66, 80, 98], [0, 1, 13, 16, 25, 28, 56, 69, 81, 82, 100, 104], [6, 14, 18, 22, 26, 28, 34, 42, 49, 52, 56, 67, 69, 88], [8, 10, 21, 22, 26, 33, 41, 49, 66, 73, 104], [0, 1, 13, 28, 35, 36, 37, 38, 41, 44, 68, 81, 112]]
ORIGINAL=[{'goal': [0, 1], 'factors': [[0, [0, 1, 2, 8, 10, 16, 17, 18, 33, 34, 40, 64, 65, 68, 72]], [1, [0, 1, 3, 5, 6, 17, 18, 20, 40, 65, 66, 68, 72]], [2, [1, 4, 16, 32]], [3, [1, 2, 4, 8, 32]], [4, [8, 32, 64]], [5, [4, 8]], [6, [2, 16]], [7, [1, 4, 16, 32]], [8, [1, 2, 8, 16, 32, 64]], [9, [2, 8, 16, 64]]]}, {'goal': [0, 2], 'factors': [[0, [1, 2, 3, 4, 5, 6, 8, 12, 16, 18, 33, 64, 65, 66]], [1, [4, 6, 8, 16, 17, 20, 64]], [2, [0, 32]], [3, [4, 8, 16, 32]], [4, [0, 1, 4, 8, 32, 64]], [5, [0, 1, 2, 16]], [6, [2]], [7, [1, 2, 4, 8, 64]], [8, [0, 1, 8, 16]], [9, [2, 16, 64]]]}, {'goal': [0, 4], 'factors': [[0, [1, 2, 8, 10, 17, 18, 32, 33, 34, 36, 64, 65, 72, 80]], [1, [0, 1, 2, 8, 9, 16, 20, 24, 33, 34, 40, 64, 65, 66, 68]], [2, [0, 2, 4, 8, 16, 32, 64]], [3, [4, 8, 16, 64]], [4, [0, 2, 4, 16, 64]], [5, [0, 2, 16, 32, 64]], [6, [4, 8, 32]], [7, [0, 1, 4, 8, 32, 64]], [8, [0, 64]], [9, [1, 2, 4, 8, 32, 64]]]}, {'goal': [0, 8], 'factors': [[0, [0, 1, 3, 4, 5, 10, 18, 24, 32, 34, 36, 40, 48, 64, 65, 66, 72, 80]], [1, [1, 2, 5, 9, 10, 17, 18, 20, 24, 33, 34, 40, 64, 65, 72]], [2, [0, 16, 32, 64]], [3, [2, 16, 32, 64]], [4, [0, 2, 32]], [5, [0, 4, 64]], [6, [0, 8]], [7, [1, 2, 4, 16, 64]], [8, [1, 8, 16, 32, 64]], [9, [1, 4, 8, 16, 32, 64]]]}, {'goal': [16], 'factors': [[0, [1, 9, 10, 12, 17, 18, 24, 34, 40, 64, 65, 68, 72, 80]], [1, [0, 4, 5, 8, 9, 10, 34, 40, 64, 68]], [2, [0, 4]], [3, [0, 2, 4, 32]], [4, [0, 1, 16, 32]], [5, [0, 1, 8, 16]], [6, [4, 16, 32, 64]], [7, [1, 8, 64]], [8, [0, 2, 16, 32, 64]], [9, [4, 8]]]}, {'goal': [32], 'factors': [[0, [0, 1, 4, 6, 10, 24, 33, 34, 48, 64, 68, 72]], [1, [1, 3, 6, 8, 9, 17, 18, 34, 40, 68, 72]], [2, [0, 4, 32]], [3, [1, 4]], [4, [4, 32]], [5, [0, 2, 8, 64]], [6, [4, 16, 32, 64]], [7, [1, 4, 8, 32, 64]], [8, [0, 1, 2, 16, 64]], [9, [2, 4, 8, 32]]]}, {'goal': [0, 64], 'factors': [[0, [0, 2, 3, 4, 5, 10, 16, 17, 18, 32, 34, 65, 66, 72]], [1, [1, 4, 6, 8, 10, 20, 40, 64]], [2, [0, 16, 64]], [3, [4, 8, 16, 32]], [4, [0, 1, 2, 8, 64]], [5, [0, 1]], [6, [2, 4, 64]], [7, [1, 4, 64]], [8, [0, 1, 4, 8, 16, 64]], [9, [0, 8, 64]]]}]
INDIVIDUAL=[{'goal': [0, 1], 'factors': [[0, [0, 1, 4, 9, 18, 24, 34]], [1, [1, 6, 8, 40, 65, 66, 96]], [2, [4, 5, 6, 16, 24]], [3, [36, 72]], [4, [0, 5, 6, 17]], [6, [10, 33, 34, 65]], [7, [2, 3, 65, 72, 96]], [8, [18]], [9, [72]]]}, {'goal': [0, 2], 'factors': [[0, [1, 66]], [1, [8, 17, 65, 80]], [2, [2, 4, 9, 16]], [3, [0, 3, 20, 68]], [4, [12, 20]], [5, [3, 4, 9, 18, 24, 65, 96]], [6, [5, 6, 18, 20, 66]], [7, [8, 10, 16, 18, 96]], [8, [6]], [9, [1, 24, 65]]]}, {'goal': [0, 4], 'factors': [[0, [24, 33]], [1, [1, 5, 8, 12, 16]], [2, [16, 33]], [3, [0, 4, 10, 48]], [4, [9, 17, 24, 32, 72]], [5, [2, 24, 65]], [6, [5, 9, 12, 17, 18, 72]], [7, [2, 10, 16, 32, 64]], [8, [3, 4, 17, 34, 64]]]}, {'goal': [0, 8], 'factors': [[0, [17, 34]], [1, [5, 17, 80]], [2, [0, 10, 17, 40, 48, 66]], [3, [12, 20, 33, 66, 80]], [4, [16, 18, 24, 33, 64]], [5, [20, 65]], [6, [9, 40]], [7, [5, 9, 33, 36]], [8, [0, 33, 80, 96]], [9, [9, 18]]]}, {'goal': [16], 'factors': [[0, [2, 33]], [1, [3, 65, 80]], [2, [2, 3, 17, 48, 72]], [3, [5, 6, 10, 33]], [4, [16, 68, 72]], [5, [2, 5, 6, 10, 65]], [6, [2, 9]], [7, [2, 5, 33, 66]], [8, [3, 10, 33, 72]], [9, [3]]]}, {'goal': [32], 'factors': [[0, [2, 66, 80]], [1, [1, 4, 8, 10, 17, 33]], [2, [16, 17, 34, 48]], [3, [3, 20, 32]], [4, [10, 18, 48, 96]], [5, [20]], [6, [10, 20]], [7, [0, 5, 16, 24, 72]], [8, [6, 24, 34, 80]], [9, [36, 48]]]}, {'goal': [0, 64], 'factors': [[0, [2, 3, 10, 17, 20, 36, 48]], [1, [17, 66, 96]], [2, [0, 48, 64]], [3, [5, 36, 48, 66]], [4, [4, 12, 16, 34]], [5, [6, 16]], [6, [5, 16, 17, 20, 34, 66]], [7, [64]], [8, [5, 6, 33, 80]], [9, [6, 17, 18, 24]]]}]

def indices(v):
    while v:
        t=v&-v; v^=t; yield t.bit_length()-1

def polyint(p): return reduce(xor,(1<<t for t in p),0)
def product(p,m): return polyint(t|m for t in p)
def evalpoly(p,x): return sum(t&x==t for t in p)&1
def combine(columns,c):return reduce(xor,(columns[i] for i in indices(c)),0)
def union(cs):return reduce(or_,cs,0)
def score(cs):return union(cs).bit_count(),sum(c.bit_count() for c in cs)

def basis(columns,order,work):
    rows={}; kernel=[]
    for i in order:
        a=columns[i]; c=1<<i
        while a:
            k=a.bit_length()-1
            if k not in rows:
                rows[k]=(a,c);break
            b,d=rows[k];a^=b;c^=d;work['basis_xors']+=1
        if not a:kernel.append(c)
    work['basis_builds']+=1;work['basis_columns']+=len(order)
    return rows,kernel

def solve(rows,g,work):
    c=0
    while g:
        k=g.bit_length()-1
        if k not in rows:return None
        b,d=rows[k];g^=b;c^=d;work['solve_xors']+=1
    return c

def solve_all(rows,goals,work):
    cs=[solve(rows,g,work) for g in goals]
    return cs if all(c is not None for c in cs) else None

def masks(cs,m):
    out=[0]*m
    for k,c in enumerate(cs):
        for i in indices(c):out[i]|=1<<k
    return out

def best_move(cs,m,moves,work):
    """For each kernel vector h, optimize *all* goal coefficients of h jointly.
    No enumeration of 2^k masks: a useful nonzero mask must occur in h's support.
    Objective lexicographic: unique products first, then total references.
    """
    row=masks(cs,m); best=(0,0); pick=None
    for h in moves:
        freq=Counter(row[i] for i in indices(h)); w=h.bit_count(); z=freq.get(0,0)
        work['kernel_moves']+=1;work['kernel_support_visits']+=w
        for v,count in freq.items():
            if not v or count<z:continue
            # Cost of toggling h in each selected goal.
            delta_terms=sum(w-2*(h&cs[k]).bit_count() for k in indices(v))
            delta=(z-count,delta_terms);work['mask_scores']+=1
            if delta<best:best=delta;pick=(h,v)
    if pick is None:return cs
    h,v=pick;out=[c^h if (v>>k)&1 else c for k,c in enumerate(cs)]
    assert score(out)<score(cs)
    work['joint_improvements']+=1
    return out

def optimize(columns,goals,starts,seed=SEED,restarts=96,pair_rounds=6):
    rng=random.Random(seed);work=Counter();m=len(columns);order=list(range(m))
    best=min(starts,key=score)[:];trace=[{'phase':'input','support':score(best)[0],'terms':score(best)[1]}]
    # Different shared pivot bases; each yields valid simultaneous certificates.
    for t in range(restarts):
        rng.shuffle(order)
        if t%3==0:
            active=union(best);order.sort(key=lambda i:not ((active>>i)&1))
        b,k=basis(columns,order,work);cs=solve_all(b,goals,work)
        assert cs is not None
        if score(cs)<score(best):best=cs;trace.append({'phase':'basis','support':score(best)[0],'terms':score(best)[1]})
    # Build relations using current common products first. This exposes useful exchanges.
    for round_no in range(pair_rounds):
        active=union(best);rng.shuffle(order);order.sort(key=lambda i:not ((active>>i)&1))
        b,k=basis(columns,order,work);cs=solve_all(b,goals,work);assert cs is not None
        if score(cs)<score(best):best=cs;trace.append({'phase':'shared_basis','support':score(best)[0],'terms':score(best)[1]})
        for _ in range(32):
            cs=best_move(best,m,k,work)
            if score(cs)>=score(best):break
            best=cs;trace.append({'phase':'kernel','support':score(best)[0],'terms':score(best)[1]})
        # bounded pair expansion, not a proof of global optimum
        moves=[a^b for a,b in combinations(k,2)]
        work['pair_moves_generated']+=len(moves)
        cs=best_move(best,m,moves,work)
        if score(cs)<score(best):best=cs;trace.append({'phase':'pair_kernel','support':score(best)[0],'terms':score(best)[1]})
    assert all(combine(columns,c)==g for c,g in zip(best,goals))
    return best,dict(work),trace

def encode(certs,ids):
    return [reduce(xor,(1<<ids[i,m] for i,ms in c['factors'] for m in ms),0) for c in certs]

def exact_small(columns,goals):
    # independent search over common support; enumerate span of subset by explicit XORs.
    checks=0
    for w in range(len(columns)+1):
        for inds in combinations(range(len(columns)),w):
            checks+=1;span={0}
            for i in inds:span|={v^columns[i] for v in span}
            if all(g in span for g in goals):return w,checks
    raise AssertionError('unreachable')

def lower_bound(columns,goals):
    # Every nonzero vector in the goal span must have a representation of weight >=d.
    # Exhaustively search representations through weight four via pair meet-in-middle.
    half={0:0}
    for i,a in enumerate(columns):half[a]=min(half.get(a,1),1)
    for i,a in enumerate(columns):
        for j in range(i):
            v=a^columns[j];half[v]=min(half.get(v,2),2)
    span={0}
    for g in goals:span|={v^g for v in span}
    r=(len(span)-1).bit_length();assert len(span)==1<<r
    nonzero=span-{0};d=5;witness=None;checks=0
    # Find global minimum distance lower bound across goal combinations.
    for goal in sorted(nonzero):
        for a,w in half.items():
            checks+=1
            v=half.get(a^goal)
            if v is not None and w+v<d:d=w+v;witness=goal
    assert d>=1
    # Singleton bound for any linear section of the surjection onto the goal space.
    # Griesmer is stronger for binary linear codes; use the elementary Singleton only.
    return {'goal_dimension':r,'minimum_weight_lower_bound':d,'singleton_support_lower_bound':r+d-1,
            'half_syndromes':len(half),'join_visits':checks,'goal_combinations':len(nonzero),'example_goal_with_weight_le4':witness}

def cert_rows(cs,pairs):
    out=[]
    for orig,c in zip(ORIGINAL,cs):
        f={}
        for j in indices(c):
            i,m=pairs[j];f.setdefault(i,[]).append(m)
        out.append({'goal':orig['goal'],'terms':c.bit_count(),'factors':[[i,sorted(ms)] for i,ms in sorted(f.items())]})
    return out

def verify(cs,columns,goals,pairs):
    for c,g in zip(cs,goals):assert combine(columns,c)==g
    checks=0
    for c,g in zip(cert_rows(cs,pairs),ORIGINAL):
        for x in range(128):
            v=0
            for i,ms in c['factors']:v^=evalpoly(ms,x)&evalpoly(WITNESS[i],x)
            assert v==evalpoly(g['goal'],x);checks+=1
    return checks

def main():
    fs=WITNESS;n=7;mult=[m for m in range(1<<n) if m.bit_count()<=2]
    pairs=[(i,m) for i in range(len(fs)) for m in mult];ids={p:j for j,p in enumerate(pairs)}
    columns=[product(fs[i],m) for i,m in pairs];goals=[polyint(v['goal']) for v in ORIGINAL]
    start=encode(ORIGINAL,ids);individual=encode(INDIVIDUAL,ids)
    assert score(start)==(113,395) and score(individual)==(160,250)
    assert [x for x in range(128) if not any(evalpoly(f,x) for f in fs)]==[79]
    for cs in (start,individual):verify(cs,columns,goals,pairs)
    t=time.perf_counter();best,work,trace=optimize(columns,goals,[start,individual]);ms=(time.perf_counter()-t)*1000
    t=time.perf_counter();lower=lower_bound(columns,goals);lb_ms=(time.perf_counter()-t)*1000
    checks=verify(best,columns,goals,pairs)
    assert score(best)<=score(start)
    # Separate shared replay benchmark: plan extraction outside timing; polynomial
    # products reconstructed once per active column, then reused for every goal.
    plans={name:[list(indices(c)) for c in cs] for name,cs in [('original',start),('individual',individual),('joint',best)]}
    active={name:sorted(set(i for row in plan for i in row)) for name,plan in plans.items()}
    def replay(name):
        cache={i:product(fs[pairs[i][0]],pairs[i][1]) for i in active[name]}
        return [reduce(xor,(cache[i] for i in row),0) for row in plans[name]]
    times={name:[] for name in plans}; rr=random.Random(SEED+2)
    for _ in range(9):
        names=list(plans);rr.shuffle(names)
        for name in names:
            t=time.perf_counter_ns()
            for _ in range(100): got=replay(name)
            times[name].append((time.perf_counter_ns()-t)/100/1000)
            assert got==goals
    replay_stats={name:{'median_us':median(ts),'runs':len(ts),'replays_per_run':100,'products':len(active[name]),'xor_accumulations':sum(len(row) for row in plans[name]),'input_term_visits':sum(len(fs[pairs[i][0]]) for i in active[name])} for name,ts in times.items()}
    # Exact small comparison on random systems with several goals.
    rng=random.Random(SEED+1);stats=Counter();negative=None;subset_checks=0
    for j in range(120):
        m=rng.randint(6,12);dim=rng.randint(3,8);k=rng.randint(2,4)
        cols=[rng.randrange(1<<dim) for _ in range(m)];gg=[combine(cols,rng.randrange(1<<m)) for _ in range(k)]
        b,_=basis(cols,list(range(m)),Counter());c=solve_all(b,gg,Counter());assert c is not None
        d,_,_=optimize(cols,gg,[c],seed=SEED+j,restarts=12,pair_rounds=2)
        opt,v=exact_small(cols,gg);subset_checks+=v
        assert score(d)[0]>=opt and score(d)<=score(c)
        stats['cases']+=1;stats['initial_support']+=score(c)[0];stats['optimized_support']+=score(d)[0];stats['exact_support']+=opt
        stats['optimal' if score(d)[0]==opt else 'not_optimal']+=1
        if score(d)[0]>opt and negative is None:negative={'columns':cols,'goals':gg,'heuristic':score(d)[0],'exact':opt}
    out={'experiment':'HALVETH joint certificate support','seed':SEED,'platform':platform.platform(),'witness_sha256':hashlib.sha256(json.dumps(fs,separators=(',',':')).encode()).hexdigest(),
         'original':{'distinct_products':score(start)[0],'total_terms':score(start)[1]},'individual':{'distinct_products':score(individual)[0],'total_terms':score(individual)[1]},
         'joint':{'distinct_products':score(best)[0],'total_terms':score(best)[1],'optimization_ms':ms,'work':work,'trace':trace,'certificates':cert_rows(best,pairs),'identity_checks':checks},
         'bounds':{**lower,'upper_bound':score(best)[0],'bound_ms':lb_ms,'proven_minimum':lower['singleton_support_lower_bound']==score(best)[0]},
         'small_validation':{**stats,'exact_subset_checks':subset_checks,'negative_control':negative},'solution':79,'shared_replay':replay_stats,
         'limits':'Joint support heuristic, not general global optimum; degree <=2; shared product count is symbolic support cost not runtime for solving; timing excludes independent verification and bounds. Small exact tests use explicit subsets. No files modified by script.','all_assertions_passed':True}
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
