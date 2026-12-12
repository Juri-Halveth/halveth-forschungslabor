#!/usr/bin/env python3
"""Bounded Boolean polynomial multiplication experiment. Python standard library.
All equations are supplied with known RHS, normalized to f=0.
Compare direct XOR, support-guided products, global single-variable expansion,
and component-wise enumeration. No external files or existing projects changed.
"""
import json, random, time, platform
from collections import Counter, defaultdict
from itertools import combinations
from statistics import median


def ev(p,x): return sum((x&t)==t for t in p)&1

def support(p):
    s=0
    for t in p: s |= t
    return s

def bits(s):
    while s:
        t=s&-s; s^=t; yield t

def product(p,v):
    q=set()
    for t in p:
        u=t|v
        if u in q: q.remove(u)
        else: q.add(u)
    return frozenset(q)

def deg(p): return max((t.bit_count() for t in p),default=0)

class Basis:
    def __init__(self):
        self.rows={}; self.sources=[]; self.rank1=0; self.conflict=False
        self.xors=0; self.xor_terms=0; self.scans=0; self.dependent=0
    def add(self,p,i,v):
        # Every source is an original f_i or x_j*f_i. No invented RHS.
        self.sources.append((i,v)); cert=1<<(len(self.sources)-1)
        while p:
            self.scans+=len(p)
            k=max(p,key=lambda t:(t.bit_count(),t))
            if k not in self.rows:
                self.rows[k]=(p,cert)
                if k==0: self.conflict=True
                elif k.bit_count()==1: self.rank1+=1
                return True
            row,c=self.rows[k]; self.xors+=1; self.xor_terms+=len(p)+len(row)
            p=p^row; cert^=c
        self.dependent+=1
        return False
    def result(self,n,fs):
        if self.conflict: return 'CONTRADICTED',None
        if self.rank1==n:
            x=0
            for k,(p,_) in sorted(self.rows.items()):
                if k.bit_count()!=1: continue
                if ev(p-{k},x): x|=k
            # Full rank entails at most one solution. Recheck all originals.
            if any(ev(p,x) for p in fs): return 'CONTRADICTED',None
            return 'EXACT',x
        return 'UNRESOLVED',None
    def verify(self,fs):
        # Independent reconstruction of every stored derivation.
        count=0
        for row,cert in self.rows.values():
            p=frozenset()
            for k in bits(cert):
                i,v=self.sources[k.bit_length()-1]
                p^=product(fs[i],v) if v else fs[i]
            assert p==row
            count+=1
        return count


def solve(n,fs,mode,cap=4,budget=1000000,verify=False,return_rows=False,defer_on_linear=False):
    """One multiplication layer only; max actual Boolean degree cap.
    'target': choose only factors in row support; prefer Boolean collapse
    (pairs of terms which become identical after multiplication).
    'global': try every variable for every original row, in original order.
    Both stop on proof of uniqueness/contradiction. 'xor': no multiplication.
    """
    b=Basis(); stats=Counter(); before=None
    def done(): return b.conflict or b.rank1==n
    for i,p in enumerate(fs):
        b.add(p,i,0)
        if b.conflict: break
    before=b.rank1
    if not done() and mode!='xor' and not (defer_on_linear and before):
        candidates=[]
        for i,p in enumerate(fs):
            s=support(p)
            domain=bits(s) if mode=='target' else (1<<j for j in range(n))
            for v in domain:
                stats['candidate_inspections']+=1
                if mode=='target':
                    # No products materialized here. Count pairs t,t|v.
                    c=0; d=0
                    for t in p:
                        stats['scoring_term_visits']+=1
                        if not t&v and (t|v) in p: c+=1
                        # Upper bound on degree before cancellation.
                        d=max(d,(t|v).bit_count())
                    candidates.append((-c,d,len(p),i,v))
                else:
                    candidates.append((0,0,0,i,v))
        if mode=='target': candidates.sort()
        for _,_,_,i,v in candidates:
            if done(): break
            if stats['products']>=budget: break
            p=fs[i]; q=product(p,v); stats['products']+=1
            stats['multiplication_term_visits']+=len(p)
            if deg(q)>cap:
                stats['degree_rejected']+=1; continue
            if b.add(q,i,v): stats['independent_products']+=1
    status,x=b.result(n,fs)
    out=dict(status=status,solution=x,initial_linear_rank=before,final_linear_rank=b.rank1,
             basis_rows=len(b.rows),row_xors=b.xors,xor_operand_terms=b.xor_terms,pivot_term_visits=b.scans,
             dependent_rows=b.dependent,explicit_states=0,**stats)
    for k in ('candidate_inspections','scoring_term_visits','products','multiplication_term_visits','degree_rejected','independent_products'):
        out.setdefault(k,0)
    if verify: out['verified_derivations']=b.verify(fs)
    if return_rows: return out,[p for k,(p,_) in b.rows.items() if k.bit_count()==1]
    return out


def affine_map(n,rows):
    # Triangular rows from Basis: highest variable is pivot.
    pivots={max(p):p for p in rows}; free=[k for k in (1<<i for i in range(n)) if k not in pivots]
    mapping={k:frozenset({1<<i}) for i,k in enumerate(free)}
    for k in (1<<i for i in range(n)):
        if k not in pivots: continue
        q=frozenset()
        for t in pivots[k]-{k}:
            q^=mapping[t] if t else frozenset({0})
        mapping[k]=q
    return mapping,len(free)


def substitute(p,mapping,work):
    q=frozenset()
    for t in p:
        prod=frozenset({0})
        for v in bits(t):
            b=mapping[v]; work['substitution_pair_products']+=len(prod)*len(b)
            tmp=set()
            for i in prod:
                for j in b:
                    k=i|j
                    if k in tmp: tmp.remove(k)
                    else: tmp.add(k)
            prod=frozenset(tmp)
        q^=prod
    return q


def iterative(n,fs,mode,cap=4,budget=1000000,verify=False):
    # First exploit available affine relations, then allow one product layer
    # per remaining affine space. Provenance is checked locally per layer;
    # affine substitution is exact by construction, final originals rechecked.
    d=n; reduced=fs; layers=[]; work=Counter(); before=None
    while True:
        r,rows=solve(d,reduced,mode,cap,max(0,budget-work['products']),verify,True,True)
        if before is None: before=r['initial_linear_rank']
        for k,v in r.items():
            if k not in ('status','solution','initial_linear_rank','final_linear_rank'):
                work[k]+=v
        work['rounds']+=1
        rank=r['final_linear_rank']
        if r['status']!='UNRESOLVED' or not rank: break
        mapping,newd=affine_map(d,rows); assert newd==d-rank
        reduced=[substitute(p,mapping,work) for p in reduced]
        layers.append(mapping); d=newd
    x=r['solution']
    if r['status']=='EXACT':
        for mapping in reversed(layers):
            x=sum(k for k,p in mapping.items() if ev(p,x))
        assert all(ev(p,x)==0 for p in fs)
    return dict(status=r['status'],solution=x,initial_linear_rank=before,final_linear_rank=n-d+rank,**work)


def anf(vals):
    a=list(vals); n=(len(a)-1).bit_length()
    for i in range(n):
        for j in range(1<<n):
            if j>>i&1: a[j]^=a[j^(1<<i)]
    return frozenset(i for i,v in enumerate(a) if v)


def block(rng):
    # Same type of no-XOR control as the preceding HALVETH experiment:
    # 3-bit bijection, no affine coordinate combination.
    while True:
        perm=list(range(8)); rng.shuffle(perm)
        q=[anf([(y>>j)&1 for y in perm]) for j in range(3)]
        if solve(3,q,'xor')['final_linear_rank']==0: return q


def family(n,rng,connected=False):
    assert n%3==0
    q=[]
    for k in range(n//3):
        q.extend(frozenset(t<<(3*k) for t in p) for p in block(rng))
    target=rng.getrandbits(n)
    fs=[p^({0} if ev(p,target) else set()) for p in q]
    if connected:
        # Link adjacent blocks with additional true nonlinear equations.
        for k in range(n//3-1):
            t=(1<<(3*k+2))|(1<<(3*k+3))
            p=frozenset({t}); fs.append(p^({0} if ev(p,target) else set()))
    rng.shuffle(fs)
    return fs,target


def exhaustive(n,fs):
    return [x for x in range(1<<n) if all(ev(p,x)==0 for p in fs)]


def component_oracle(n,fs,limit=15):
    # Stronger baseline: independent connected components, not global brute force.
    groups=[1<<i for i in range(n)]
    for p in fs:
        s=support(p)
        if not s:
            if p: return 'CONTRADICTED',None,0
            continue
        hit=[g for g in groups if g&s]
        if len(hit)>1:
            groups=[g for g in groups if not g&s]+[sum(hit)]
    if max((g.bit_count() for g in groups),default=0)>limit: return 'UNRESOLVED',None,0
    tested=0; x=0; multiple=False
    for g in groups:
        relevant=[p for p in fs if support(p)&g]
        matches=[]; local=list(bits(g))
        for j in range(1<<len(local)):
            y=sum(t for i,t in enumerate(local) if j>>i&1); tested+=1
            if all(ev(p,y)==0 for p in relevant): matches.append(y)
        if not matches: return 'CONTRADICTED',None,tested
        if len(matches)>1: multiple=True
        x|=matches[0]
    return ('UNKNOWN',None,tested) if multiple else ('EXACT',x,tested)


def timed(fn,reps=3):
    ts=[]
    for _ in range(reps):
        t=time.perf_counter_ns(); res=fn(); ts.append((time.perf_counter_ns()-t)/1e6)
    return res,round(median(ts),6)


def validate(rng):
    stats=Counter(); witness=0; target_only=0; global_only=0; unresolved_example=None; iterative_counts=Counter(); iterative_additional=0; iterative_missed=0
    for trial in range(500):
        n=rng.randrange(2,8); x=rng.getrandbits(n); fs=[]
        for _ in range(rng.randrange(1,n+4)):
            p=frozenset(t for t in range(1,1<<n) if t.bit_count()<=3 and rng.random()<0.18)
            fs.append(p^({0} if ev(p,x) else set()))
        if trial%3==0: fs[0]^=frozenset({0})
        matches=exhaustive(n,fs); truth='EXACT' if len(matches)==1 else 'UNKNOWN' if matches else 'CONTRADICTED'
        stats['truth_'+truth]+=1
        res={m:solve(n,fs,m,verify=True) for m in ('xor','target','global')}
        for m,r in res.items():
            witness+=r['verified_derivations']; stats[m+'_'+r['status']]+=1
            if r['status']!='UNRESOLVED':
                assert r['status']==truth,(trial,m,r,truth)
                if truth=='EXACT': assert r['solution']==matches[0]
        ir={m:iterative(n,fs,m,verify=True) for m in ('xor','target','global')}
        for m,r in ir.items():
            witness+=r['verified_derivations']; iterative_counts[m+'_'+r['status']]+=1
            if r['status']!='UNRESOLVED':
                assert r['status']==truth,(trial,m,r,truth)
                if truth=='EXACT': assert r['solution']==matches[0]
        if ir['target']['status']!='UNRESOLVED' and ir['xor']['status']=='UNRESOLVED': iterative_additional+=1
        if ir['global']['status']!='UNRESOLVED' and ir['target']['status']=='UNRESOLVED': iterative_missed+=1
        if res['target']['status']!='UNRESOLVED' and res['xor']['status']=='UNRESOLVED': target_only+=1
        if res['global']['status']!='UNRESOLVED' and res['target']['status']=='UNRESOLVED': global_only+=1
        if truth=='EXACT' and res['target']['status']=='UNRESOLVED' and unresolved_example is None:
            unresolved_example=dict(n=n,polynomials=[sorted(p) for p in fs],true_solution=matches[0],target=res['target'],global_one_step=res['global'])
    return dict(cases=500,counts=dict(stats),verified_derivations=witness,additional_certified_over_xor=target_only,global_certified_target_missed=global_only,unique_but_target_unresolved=unresolved_example,iterative_counts=dict(iterative_counts),iterative_additional_over_xor=iterative_additional,iterative_global_certified_target_missed=iterative_missed)


def benchmark(n,rng,connected=False,global_run=True):
    fs,x=family(n,rng,connected)
    out=dict(n=n,equations=len(fs),connected=connected,full_state_count=1<<n)
    for mode in ('xor','target','global'):
        if mode=='global' and not global_run: continue
        r,ms=timed(lambda:solve(n,fs,mode)); check=solve(n,fs,mode,verify=True)
        assert r['status']==check['status'] and r['solution']==check['solution']
        if r['status']=='EXACT': assert r['solution']==x
        assert r['status']!='CONTRADICTED'
        out[mode]={**r,'median_ms':ms,'verified_derivations':check['verified_derivations']}
    r,ms=timed(lambda:component_oracle(n,fs)); assert r[0]=='UNRESOLVED' or r[:2]==('EXACT',x)
    out['component_enumeration']=dict(status=r[0],explicit_states=r[2],median_ms=ms)
    return out


def main():
    rng=random.Random(20261211)
    # x+y+xy=0 implies both x=0 and y=0 after multiplying by x and y.
    f=[frozenset({1,2,3})]; assert product(f[0],1)=={1} and product(f[0],2)=={2}
    assert solve(2,f,'target',verify=True)['solution']==0
    assert solve(2,[f[0],f[0]^frozenset({0})],'target')['status']=='CONTRADICTED'
    # Empty/ambiguous systems must not be reported as unique.
    assert solve(2,[],'target')['status']=='UNRESOLVED'
    out=dict(experiment='HALVETH targeted Boolean multiplication, bounded single layer',seed=20261211,platform=platform.platform(),python=platform.python_version(),
             validation=validate(rng),block_family=[benchmark(n,rng,False,n<=96) for n in (6,12,24,48,96,192,384)],connected_family=[benchmark(n,rng,True,n<=48) for n in (6,12,24,48,96)],
             limits='Known RHS only. Main benchmark: one multiplication layer, actual Boolean degree <=4. Additional iterative validation substitutes affine constraints and allows a new product layer after rank progress. Target restricts factors to row support; no completeness or minimum-product claim. Global baseline enumerates all single-variable candidates then stops on certificate; not full XL or optimized Groebner/SAT. No explicit fallback for symbolic methods; component oracle separate. Timing median of 3, input and independent certificate replay excluded; selection, products and elimination included. All synthetic.',all_assertions_passed=True)
    print(json.dumps(out,indent=2))

if __name__=='__main__': main()
