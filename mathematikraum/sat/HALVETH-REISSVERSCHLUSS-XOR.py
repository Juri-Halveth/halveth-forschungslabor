#!/usr/bin/env python3
"""XOR extension of HALVETH-REISSVERSCHLUSS-FUSION.py; standard library only.
Policies are constructed without access to the hidden target. No files modified.
"""
import json, random, time, sys
from functools import lru_cache
from collections import Counter
from itertools import combinations

def poly(a,c=0): return frozenset([1<<i for i in range(a.bit_length()) if a>>i&1]+([0] if c else []))
def mul(a,b):
    s=set()
    for i in a:
        for j in b:
            k=i|j
            if k in s: s.remove(k)
            else: s.add(k)
    return frozenset(s)
def ev(p,x): return sum((x&m)==m for m in p)&1
def linear(p): return all(m.bit_count()<=1 for m in p)
def coeff(p): return sum(m for m in p if m)
def sub(p,mapping):
    out=frozenset()
    for m in p:
        t=frozenset({0})
        while m:
            bit=m&-m; m^=bit; t=mul(t,mapping[bit.bit_length()-1])
        out^=t
    return out

def affine(n,eq):
    rows={}
    for a,b in eq:
        for i in sorted(rows):
            if a>>i&1:
                c,v=rows[i]; a^=c; b^=v
        if not a:
            if b: raise ValueError('CONTRADICTED')
            continue
        i=(a&-a).bit_length()-1
        for j,(c,v) in list(rows.items()):
            if c>>i&1: rows[j]=(c^a,v^b)
        rows[i]=(a,b)
    free=[i for i in range(n) if i not in rows]; m=[None]*n
    for k,i in enumerate(free): m[i]=poly(1<<k)
    for i,(a,b) in rows.items(): m[i]=poly(sum(1<<k for k,j in enumerate(free) if a>>j&1),b)
    return m,free

def expand(m,z): return sum(ev(p,z)<<i for i,p in enumerate(m))
def select(d,qs):
    if not d: return []
    basis={}; idx=[]
    for i,p in enumerate(qs):
        if not linear(p): continue
        v=coeff(p)
        while v:
            k=v.bit_length()-1
            if k in basis: v^=basis[k]
            else: basis[k]=v; idx.append(i); break
        if len(idx)==d: return idx
    return None

def explicit(states,qs):
    """Previous exact adaptive minimax, with precomputed state truth tables."""
    N=len(states); masks=[]; sig=[0]*N
    for j,p in enumerate(qs):
        raw=bytearray((N+7)//8)
        for i,x in enumerate(states):
            if ev(p,x): raw[i//8]|=1<<(i%8); sig[i]|=1<<j
        masks.append(int.from_bytes(raw,'little'))
    work={'explicit_states':N,'query_values_precomputed':N*len(qs),'dp_nodes':0,'dp_split_checks':0}
    if len(set(sig))!=N: return {'kind':'UNKNOWN','depth':None,'work':work}
    choices={}
    @lru_cache(None)
    def opt(s):
        work['dp_nodes']+=1; k=s.bit_count()
        if k<=1: return 0
        lower=(k-1).bit_length(); best=N+1
        for j,q in enumerate(masks):
            work['dp_split_checks']+=1; a=s&q; b=s^a
            if not a or not b: continue
            val=1+max(opt(a),opt(b))
            if val<best: best=val; choices[s]=j
            if best==lower: break
        return best
    return {'kind':'DP','depth':opt((1<<N)-1),'work':work,'states':states,'masks':masks,'choices':choices}

def symbolic(d,qs):
    """Prove optimality by attaining binary information lower bound d.
    Try a full affine basis or one affine split followed by two full bases.
    Otherwise use exact finite minimax fallback; never force linear first.
    """
    idx=select(d,qs)
    if idx is not None: return {'kind':'LINEAR','depth':d,'d':d,'qs':qs,'idx':idx}
    for j,p in enumerate(qs):
        if not linear(p) or not coeff(p): continue
        children=[]
        for v in (0,1):
            m,_=affine(d,[(coeff(p),v^(0 in p))]); q2=[sub(q,m) for q in qs]; ix=select(d-1,q2)
            if ix is None: break
            children.append((m,{'kind':'LINEAR','depth':d-1,'d':d-1,'qs':q2,'idx':ix}))
        if len(children)==2: return {'kind':'SPLIT_LINEAR','depth':d,'idx':j,'children':children}
    return None

def fuse(n,eq,qs,allow_fallback=True):
    m,free=affine(n,eq); d=len(free); reduced=[sub(q,m) for q in qs]; p=symbolic(d,reduced)
    if p is None:
        if not allow_fallback: raise ValueError('large fallback disabled')
        p=explicit(list(range(1<<d)),reduced)
    return m,free,p

def run(p,oracle):
    k=p['kind']
    if k=='LINEAR':
        m,f=affine(p['d'],[(coeff(p['qs'][j]),oracle(j)^(0 in p['qs'][j])) for j in p['idx']]); assert not f
        return expand(m,0)
    if k=='SPLIT_LINEAR':
        m,ch=p['children'][oracle(p['idx'])]; return expand(m,run(ch,oracle))
    if k=='DP':
        s=(1<<len(p['states']))-1
        while s.bit_count()>1:
            j=p['choices'][s]; a=s&p['masks'][j]; s=a if oracle(j) else s^a
        return p['states'][s.bit_length()-1]
    raise ValueError('UNKNOWN')
def check(p,qs,x,m=None):
    calls=[]
    def oracle(i): calls.append(i); return ev(qs[i],x)
    y=run(p,oracle); y=expand(m,y) if m is not None else y
    assert y==x and len(calls)<=p['depth'],(y,x)
    return len(calls)
# --- XOR extension (GF(2), Boolean algebraic normal form) ---
from statistics import median
import platform


def xor_basis(qs, order=None):
    """Eliminate nonlinear monomials first; retain original-query provenance.
    Pivots span the polynomials modulo their constants. A dependency retains
    the constant and its provenance, so known RHS contradictions are visible.
    """
    nonlinear, linear_rows, deps, chosen = {}, {}, [], []
    w = dict(row_xors=0, xor_operand_terms=0, monomial_scans=0)
    for i in range(len(qs)) if order is None else order:
        p, source = qs[i], 1 << i
        while True:
            w['monomial_scans'] += len(p)
            nl = max((m for m in p if m.bit_count() > 1), default=0)
            if nl:
                table, key = nonlinear, nl
            else:
                a = coeff(p)
                if not a:
                    deps.append((p, source)); break
                table, key = linear_rows, a.bit_length()-1
            if key not in table:
                table[key] = (p, source); chosen.append(i); break
            row, witness = table[key]
            w['row_xors'] += 1
            w['xor_operand_terms'] += len(row)+len(p)
            p ^= row; source ^= witness
    return {'nonlinear': list(nonlinear.values()), 'linear': list(linear_rows.values()),
            'dependencies': deps, 'selected': chosen, 'work': w}


def symbolic_coords(d, forms):
    """x = map(u,z), where u are the linear forms (without constants)."""
    r=len(forms); rows={}
    for j,a in enumerate(forms):
        b=1<<j
        for i in sorted(rows):
            if a>>i&1:
                c,v=rows[i]; a^=c; b^=v
        assert a, 'dependent form'
        i=(a&-a).bit_length()-1
        for k,(c,v) in list(rows.items()):
            if c>>i&1: rows[k]=(c^a,v^b)
        rows[i]=(a,b)
    free=[i for i in range(d) if i not in rows]; m=[None]*d
    for k,i in enumerate(free): m[i]=poly(1<<(r+k))
    for i,(a,b) in rows.items():
        m[i]=poly(b ^ sum(1<<(r+k) for k,j in enumerate(free) if a>>j&1))
    return m


def xor_certificate(d, qs):
    """Sufficient, target-blind certificate of a d-query optimal batch.
    No generated XOR is treated as an oracle query. The batch consists only of
    original queries. A certificate requires a square, constant-coefficient
    invertible residual linear map for EVERY possible set of linear values.
    """
    b=xor_basis(qs); first=b['work'].copy(); initial_rank=len(b['linear'])
    if len(b['selected'])<d:
        return None, {'linear_rank':initial_rank, **first, 'reason':'polynomial_span_rank_below_d'}
    if len(b['selected'])>d:
        # Bounded deterministic candidate; may miss another successful batch.
        b=xor_basis(qs,b['selected'][:d]); first={k:first[k]+b['work'][k] for k in first}
    r=len(b['linear']); s=d-r
    work={'linear_rank_full_pool':initial_rank,'linear_rank':r, 'nonlinear_rank':len(b['nonlinear']), **first,
          'symbolic_substitutions':0}
    if len(b['selected'])!=d:
        return None,{**work,'reason':'no_square_batch'}
    forms=[coeff(p) for p,_ in b['linear']]; m=symbolic_coords(d,forms)
    reduced=[]; residual_mask=((1<<d)-1)^((1<<r)-1)
    for p,w in b['nonlinear']:
        q=sub(p,m); work['symbolic_substitutions']+=1
        if any(t&residual_mask and t.bit_count()>1 for t in q):
            return None,{**work,'reason':'nonlinear_residual_or_parameter_dependent_coefficient'}
        a=(coeff(frozenset(t for t in q if t.bit_count()==1))>>r)
        reduced.append((a,frozenset(t for t in q if not t&residual_mask),w))
    if select(s,[poly(a) for a,_,_ in reduced]) is None:
        return None,{**work,'reason':'residual_rank_deficient'}
    work['reason']='certified'; work['residual_rank']=s
    return {'kind':'XOR_LINEAR','depth':d,'selected':b['selected'],'linear':b['linear'],
            'residual':reduced,'coordinate_map':m,'r':r,'s':s},work


def make_plan(n,eq,qs,limit=12):
    m,free=affine(n,eq); d=len(free); reduced=[sub(q,m) for q in qs]
    old=symbolic(d,reduced)
    if old is not None: return m,old,{'reason':'previous_symbolic','explicit_states':0}
    p,w=xor_certificate(d,reduced)
    if p is not None: return m,p,{**w,'explicit_states':0}
    if d>limit: return m,{'kind':'UNRESOLVED_LIMIT','depth':None},{**w,'explicit_states':0}
    p=explicit(list(range(1<<d)),reduced)
    return m,p,{**w,**p['work']}


def decode(p,oracle):
    if p['kind']!='XOR_LINEAR': return run(p,oracle)
    values=sum(oracle(i)<<i for i in p['selected'])
    u=sum((((values&w).bit_count()&1) ^ (0 in q))<<i for i,(q,w) in enumerate(p['linear']))
    eq=[(a,((values&w).bit_count()&1)^ev(f,u)) for a,f,w in p['residual']]
    m,free=affine(p['s'],eq); assert not free
    z=expand(m,0)
    return expand(p['coordinate_map'],u|(z<<p['r']))


def decode_target(m,p,qs,x):
    calls=[]
    def oracle(i):
        calls.append(i); return ev(qs[i],x)
    y=expand(m,decode(p,oracle)); assert y==x,(x,y,p['kind'])
    assert len(calls)<=p['depth']
    assert len(set(calls))==len(calls)
    return len(calls)


def known_rhs(n,eq,qs,values,limit=12):
    """All supplied RHS are known. Repeat elimination and affine substitution.
    Every XOR carries a witness, and dependent constants detect contradictions.
    On incomplete symbolic reasoning, bounded explicit search is exact.
    """
    assert len(qs)==len(values)
    w={'rounds':0,'linear_rank_gained':0,'row_xors':0,'explicit_states':0}
    def result(status,solution=None): return {'status':status,'solution':solution,**w}
    try: m,free=affine(n,eq)
    except ValueError: return result('CONTRADICTED')
    reduced=[sub(q,m)^poly(0,v) for q,v in zip(qs,values)]
    while True:
        d=len(free); w['rounds']+=1; b=xor_basis(reduced); w['row_xors']+=b['work']['row_xors']
        if any(0 in p for p,_ in b['dependencies']): return result('CONTRADICTED')
        if not d:
            assert all(not p for p in reduced)
            return result('EXACT',expand(m,0))
        if not b['linear']: break
        m2,free=affine(d,[(coeff(p),int(0 in p)) for p,_ in b['linear']]); w['linear_rank_gained']+=len(b['linear'])
        reduced=[sub(q,m2) for q in reduced]; m=[sub(q,m2) for q in m]
    if d>limit: return result('UNRESOLVED_LIMIT')
    matches=[]
    for z in range(1<<d):
        w['explicit_states']+=1
        if all(ev(p,z)==0 for p in reduced): matches.append(z)
    if not matches: return result('CONTRADICTED')
    if len(matches)>1: return result('UNKNOWN')
    return result('EXACT',expand(m,matches[0]))


def family(d,k,rng,rank=0,mixed=False,redundant=0):
    """Injective quadratic map in hidden coordinates; k independent nonlinear
    monomials. Raw queries are shuffled and contain no individual affine query."""
    n=d+rank; r=d-k; assert 1<=k<=r*(r-1)//2
    if mixed:
        masks=[(1<<i)|sum(1<<j for j in rng.sample(range(i+1,n),min(3,n-i-1))) for i in range(n)]
    else: masks=[1<<i for i in range(n)]
    x=rng.getrandbits(n); u=[poly(a) for a in masks[rank:]]
    eq=[(a,(a&x).bit_count()&1) for a in masks[:rank]]
    pairs=list(combinations(range(r),2)); rng.shuffle(pairs)
    y=u[:r]+[u[r+j]^mul(u[a],u[b]) for j,(a,b) in enumerate(pairs[:k])]
    root=y[r]; qs=[root]+[root^q for j,q in enumerate(y) if j!=r]
    assert all(not linear(p) for p in qs)
    for j in range(redundant):
        q=qs[j%d] ^ poly(0,j&1); qs.append(q)
    rng.shuffle(qs)
    return n,eq,qs,x


def anf(vals):
    a=list(vals); n=(len(a)-1).bit_length()
    for i in range(n):
        for j in range(1<<n):
            if j>>i&1: a[j]^=a[j^(1<<i)]
    return frozenset(i for i,v in enumerate(a) if v)


def no_xor_family(d,rng):
    # Independent 3-bit bijections with full nonlinear coefficient rank.
    # This is a counterexample to the certificate, NOT a hardness proof.
    assert d%3==0
    while True:
        perm=list(range(8)); rng.shuffle(perm)
        q=[anf([(y>>j)&1 for y in perm]) for j in range(3)]
        if not xor_basis(q)['linear']: break
    return [frozenset(t<<(3*b) for t in p) for b in range(d//3) for p in q]


def oracle_depth(states,qs):
    """Independent exact reference: depth feasibility over candidate tuples."""
    sig={x:tuple(ev(p,x) for p in qs) for x in states}
    if len(set(sig.values()))!=len(states): return None
    @lru_cache(None)
    def can(s,k):
        if len(s)<=1: return True
        if k==0 or len(s)>1<<k: return False
        for j in range(len(qs)):
            a=tuple(x for x in s if sig[x][j]); b=tuple(x for x in s if not sig[x][j])
            if a and b and can(a,k-1) and can(b,k-1): return True
        return False
    return next(k for k in range((len(states)-1).bit_length(),len(qs)+1) if can(tuple(states),k))


def random_validation(rng):
    counts=Counter(); measured=Counter(); witness_checks=0
    for trial in range(400):
        if trial<100:
            d=rng.randrange(3,8); k=rng.randrange(1,min(d-2,(d-1)*(d-2)//2)+1)
            while k>(d-k)*(d-k-1)//2: k-=1
            n,eq,qs,x=family(d,k,rng,rank=rng.randrange(3),mixed=True,redundant=2)
        else:
            n=rng.randrange(2,7); x=rng.getrandbits(n); eq=[]
            for i in range(rng.randrange(n+1)):
                a=rng.randrange(1<<n); eq.append((a,(a&x).bit_count()&1))
            qs=[]
            for j in range(rng.randrange(1,10)):
                p=poly(rng.randrange(1<<n),rng.randrange(2))
                for a,b in combinations(range(n),2):
                    if rng.randrange(4)==0: p^=frozenset({(1<<a)|(1<<b)})
                qs.append(p)
        for row,src in (lambda b:b['linear']+b['nonlinear']+b['dependencies'])(xor_basis(qs)):
            out=frozenset()
            for i,p in enumerate(qs):
                if src>>i&1: out^=p
            assert row==out; witness_checks+=1
        states=[y for y in range(1<<n) if all((y&a).bit_count()%2==v for a,v in eq)]
        m,p,w=make_plan(n,eq,qs); depth=oracle_depth(states,qs)
        assert p['depth']==depth,(trial,p['kind'],depth)
        counts[p['kind']]+=1
        if depth is not None:
            assert max(decode_target(m,p,qs,y) for y in states)==depth
            counts['exact_targets']+=len(states)
        vals=[ev(q,x) for q in qs]
        if trial%3==0: vals[rng.randrange(len(vals))]^=1
        matches=[y for y in states if all(ev(q,y)==v for q,v in zip(qs,vals))]
        expected='EXACT' if len(matches)==1 else 'UNKNOWN' if matches else 'CONTRADICTED'
        got=known_rhs(n,eq,qs,vals); assert got['status']==expected,(trial,got,expected)
        if expected=='EXACT': assert got['solution']==matches[0]
        measured[expected]+=1
    p=poly(1)^mul(poly(2),poly(4)); res=known_rhs(3,[],[p,p],[0,1]); assert res['status']=='CONTRADICTED'
    # Nonlinear row cancellation with known values yields two independent rows,
    # then substitution exposes another linear equation in a second round.
    q=[poly(4)^mul(poly(1),poly(2)),poly(1),poly(2)]
    t=known_rhs(3,[],q,[0,1,1]); assert t['status']=='EXACT' and t['solution']==7 and t['rounds']>=3
    return {'cases':400,'planning':dict(counts),'known_rhs':dict(measured),'xor_provenance_checks':witness_checks,
            'contradictory_duplicate':res,'iterative_control':t}


def medrun(fn,repeats):
    times=[]
    for _ in range(repeats):
        t=time.perf_counter_ns(); res=fn(); times.append((time.perf_counter_ns()-t)/1e6)
    return res,round(median(times),6)


def benchmark(d,k,rng,rank=0,mixed=False,baseline=True,redundant=0):
    n,eq,qs,x=family(d,k,rng,rank,mixed,redundant)
    reps=3
    (m,p,w),ms=medrun(lambda:make_plan(n,eq,qs),reps)
    assert p['kind']=='XOR_LINEAR' and p['depth']==d
    targets=[x]+[expand(m,rng.getrandbits(d)) for _ in range(31)]
    assert all(decode_target(m,p,qs,y)==d for y in targets)
    _,decode_ms=medrun(lambda:decode_target(m,p,qs,x),5)
    row={'n':n,'rank':rank,'d':d,'nonlinear_components':k,'raw_queries_available':len(qs),'mixed':mixed,
         'residual_states':1<<d,'xor':{'build_ms_median':ms,'solve_ms_median':decode_ms,'raw_queries':d,'verified_targets':len(targets),**w}}
    if baseline:
        (mo,_,po),bm=medrun(lambda:fuse(n,eq,qs),reps)
        assert po['kind']=='DP' and po['depth']==d
        _,bd=medrun(lambda:check(po,qs,x,mo),5)
        row['previous']={'build_ms_median':bm,'solve_ms_median':bd,**po['work'],'raw_queries':po['depth']}
        row['build_speedup']=round(bm/ms,3)
        row['build_plus_decode_speedup']=round((bm+bd)/(ms+decode_ms),3)
    else: row['previous']=None
    vals=[ev(q,x) for q in qs]
    measured,known_ms=medrun(lambda:known_rhs(n,eq,qs,vals),3)
    assert measured['status']=='EXACT' and measured['solution']==x and measured['explicit_states']==0
    row['all_rhs_known']={**measured,'solve_ms_median':known_ms,'supplied_values':len(vals)}
    return row


def counterbench(d,rng):
    qs=no_xor_family(d,rng); x=rng.getrandbits(d)
    (m,p,w),ms=medrun(lambda:make_plan(d,[],qs),3)
    assert p['kind']=='DP' and p['depth']==d and w['linear_rank_full_pool']==0
    (mo,_,old),bm=medrun(lambda:fuse(d,[],qs),3)
    assert old['depth']==p['depth']
    assert decode_target(m,p,qs,x)==d
    return {'d':d,'old_build_ms_median':bm,'xor_build_ms_median':ms,**w,'raw_queries':d}


def main():
    rng=random.Random(20261211)
    out={'experiment':'HALVETH zipper XOR v2: automatic ANF row cancellation + certified optimal raw-query batch + bounded exact fallback',
         'seed':20261211,'python':sys.version.split()[0], 'platform':platform.platform(), 'random_validation':random_validation(rng)}
    out['old_control_family']=[benchmark(d,1,rng,baseline=d<=14,redundant=4) for d in (4,8,10,12,14,16,24,32,64,96,128)]
    out['multi_nonlinear_mixed']=[benchmark(d,k,rng,rank=4,mixed=True,baseline=d<=12,redundant=4) for d,k in ((6,2),(8,3),(12,4),(24,8),(32,12),(64,24))]
    out['no_xor_control']=[counterbench(d,rng) for d in (3,6,9,12)]
    qs=no_xor_family(15,rng); _,p,w=make_plan(15,[],qs,limit=12); assert p['kind']=='UNRESOLVED_LIMIT'
    out['budget_control']={'d':15,'kind':p['kind'],**w}
    out['timing_note']='Median 3 builds / 5 single decodes; old and new include affine preparation and original oracle evaluations in decode. Bulk validation outside timing. Old DP precomputes truth tables and is not a general SAT solver. All-RHS-known timings exclude generation of the supplied RHS. When the polynomial span exceeds d, only the first d independent original rows are tried for the XOR certificate; this is not exhaustive. Large explicit baselines omitted; fallback capped at 12 free bits. No old timings extrapolated. All data synthetic; no files modified; no external deps.'
    out['all_assertions_passed']=True
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
