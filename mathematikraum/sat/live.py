#!/usr/bin/env python3
"""Experimental 1-UIP CDCL with live HALVETH GF(2)/bounded Macaulay reasons.
Not Kissat. Full-scan BCP intentionally identical for all variants.
Standard library, no network. Output only to explicitly requested path.
"""
import argparse, importlib.util, itertools, json, random, time, platform, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from statistics import median
HERE=Path(__file__).resolve().parent
import factor_core
F=factor_core.load()
SEED=20261211
class Limit(Exception):pass

def bits(x):
 while x:
  b=x&-x;yield b;x^=b

def norm(c):
 s=set(c)
 return None if any(-l in s for l in s) else tuple(sorted(s,key=lambda l:(abs(l),l)))

def check(cs,x):return all(any(bool(x>>(abs(l)-1)&1)==(l>0) for l in c) for c in cs)

def parity_cnf(vs,r):
 return [tuple(-v if b else v for v,b in zip(vs,a)) for a in itertools.product((0,1),repeat=len(vs)) if sum(a)%2!=r]

def extract(cs):
 groups=defaultdict(set)
 for c in cs:
  if 2<=len(c)<=5:
   vs=tuple(abs(l) for l in c);groups[vs].add(tuple(int(l<0) for l in c))
 rows=[]
 for vs,patterns in groups.items():
  for r in (0,1):
   if all(a in patterns for a in itertools.product((0,1),repeat=len(vs)) if sum(a)%2!=r):
    rows.append((sum(1<<(v-1) for v in vs),r))
 return rows

def cnfpoly(c):
 p={0}
 for l in c:
  q=F.mul(p,1<<(abs(l)-1));p=p^q if l>0 else q
 return frozenset(p)

def model_of(a):return sum(1<<(i-1) for i in range(1,len(a)) if a[i]==1)

def false_lit(v,a):return -v if a[v]==1 else v

def clause_for(mask,r,a):
 assigned=0;val=0
 for b in bits(mask):
  v=b.bit_length()
  if a[v]>=0:assigned|=b;val|=b if a[v] else 0
 rem=mask^assigned;rhs=r^(val.bit_count()&1)
 if rem.bit_count()>1:return None
 c=[false_lit(b.bit_length(),a) for b in bits(assigned)]
 if rem:c.append(rem.bit_length() if rhs else -rem.bit_length())
 elif not rhs:return None
 return norm(c)

def gauss(rows,a,w,deadline):
 assigned=sum(1<<(v-1) for v in range(1,len(a)) if a[v]>=0);val=model_of(a);basis={};zero=None
 # Each reduced row retains a combination of original parity rows.
 for i,(mask,rhs) in enumerate(rows):
  if time.perf_counter()>deadline:raise Limit()
  w['xor_row_visits']+=1
  m=mask&~assigned;r=rhs^((mask&val).bit_count()&1);p=1<<i
  while m:
   k=m.bit_length()-1
   if k not in basis:basis[k]=(m,r,p);break
   b,s,q=basis[k];m^=b;r^=s;p^=q;w['xor_row_xors']+=1
  if not m and r:zero=p;break
 if zero is None:
  for k in sorted(basis):
   b,s,q=basis[k]
   for j in list(basis):
    if j>k and basis[j][0]>>k&1:
     m,r,p=basis[j];basis[j]=(m^b,r^s,p^q);w['xor_row_xors']+=1
   if time.perf_counter()>deadline:raise Limit()
 candidates=[zero] if zero is not None else [p for m,r,p in basis.values() if m.bit_count()==1]
 for p in candidates:
  mask=r=0
  for b in bits(p):
   m,s=rows[b.bit_length()-1];mask^=m;r^=s
  c=clause_for(mask,r,a)
  assert c is not None
  yield c,dict(kind='xor',source_ids=[b.bit_length()-1 for b in bits(p)],mask=mask,rhs=r)

def conditional_xor(cs,a,w,deadline):
 groups=defaultdict(dict)
 for i,c in enumerate(cs):
  if time.perf_counter()>deadline:raise Limit()
  w['conditional_clause_visits']+=1
  if any(a[abs(l)]==int(l>0) for l in c):continue
  res=tuple(l for l in c if a[abs(l)]<0)
  if 2<=len(res)<=4:
   groups[tuple(abs(l) for l in res)][tuple(int(l<0) for l in res)]=i
 rows=[];evidence=[]
 for vs,patterns in groups.items():
  for rhs in (0,1):
   needed=[t for t in itertools.product((0,1),repeat=len(vs)) if sum(t)%2!=rhs]
   if all(t in patterns for t in needed):
    ids=[patterns[t] for t in needed];guards=sorted({l for i in ids for l in cs[i] if a[abs(l)]>=0});mask=sum(1<<(v-1) for v in vs)
    rows.append((mask,rhs));evidence.append(dict(mask=mask,rhs=rhs,clause_ids=ids,guards=guards))
 if not rows:return
 for c,p in gauss(rows,a,w,deadline):
  used=[evidence[i] for i in p['source_ids']];guards={l for e in used for l in e['guards']};yield norm(set(c)|guards),dict(kind='conditional_xor',rows=used,mask=p['mask'],rhs=p['rhs'])

def guard_index(cs):
 groups=defaultdict(dict)
 for i,c in enumerate(cs):
  if not 3<=len(c)<=5:continue
  for g in c:
   res=tuple(l for l in c if l!=g);groups[(g,tuple(abs(l) for l in res))][tuple(int(l<0) for l in res)]=i
 out=defaultdict(list)
 for (g,vs),patterns in groups.items():
  if len(patterns)<(1<<(len(vs)-1)):continue
  for rhs in (0,1):
   needed=[t for t in itertools.product((0,1),repeat=len(vs)) if sum(t)%2!=rhs]
   if all(t in patterns for t in needed):
    out[g].append(dict(mask=sum(1<<(v-1) for v in vs),rhs=rhs,clause_ids=[patterns[t] for t in needed],guards=[g]))
 return dict(out)

def indexed_xor(index,a,w,deadline):
 active=[]
 for g,rs in index.items():
  w['guard_visits']+=1
  if a[abs(g)]==int(g<0):active.extend(rs)
 if not active:return
 for c,p in gauss([(r['mask'],r['rhs']) for r in active],a,w,deadline):
  used=[active[i] for i in p['source_ids']];guards={l for e in used for l in e['guards']};yield norm(set(c)|guards),dict(kind='conditional_xor',rows=used,mask=p['mask'],rhs=p['rhs'])

def polynomial_reason(n,cs,a,w,deadline):
 # Simplify using the actual trail, not a guessed target. Local residual core.
 # Bound input/core width and product count; no claim of completeness.
 active=[];score=Counter()
 for idx,c in enumerate(cs):
  if time.perf_counter()>deadline:raise Limit()
  w['poly_clause_visits']+=1
  if any(a[abs(l)]==int(l>0) for l in c):continue
  res=tuple(l for l in c if a[abs(l)]<0)
  if 2<=len(res)<=3:
   active.append((idx,res));score.update(abs(l) for l in res)
 if not active:return None
 # Work on one dense <=7-variable neighborhood. Include only fully contained clauses.
 chosen=set(v for v,_ in score.most_common(7));local=[(i,r) for i,r in active if all(abs(l) in chosen for l in r)][:40]
 if len(local)<2:return None
 vs=sorted(set(abs(l) for _,c in local for l in c));vid={v:i+1 for i,v in enumerate(vs)};d=len(vs)
 fs=[cnfpoly(tuple(vid[abs(l)] if l>0 else -vid[abs(l)] for l in c)) for _,c in local]
 b=F.CoefficientSystem(d,fs)
 # Original HALVETH coefficient engine. base + local products; bounded global1.
 try:
  for stage in range(3):
   if stage==0:pool=((i,0) for i in range(len(fs)))
   elif stage==1:pool=((i,v) for i,f in enumerate(fs) for v in bits(F.support(f)))
   else:pool=((i,1<<v) for i in range(len(fs)) for v in range(d))
   for i,v in pool:
    if time.perf_counter()>deadline:raise Limit()
    b.add(i,v)
    if len(b.sources)>=280 or b.stats['row_xors']>=12000:break
    if 0 in b.rows:break
   # Need explicit unit in row span (not only a single-variable pivot).
   for v in range(d):
    for r in (0,1):
     g=[1<<v]+([0] if r else []);c=b.certificate(g)
     if c is not None:break
    if c is not None:break
   if 0 in b.rows:g=[0];c=b.certificate(g);break
   if c is not None:break
   if len(b.sources)>=280 or b.stats['row_xors']>=12000:break
  if c is None:return None
  cert=dict(goal=sorted(g),factors=b.factor_polys(c));F.replay(fs,cert,d)
  involved=sorted({i for i,_ in cert['factors']});assumptions=set()
  for i in involved:
   j,res=local[i];assumptions.update(l for l in cs[j] if a[abs(l)]>=0)
  # Every assigned literal in these unsatisfied original clauses is false.
  assert all(a[abs(l)]==int(l<0) for l in assumptions)
  result=set(assumptions)
  if g!=[0]:result.add(vs[v] if r else -vs[v])
  w['poly_certificates']+=1
  return norm(result),dict(kind='poly',variables=vs,clauses=[local[i][0] for i in range(len(local))],residuals=[list(r) for _,r in local],certificate=cert,assumptions=sorted(assumptions))
 except F.Limit:return None
 finally:
  for k,v in b.stats.items():w['poly_'+k]+=v

class Solver:
 def __init__(self,n,cs,mode,seconds):
  self.n=n;self.cs=list(dict.fromkeys(c for r in cs if (c:=norm(r)) is not None));self.original=self.cs[:];self.mode=mode;self.deadline=time.perf_counter()+seconds;self.w=Counter();self.a=[-1]*(n+1);self.level=[0]*(n+1);self.reason=[None]*(n+1);self.trail=[];self.dl=0;self.events=[];self.rows=extract(self.cs) if mode!='cdcl' else [];self.activity=Counter(abs(l) for c in self.cs for l in c);self.bump=1.;self.seen=set(self.cs);self.algebra_s=0;self.poly_calls=0;self.guard_index=guard_index(self.original) if mode=='adaptive' else {};self.poly_budget=min(.01,seconds*.1);self.poly_spent=0;self.last_poly_conflict=-32;self.w['indexed_guards']=len(self.guard_index);self.w['indexed_equations']=sum(map(len,self.guard_index.values()))
 def tick(self):
  if time.perf_counter()>self.deadline:raise Limit()
 def add(self,c,proof):
  # Every learned clause, including a duplicate, has a stable index for replay.
  idx=len(self.cs);self.cs.append(c);self.seen.add(c);self.events.append(dict(clause=list(c),**proof));return idx
 def assign(self,l,reason):
  v=abs(l);x=int(l>0);assert self.a[v]<0
  self.a[v]=x;self.level[v]=self.dl;self.reason[v]=reason;self.trail.append(l);self.w['assignments']+=1
 def backtrack(self,lev):
  for l in reversed(self.trail):
   v=abs(l)
   if self.level[v]<=lev:break
   self.a[v]=-1;self.reason[v]=None;self.level[v]=0;self.trail.pop()
  self.dl=lev
 def bcp(self):
  while True:
   self.tick();changed=False
   for idx,c in enumerate(self.cs):
    self.w['clause_visits']+=1;un=[];sat=False
    for l in c:
     self.w['literal_visits']+=1;v=self.a[abs(l)]
     if v==int(l>0):sat=True;break
     if v<0:un.append(l)
    if sat:continue
    if not un:return idx
    if len(un)==1:self.assign(un[0],idx);self.w['bcp']+=1;changed=True
   if not changed:return None
 def callback(self):
  if self.mode=='cdcl' or self.mode.startswith('root') and self.dl:return None,False
  if self.mode=='adaptive' and not self.rows and not self.guard_index and (self.w['conflicts']<32 or self.w['conflicts']-self.last_poly_conflict<32 or self.poly_spent>=self.poly_budget):return None,False
  t=time.perf_counter();self.w['algebra_calls']+=1
  try:
   for c,p in gauss(self.rows,self.a,self.w,self.deadline):
    if c in self.seen:continue
    idx=self.add(c,p);self.w['xor_reasons']+=1;self.w['live_xor_reasons']+=int(self.dl>0)
    un=[l for l in c if self.a[abs(l)]<0];assert len(un)<=1
    if not un:self.w['algebra_conflicts']+=1;return idx,False
    self.assign(un[0],idx);self.w['algebra_propagations']+=1;return None,True
   if (self.mode.startswith('live') or self.mode=='adaptive') and self.dl:
    it=indexed_xor(self.guard_index,self.a,self.w,self.deadline) if self.mode=='adaptive' else conditional_xor(self.original,self.a,self.w,self.deadline)
    for c,p in it:
     if c in self.seen:continue
     idx=self.add(c,p);self.w['conditional_reasons']+=1;self.w['live_xor_reasons']+=1
     un=[l for l in c if self.a[abs(l)]<0];assert len(un)<=1
     if not un:self.w['algebra_conflicts']+=1;return idx,False
     self.assign(un[0],idx);self.w['algebra_propagations']+=1;return None,True
   use_poly=self.mode.endswith('poly') and self.poly_calls<100 and (self.w['algebra_calls']<=2 or self.w['algebra_calls']%4==0)
   use_poly=use_poly or (self.mode=='adaptive' and self.w['conflicts']>=32 and self.w['conflicts']-self.last_poly_conflict>=32 and self.poly_spent<self.poly_budget)
   if use_poly:
    self.poly_calls+=1;self.w['poly_calls']+=1
    pt=time.perf_counter();self.last_poly_conflict=self.w['conflicts']
    try:res=polynomial_reason(self.n,self.cs,self.a,self.w,min(self.deadline,pt+(.025 if self.mode!='adaptive' else max(0,self.poly_budget-self.poly_spent))))
    finally:self.poly_spent+=time.perf_counter()-pt
    if res:
     c,p=res
     if c not in self.seen:
      idx=self.add(c,p);self.w['poly_reasons']+=1;self.w['live_poly_reasons']+=int(self.dl>0);un=[l for l in c if self.a[abs(l)]<0];assert len(un)<=1
      if not un:self.w['algebra_conflicts']+=1;return idx,False
      self.assign(un[0],idx);self.w['algebra_propagations']+=1;return None,True
   return None,False
  except Limit:
   self.tick();self.w['algebra_local_limits']+=1;return None,False
  finally:self.algebra_s+=time.perf_counter()-t
 def analyze(self,idx):
  # Resolve conflict with latest implied assignment until one current-level literal remains.
  c=set(self.cs[idx]);start=idx;steps=[]
  assert all(self.a[abs(l)]==int(l<0) for l in c)
  top=max((self.level[abs(l)] for l in c),default=0)
  if top<self.dl:self.backtrack(top)
  while sum(self.level[abs(l)]==self.dl for l in c)>(0 if self.dl==0 else 1):
   l=next(l for l in reversed(self.trail) if -l in c and self.level[abs(l)]==self.dl)
   rid=self.reason[abs(l)];assert rid is not None
   r=set(self.cs[rid]);assert l in r;c.remove(-l);r.remove(l);c.update(r);assert not any(-k in c for k in c);steps.append([rid,abs(l)]);self.w['resolution_steps']+=1
  learned=norm(c);i=self.add(learned,dict(kind='resolution',start=start,steps=steps));self.w['learned_clauses']+=1
  if not learned:return False
  assert self.dl>0
  lit=next(l for l in learned if self.level[abs(l)]==self.dl)
  lev=max((self.level[abs(l)] for l in learned if l!=lit),default=0)
  self.w['backjump_levels']+=self.dl-lev
  for l in learned:self.activity[abs(l)]+=self.bump
  self.bump*=1.05
  self.backtrack(lev);self.assign(lit,i);return True
 def run(self):
  t=time.perf_counter();status='UNKNOWN';model=None
  try:
   while True:
    c=self.bcp()
    if c is None:
     if all(any(self.a[abs(l)]==int(l>0) for l in cl) for cl in self.original):status='SAT';model=model_of(self.a);break
     c,changed=self.callback()
     if changed:continue
    if c is not None:
     self.w['conflicts']+=1
     if not self.analyze(c):status='UNSAT';break
     continue
    v=max((v for v in range(1,self.n+1) if self.a[v]<0),key=lambda v:(self.activity[v],-v));self.dl+=1;self.w['decisions']+=1;self.assign(v,None)
  except Limit:pass
  elapsed=(time.perf_counter()-t)*1000
  if status=='SAT':assert check(self.original,model)
  return dict(status=status,model=model,ms=elapsed,algebra_ms=self.algebra_s*1000,work=dict(self.w),events=self.events,initial_clauses=self.original,parities=self.rows)

# Independent proof replay: algebraic reasons imply their clause globally; resolution is explicit.
def audit(n,r):
 cs=[tuple(c) for c in r['initial_clauses']];original=set(cs);rows=r['parities'];cnt=Counter()
 for m,rhs in rows:
  assert all(norm(c) in original for c in parity_cnf([b.bit_length() for b in bits(m)],rhs))
 for e in r['events']:
  c=tuple(e['clause']);kind=e['kind'];cnt[kind]+=1
  if kind=='resolution':
   out=set(cs[e['start']]);
   for j,v in e['steps']:
    oth=set(cs[j]);l=v if v in out else -v;assert l in out and -l in oth;out=(out-{l})|(oth-{-l})
   assert out==set(c)
  elif kind=='xor':
   m=b=0
   for j in e['source_ids']:
    mm,bb=rows[j];m^=mm;b^=bb
   assert (m,b)==(e['mask'],e['rhs']);assert {abs(l) for l in c}=={v.bit_length() for v in bits(m)};assert sum(l<0 for l in c)%2!=b
  elif kind=='conditional_xor':
   m=b=0;guards=set()
   for row in e['rows']:
    g=set(row['guards']);vset={v.bit_length() for v in bits(row['mask'])};assert not (vset&{abs(l) for l in g})
    residual=[]
    for i in row['clause_ids']:
     assert 0<=i<len(cs);orig=cs[i];assert all(abs(l) in vset or l in g for l in orig);residual.append(norm(l for l in orig if abs(l) in vset))
    assert all(norm(c0) in residual for c0 in parity_cnf(sorted(vset),row['rhs']))
    m^=row['mask'];b^=row['rhs'];guards.update(g)
   assert (m,b)==(e['mask'],e['rhs']);mv={v.bit_length() for v in bits(m)};part={l for l in c if abs(l) in mv};assert set(c)==guards|part;assert {abs(l) for l in part}==mv;assert sum(l<0 for l in part)%2!=b
  else:
   vs=e['variables'];mp={v:i+1 for i,v in enumerate(vs)};ass=set(e['assumptions']);falsified={abs(l):int(l<0) for l in ass};assert len(falsified)==len(ass)
   cert=e['certificate'];used={i for i,_ in cert['factors']};fs=[]
   for i,(idx,res) in enumerate(zip(e['clauses'],e['residuals'])):
    assert 0<=idx<len(cs);orig=cs[idx]
    if i in used:
     assert set(orig)==set(res)|{l for l in orig if l in ass};assert not any(abs(l) in falsified for l in res)
    fs.append(cnfpoly(tuple(mp[abs(l)] if l>0 else -mp[abs(l)] for l in res)))
   F.replay(fs,cert,len(vs),False)
   g=cert['goal'];goal=set(ass)
   if g!=[0]:
    vv=next(t.bit_length() for t in g if t);goal.add(vs[vv-1] if 0 in g else -vs[vv-1])
   assert set(c)==goal
  cs.append(c)
 if r['status']=='UNSAT':assert cs[-1]==()
 if r['status']=='SAT':assert check(r['initial_clauses'],r['model'])
 return dict(cnt)

def run(n,cs,mode,seconds):
 t=time.perf_counter();s=Solver(n,cs,mode,seconds);prep=(time.perf_counter()-t)*1000;r=s.run();r['ms']+=prep;r['prep_ms']=prep;r['audit']=audit(n,r);return r

def rand3(n,rng,planted=False):
 target=rng.getrandbits(n);cs=set()
 while len(cs)<round(4.26*n):
  c=norm(tuple(v if rng.randrange(2) else -v for v in rng.sample(range(1,n+1),3)))
  if planted and not check([c],target):continue
  cs.add(c)
 return sorted(cs)

def tseitin(v,rng,odd):
 while True:
  order=list(range(v));rng.shuffle(order);matching=list(zip(order[::2],order[1::2]))
  if all((a-b)%v not in (1,v-1) for a,b in matching):break
 edges=[(i,(i+1)%v) for i in range(v)]+matching;ids=list(range(1,len(edges)+1));rng.shuffle(ids);adj=[[] for _ in range(v)]
 for (a,b),i in zip(edges,ids):adj[a].append(i);adj[b].append(i)
 charges=[rng.randrange(2) for _ in range(v-1)];charges.append((sum(charges)+odd)%2)
 cs=[c for es,r in zip(adj,charges) for c in parity_cnf(es,r)];rng.shuffle(cs);return len(edges),cs

def gated(n,rng,unsat):
 # A branch activates one of two inconsistent parity systems. At root no
 # complete parity encoding on the three/four-variable support is visible.
 v,cs=tseitin(n,rng,1);out=[(-(v+1),)+c for c in cs]
 if unsat:
  _,cs2=tseitin(n,rng,1);out.extend((v+1,)+c for c in cs2)
 else:
  _,cs2=tseitin(n,rng,0);out.extend((v+1,)+c for c in cs2)
 return v+1,out

def pigeon(h):
 v=lambda i,j:i*h+j+1;return h*(h+1),[tuple(v(i,j) for j in range(h)) for i in range(h+1)]+[(-v(i,j),-v(k,j)) for j in range(h) for i in range(h+1) for k in range(i+1,h+1)]

def suite():
 rng=random.Random(SEED)
 for n in (20,32,48,64):
  for j in range(3):yield f'random-{n}-{j}','3SAT',n,rand3(n,rng),None
  yield f'planted-{n}','3SAT',n,rand3(n,rng,True),'SAT'
 for v in (8,16,32,64):
  for unsat in (False,True):yield f'gated-{v}-{int(unsat)}','gated-XOR',*gated(v,rng,unsat),'UNSAT' if unsat else 'SAT'
 for h in (3,4,5):yield f'php-{h}','PHP',*pigeon(h),'UNSAT'
 for v in (8,16,32,64):
  for odd in (0,1):yield f'parity-{v}-{odd}','XOR',*tseitin(v,rng,odd),'UNSAT' if odd else 'SAT'
 # Local nonlinear conditional reasoning: requires dynamically activating constraint.
 for k in (3,6,12):
  # g=1 -> all local OR violation equations forbid g with nonlinear combos;
  # g=0 leaves a satisfiable branch. No unit clauses initially.
  cs=[];g=2*k+1
  for j in range(k):
   a,b=2*j+1,2*j+2
   cs.extend([(-g,a,b),(-g,a,-b),(-g,-a,b),(-g,-a,-b)])
  yield f'conditional-{k}','conditional',g,cs,'SAT'
  cs=[]
  for j in range(k):
   a,b=2*j+1,2*j+2;cs.extend([(-g,-a,b),(-g,-a,-b)])
  yield f'nonlinear-gate-{k}','nonlinear-gate',g,cs,'SAT'

def selftest():
 rng=random.Random(SEED+41);counts=Counter();certs=Counter()
 for t in range(240):
  n=rng.randrange(1,8);cs=[]
  for _ in range(rng.randrange(1,25)):
   cs.append(tuple(v if rng.randrange(2) else -v for v in rng.sample(range(1,n+1),rng.randrange(0 if t%12==0 else 1,min(3,n)+1))))
  if t%3==0 and n>=3:cs.extend(parity_cnf([1,2,3],rng.randrange(2)))
  truth='SAT' if any(check(cs,x) for x in range(1<<n)) else 'UNSAT';counts[truth]+=1
  for mode in ('cdcl','root','root-poly','live-xor','live-poly','adaptive'):
   r=run(n,cs,mode,1);assert r['status']==truth,(t,mode,r);certs.update(r['audit'])
 # Explicit live XOR & polynomial controls checked through real callback.
 n=4;cs=parity_cnf([1,2,3],0)+parity_cnf([1,2,4],0);s=Solver(n,cs,'live-xor',1);s.dl=1;s.assign(3,None);_,change=s.callback();assert change and s.a[4]==1;certs.update(audit(n,dict(initial_clauses=s.original,events=s.events,parities=s.rows,status='UNKNOWN')))
 # Under a decision g=1, four 3-clauses reduce to all four assignments of a,b forbidden.
 s=Solver(3,[(-3,1,2),(-3,1,-2),(-3,-1,2),(-3,-1,-2)],'live-poly',1);s.dl=1;s.assign(3,None);idx,change=s.callback();assert idx is not None and not change;certs.update(audit(3,dict(initial_clauses=s.original,events=s.events,parities=s.rows,status='UNKNOWN')))
 for odd in (False,True):
  n,cs=gated(8,rng,odd);r=run(n,cs,'live-xor',2);assert r['status']==('UNSAT' if odd else 'SAT');assert r['work'].get('conditional_reasons',0)>0;certs.update(r['audit'])
 return dict(cases=240,solver_runs=1440,truth=dict(counts),proof_steps=dict(certs),explicit_callback_controls=4)

def main():
 p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=.3);p.add_argument('--repeats',type=int,default=3);p.add_argument('--out',type=Path);p.add_argument('--selftest',action='store_true');args=p.parse_args();assert args.seconds>0 and args.repeats>0
 validation=selftest();print('SELFTEST',validation,flush=True)
 if args.selftest:return
 report=dict(experiment='HALVETH live 1-UIP CDCL research reference, not Kissat',seed=SEED,platform=platform.platform(),seconds=args.seconds,repeats=args.repeats,validation=validation,instances=[],limits='Synthetic suite; native Kissat not executed; bounded polynomial work; audit outside timing; full-scan reference CDCL; timeout checked cooperatively, not an OS hard cap.')
 for name,family,n,cs,truth in suite():
  item=dict(name=name,family=family,n=n,m=len(cs),clauses=cs,expected=truth,results={})
  for mode in ('cdcl','root','root-poly','live-xor','live-poly','adaptive'):
   rs=[run(n,cs,mode,args.seconds) for _ in range(args.repeats)];r=sorted(rs,key=lambda r:r['ms'])[len(rs)//2];r['statuses']=[a['status'] for a in rs];r['times_ms']=[a['ms'] for a in rs];r['median_ms']=median(r['times_ms']);item['results'][mode]=r
   for a in rs:
    if truth and a['status']!='UNKNOWN':assert a['status']==truth
  assert len({s for r in item['results'].values() for s in r['statuses'] if s!='UNKNOWN'})<=1
  report['instances'].append(item);print(name,[(k,v['status'],round(v['median_ms'],2),v['work'].get('decisions',0),v['work'].get('live_xor_reasons',0),v['work'].get('live_poly_reasons',0)) for k,v in item['results'].items()],flush=True)
  if args.out:args.out.write_text(json.dumps(report,indent=2))
 print('DONE',flush=True)
if __name__=='__main__':main()
