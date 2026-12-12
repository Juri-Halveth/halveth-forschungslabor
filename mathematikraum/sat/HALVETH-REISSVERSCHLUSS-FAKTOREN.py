#!/usr/bin/env python3
"""Direct Boolean multiplier certificates via bounded Macaulay elimination.
Standard library; no filesystem writes or network. All RHS are supplied.
Monomials are variable bit masks, including 0 for 1. A polynomial is a set
of monomials with coefficient 1. Certificate coefficient bits refer to
(f_i, monomial multiplier) pairs. No target state is used by the solver.
"""
import json, random, platform, time, hashlib
from collections import Counter
from itertools import combinations
from statistics import median

SEED=20261211
MAX_COLUMNS=12000
MAX_TERMS=12000
MAX_XORS=3000000

# The exact 7-variable unresolved witness from the user's Windows report.
WITNESS=[
[0,1,2,3,4,5,13,16,17,18,37,52,67,82],
[3,10,18,22,25,36,50,67,69,84,88,97,98],
[0,16,19,21,24,25,33,35,38,56,66,84,104],
[0,4,10,14,18,19,21,22,35,70,73,81,88,97,100],
[2,11,16,22,50,81,82,88,97,98],
[3,6,7,9,11,34,38,44,48,66,80,98],
[0,1,13,16,25,28,56,69,81,82,100,104],
[6,14,18,22,26,28,34,42,49,52,56,67,69,88],
[8,10,21,22,26,33,41,49,66,73,104],
[0,1,13,28,35,36,37,38,41,44,68,81,112]]

def bits(x):
    while x:
        t=x&-x; x^=t; yield t

def ev(p,x): return sum(t&x==t for t in p)&1

def support(p):
    s=0
    for t in p: s|=t
    return s

def mul(p,v):
    q=set()
    for t in p:
        w=t|v
        if w in q:q.remove(w)
        else:q.add(w)
    return q

class Limit(Exception): pass

class CoefficientSystem:
    def __init__(self,n,fs):
        self.n=n; self.fs=fs
        # All nonlinear coordinates have higher indices than affine ones.
        self.ids={0:0,**{1<<j:j+1 for j in range(n)}}
        self.terms=[0]+[1<<j for j in range(n)]
        self.sources=[]; self.seen=set(); self.rows={}; self.stats=Counter()
        self.affine_rank=0
    def encode(self,p):
        r=0
        for t in sorted(p):
            if t not in self.ids:
                if len(self.terms)>=MAX_TERMS: raise Limit('monomial budget')
                self.ids[t]=len(self.terms); self.terms.append(t)
            r^=1<<self.ids[t]
        return r
    def decode(self,r):return [self.terms[k.bit_length()-1] for k in bits(r)]
    def add(self,i,v):
        self.stats['candidate_visits']+=1
        if (i,v) in self.seen:return
        if len(self.sources)>=MAX_COLUMNS: raise Limit('coefficient budget')
        self.seen.add((i,v)); self.stats['input_term_visits']+=len(self.fs[i]); self.stats['products']+=bool(v)
        r=self.encode(mul(self.fs[i],v)); c=1<<len(self.sources); self.sources.append((i,v))
        while r:
            k=r.bit_length()-1
            if k not in self.rows:
                self.rows[k]=(r,c)
                self.affine_rank+=int(1<=k<=self.n)
                return
            if self.stats['row_xors']>=MAX_XORS: raise Limit('elimination budget')
            s,d=self.rows[k]; self.stats['row_xors']+=1
            self.stats['estimated_64bit_operand_words']+=(max(r.bit_length(),s.bit_length())+63)//64+(max(c.bit_length(),d.bit_length())+63)//64
            r^=s;c^=d
        self.stats['dependent_columns']+=1
    def certificate(self,goal):
        # Solve the coefficient equation C*c=goal by reducing the goal.
        r=self.encode(goal); c=0
        while r:
            k=r.bit_length()-1
            if k not in self.rows:return None
            s,d=self.rows[k];r^=s;c^=d
        return c
    def factor_polys(self,c):
        out={}
        for k in bits(c):
            i,v=self.sources[k.bit_length()-1];out.setdefault(i,[]).append(v)
        return [[i,sorted(p)] for i,p in sorted(out.items())]
    def state(self):
        if 0 in self.rows:return 'CONTRADICTED',None
        if self.affine_rank!=self.n:return 'UNRESOLVED',None
        x=0
        for k in range(1,self.n+1):
            p,_=self.rows[k]
            if ev([t for t in self.decode(p) if t!=1<<(k-1)],x):x|=1<<(k-1)
        return ('CONTRADICTED',None) if any(ev(f,x) for f in self.fs) else ('EXACT',x)
    def snapshot(self,name,completed):
        return dict(stage=name,complete=completed,affine_rank=self.affine_rank,nonlinear_rank=sum(k>self.n for k in self.rows),total_rank=len(self.rows),coefficient_columns=len(self.sources),monomial_coordinates=len(self.terms),**self.stats)
    def final_certificates(self):
        status,x=self.state()
        if 0 in self.rows: goals=[[0]]
        elif self.affine_rank==self.n:
            # Even if the unique implied candidate violates an original, prove
            # all its coordinates, then check originals separately.
            y=0
            for k in range(1,self.n+1):
                p,_=self.rows[k]
                if ev([t for t in self.decode(p) if t!=1<<(k-1)],y):y|=1<<(k-1)
            goals=[[1<<j]+([0] if y>>j&1 else []) for j in range(self.n)]
        else:goals=[self.decode(r) for k,(r,c) in sorted(self.rows.items()) if k<=self.n]
        result=[]
        for goal in goals:
            c=self.certificate(goal);assert c is not None
            result.append(dict(goal=sorted(goal),factors=self.factor_polys(c)))
        return result

def replay(fs,cert,n,truth_tables=False):
    # Separate symbolic polynomial multiplication, using pairs of terms.
    coef=Counter()
    for i,g in cert['factors']:
        for a in fs[i]:
            for b in g:coef[a|b]+=1
    assert {t for t,k in coef.items() if k%2}==set(cert['goal'])
    if truth_tables:
        for x in range(1<<n):
            assert ev(cert['goal'],x)==(sum(ev(fs[i],x)*ev(g,x) for i,g in cert['factors'])&1)

def solve(n,fs,stages=('base','local1','global1','global2'),full=False,verify=False):
    b=CoefficientSystem(n,fs); traces=[];limit=None
    for stage in stages:
        if stage=='base': candidates=((i,0) for i in range(len(fs)))
        elif stage=='local1': candidates=((i,v) for i,f in enumerate(fs) for v in bits(support(f)))
        else:
            degree=int(stage[6:]); candidates=((i,sum(vs)) for i in range(len(fs)) for vs in combinations((1<<j for j in range(n)),degree))
        complete=True
        try:
            for i,v in candidates:
                b.add(i,v)
                if not full and (0 in b.rows or b.affine_rank==n):complete=False;break
        except Limit as e:complete=False;limit=str(e)
        traces.append(b.snapshot(stage,complete))
        if b.state()[0]!='UNRESOLVED' or limit:break
    status,x=b.state();certs=b.final_certificates()
    if verify:
        for c in certs:replay(fs,c,n,n<=7)
    return dict(status=status,solution=x,affine_rank=b.affine_rank,stages=traces,limit=limit,certificates=certs,explicit_solver_states=0)

def exhaustive(n,fs):return [x for x in range(1<<n) if all(not ev(f,x) for f in fs)]

def compact(r):return {k:v for k,v in r.items() if k!='certificates'}|{'certificate_count':len(r['certificates']),'factor_monomials':sum(len(g) for c in r['certificates'] for i,g in c['factors'])}

def timed(fn):
    times=[]
    for _ in range(3):
        t=time.perf_counter_ns();r=fn();times.append((time.perf_counter_ns()-t)/1e6)
    return r,round(median(times),6)

def random_cases(rng):
    # Same generator and seed as previous Windows multiplication experiment.
    for trial in range(500):
        n=rng.randrange(2,8);x=rng.getrandbits(n);fs=[]
        for _ in range(rng.randrange(1,n+4)):
            p=frozenset(t for t in range(1,1<<n) if t.bit_count()<=3 and rng.random()<0.18)
            fs.append(p^({0} if ev(p,x) else set()))
        if trial%3==0:fs[0]^=frozenset({0})
        yield n,fs

def validate():
    counts=Counter();certs=0;truth_eval=0;cost=Counter();cost2=Counter();elapsed=[];elapsed2=[];oracle_elapsed=[];degree2_counts=Counter();degree3_extra=0
    for n,fs in random_cases(random.Random(SEED)):
        t=time.perf_counter_ns();matches=exhaustive(n,fs);oracle_elapsed.append((time.perf_counter_ns()-t)/1e6);truth_eval+=1<<n
        truth='EXACT' if len(matches)==1 else 'UNKNOWN' if matches else 'CONTRADICTED'
        counts['truth_'+truth]+=1
        t=time.perf_counter_ns();r=solve(n,fs,('base','local1','global1','global2','global3'));elapsed.append((time.perf_counter_ns()-t)/1e6)
        t=time.perf_counter_ns();r2=solve(n,fs,('base','local1','global1','global2'));elapsed2.append((time.perf_counter_ns()-t)/1e6)
        degree2_counts[r2['status']]+=1
        if r2['status']!='UNRESOLVED':assert r2['status']==r['status'] and r2['solution']==r['solution']
        degree3_extra+=int(r2['status']=='UNRESOLVED' and r['status']!='UNRESOLVED')
        counts['direct_'+r['status']]+=1
        if r['status']!='UNRESOLVED':
            assert r['status']==truth
            if truth=='EXACT':assert r['solution']==matches[0]
            counts['certified_at_'+r['stages'][-1]['stage']]+=1
        else:counts['unresolved_truth_'+truth]+=1
        for c in r['certificates']:replay(fs,c,n,True);certs+=1
        for k in ('products','candidate_visits','input_term_visits','row_xors','estimated_64bit_operand_words'):
            cost[k]+=r['stages'][-1].get(k,0);cost2[k]+=r2['stages'][-1].get(k,0)
    return dict(cases=500,counts=dict(counts),checked_certificates=certs,oracle_states=truth_eval,total_work=dict(cost),solver_ms_total=round(sum(elapsed),3),solver_ms_median=round(median(elapsed),6),degree2_only=dict(counts=dict(degree2_counts),total_work=dict(cost2),solver_ms_total=round(sum(elapsed2),3)),additional_certified_degree3=degree3_extra,oracle_ms_total=round(sum(oracle_elapsed),3))

def anf(vals):
    a=list(vals);n=(len(a)-1).bit_length()
    for i in range(n):
        for j in range(1<<n):
            if j>>i&1:a[j]^=a[j^(1<<i)]
    return frozenset(i for i,v in enumerate(a) if v)

def structured(n,rng):
    # Local bijective 3-bit maps linked by extra nonlinear constraints.
    fs=[];target=rng.getrandbits(n)
    for k in range(0,n,3):
        while True:
            perm=list(range(8));rng.shuffle(perm)
            qs=[anf([(y>>j)&1 for y in perm]) for j in range(3)]
            if solve(3,qs,('base',),True)['affine_rank']==0:break
        fs.extend(frozenset(t<<k for t in f) for f in qs)
    for k in range(2,n-1,3):fs.append(frozenset({(1<<k)|(1<<(k+1))}))
    fs=[f^({0} if ev(f,target) else set()) for f in fs];rng.shuffle(fs)
    return fs,target

def benchmarks():
    rng=random.Random(SEED+1);out=[]
    for n in (12,24,48,96,192,384):
        fs,target=structured(n,rng)
        r,ms=timed(lambda:solve(n,fs,('base','local1')))
        assert r['status']=='EXACT' and r['solution']==target
        for c in r['certificates']:replay(fs,c,n)
        out.append(dict(n=n,equations=len(fs),median_ms=ms,**compact(r)))
    return out

def main():
    fs=list(map(frozenset,WITNESS));assert exhaustive(7,fs)==[79]
    a,ams=timed(lambda:solve(7,fs,('base','local1','global1'),True))
    b,bms=timed(lambda:solve(7,fs,('base','local1','global1','global2'),True))
    if b['status']=='UNRESOLVED':b,bms=timed(lambda:solve(7,fs,('base','local1','global1','global2','global3'),True))
    assert a['status']=='UNRESOLVED'
    assert b['status']=='EXACT' and b['solution']==79
    for c in b['certificates']:replay(fs,c,7,True)
    early,ems=timed(lambda:solve(7,fs,('base','local1','global1','global2')));assert early['status']=='EXACT' and early['solution']==79
    for c in early['certificates']:replay(fs,c,7,True)
    _,oracle_ms=timed(lambda:exhaustive(7,fs))
    assert solve(2,[{1,2,3}])['solution']==0
    assert solve(1,[{1},{0,1}])['status']=='CONTRADICTED'
    assert solve(2,[])['status']=='UNRESOLVED'
    # If two distinct solutions exist, affine proof cannot assert uniqueness.
    assert solve(2,[{3}])['status']=='UNRESOLVED'
    out=dict(experiment='HALVETH direct multiplier coefficients, bounded Boolean Macaulay',python=platform.python_version(),platform=platform.platform(),seed=SEED,
        witness=dict(n=7,polynomials=WITNESS,independent_truth=79,degree1=compact(a)|{'median_ms':ams},extended=b|{'median_ms':bms},early_stop=early|{'median_ms':ems},exhaustive_oracle_median_ms=oracle_ms),validation=validate(),structured_connected=benchmarks(),
        limits='Known RHS; local support then global squarefree multiplier degree <=3 on small cases; large benchmarks local degree1 only. Coefficient columns are still constructed and counted, no minimum support claim. Full lower-degree stages are required for restricted-degree impossibility. Solver timings include coefficient construction, elimination and final certificate extraction; independent replay and exhaustive oracle excluded. Large cases are synthetic linked 3-bit bijections, not general SAT. No input-state enumeration by solver. Explicit caps on columns, coordinates and row XORs. No external dependencies.',all_assertions_passed=True)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
