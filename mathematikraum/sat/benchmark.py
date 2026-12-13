#!/usr/bin/env python3
"""HALVETH SAT benchmark; standard library + available reference solvers.
Same CNF for every solver, known RHS, fixed seed, bounded algebra, no network.
"""
import argparse,ctypes,ctypes.util,hashlib,importlib.util,itertools,json,platform,random,re,signal,sys,time,threading
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent; SEED=20261211

def load(name):
 p=HERE/('HALVETH-REISSVERSCHLUSS-'+name+'.py');s=importlib.util.spec_from_file_location('h_'+name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
import factor_core
F=factor_core.load();M=load('MULTIPLIKATION');J=load('GEMEINSAM');I=load('ZERTIFIKATE')
F.MAX_COLUMNS=3000;F.MAX_TERMS=5000;F.MAX_XORS=100000
class Budget(Exception):pass

def check(cs,x):return all(any(bool(x>>(abs(l)-1)&1)==(l>0) for l in c) for c in cs)
def cnfpoly(c):
 p={0}
 for l in c:
  q=F.mul(p,1<<(abs(l)-1));p=q^p if l>0 else q
 return frozenset(p)
def rand3(n,rng,planted=False):
 x=rng.getrandbits(n);cs=[];seen=set()
 while len(cs)<round(n*4.26):
  c=tuple(v if rng.randrange(2) else -v for v in sorted(rng.sample(range(1,n+1),3)))
  if c in seen or (planted and not check([c],x)):continue
  seen.add(c);cs.append(c)
 return n,cs
def pigeon(h,rng,sat):
 p=h if sat else h+1;v=lambda i,j:i*h+j+1
 cs=[tuple(v(i,j) for j in range(h)) for i in range(p)]+[(-v(i,j),-v(k,j)) for j in range(h) for i in range(p) for k in range(i+1,p)]
 rng.shuffle(cs);return p*h,cs
def tseitin(v,rng,odd,random_matching=False):
 if random_matching:
  while True:
   order=list(range(v));rng.shuffle(order);matching=list(zip(order[::2],order[1::2]))
   if all((a-b)%v not in (1,v-1) for a,b in matching):break
 else:matching=[(i,i+v//2) for i in range(v//2)]
 edges=[(i,(i+1)%v) for i in range(v)]+matching;ids=list(range(1,len(edges)+1));rng.shuffle(ids);adj=[[] for _ in range(v)]
 for (a,b),i in zip(edges,ids):adj[a].append(i);adj[b].append(i)
 charges=[rng.randrange(2) for _ in range(v-1)];charges.append((sum(charges)+odd)%2)
 cs=[tuple(-i if b else i for i,b in zip(es,a)) for es,r in zip(adj,charges) for a in itertools.product((0,1),repeat=len(es)) if sum(a)%2!=r];rng.shuffle(cs);return len(edges),cs
def instances():
 rng=random.Random(SEED)
 for n in (20,40,60,100,150):
  for k in range(5):yield f'r3-{n}-{k}','random3',*rand3(n,rng),None
  yield f'planted-{n}','planted3',*rand3(n,rng,True),'SAT'
 for h in (3,4,5,6,7,8):
  yield f'php-{h}','pigeonhole',*pigeon(h,rng,False),'UNSAT'
  yield f'php-sat-{h}','pigeonhole-SAT',*pigeon(h,rng,True),'SAT'
 for v in (8,16,32,64,128):
  for odd in (0,1):yield f'tseitin-{v}-{odd}','parity',*tseitin(v,rng,odd),('UNSAT' if odd else 'SAT')
 for name,n,c,e in [('empty',3,[],'SAT'),('empty-clause',3,[()],'UNSAT'),('units',3,[(1,),(-1,)],'UNSAT'),('multi',4,[(1,2),(-3,4)],'SAT'),('tautology',2,[(1,-1)],'SAT')]:yield name,'control',n,c,e

def extra_instances():
 rng=random.Random(SEED+1)
 for n in (250,300):
  for k in range(3):yield f'hard-r3-{n}-{k}','hard-random3',*rand3(n,rng),None
 for v in (32,64,128,256):
  for odd in (0,1):yield f'random-tseitin-{v}-{odd}','random-parity',*tseitin(v,rng,odd,True),('UNSAT' if odd else 'SAT')

def timed(fn):
 t=time.perf_counter();r=fn();r['ms']=round((time.perf_counter()-t)*1000,4);return r
def lift(x,layers):
 for mp in reversed(layers):x=sum(k for k,p in mp.items() if F.ev(p,x))
 return x
def sub(p,mp,w,deadline):
 q=set()
 for t in p:
  prod={0}
  for v in F.bits(t):
   b=mp[v];w['substitution_pair_products']+=len(prod)*len(b)
   if w['substitution_pair_products']>150000 or time.perf_counter()>deadline:raise Budget('substitution budget')
   tmp=set()
   for i in prod:
    for j in b:
     k=i|j
     if k in tmp:tmp.remove(k)
     else:tmp.add(k)
   prod=tmp
  q.symmetric_difference_update(prod)
  if len(q)>5000:raise Budget('substitution terms')
 return frozenset(q)
def algebra(n,cs,seconds):
 t=time.perf_counter();deadline=t+seconds;fs=[cnfpoly(c) for c in cs];d=n;free=[1<<i for i in range(n)];layers=[];aff=[];work=Counter();traces=[];proofs=[];limit=None;status='UNKNOWN';model=None
 for rnd in range(n+1):
  if time.perf_counter()>deadline:limit='symbolic wall';break
  b=F.CoefficientSystem(d,fs);last='base'
  try:
   for stage in ('base','local1','global1','global2'):
    last=stage
    if stage=='base':candidates=((i,0) for i in range(len(fs)))
    elif stage=='local1':
     pool=[]
     for i,p in enumerate(fs):
      for v in F.bits(F.support(p)):
       work['candidate_scores']+=1;work['scoring_term_visits']+=len(p);pool.append((-sum(not(t&v) and (t|v) in p for t in p),i,v))
      if time.perf_counter()>deadline:raise Budget('symbolic wall')
     pool.sort();candidates=((i,v) for _,i,v in pool)
    else:
     k=int(stage[-1]);candidates=((i,sum(v)) for i in range(len(fs)) for v in itertools.combinations((1<<j for j in range(d)),k))
    for i,v in candidates:
     if time.perf_counter()>deadline:raise Budget('symbolic wall')
     b.add(i,v)
     if 0 in b.rows or b.affine_rank==d:break
    if 0 in b.rows or b.affine_rank:break
  except (F.Limit,Budget) as e:limit=str(e)
  work.update(b.stats);traces.append(dict(stage=last,variables=d,rank=b.affine_rank,columns=len(b.sources),coordinates=len(b.terms),limit=limit))
  if 0 in b.rows:
   c=b.certificate([0]);assert c is not None;certs=[dict(goal=[0],factors=b.factor_polys(c))]
  else:certs=[dict(goal=b.decode(r),factors=b.factor_polys(c)) for k,(r,c) in sorted(b.rows.items()) if 1<=k<=d]
  for c in certs:F.replay(fs,c,d,False)
  work['replayed_certificates']+=len(certs)
  if certs:proofs.append(dict(variables=d,free_original_masks=free[:],equations=[sorted(p) for p in fs],certificates=certs,sources=b.sources[:]))
  if 0 in b.rows:status='UNSAT';break
  rows=[frozenset(c['goal']) for c in certs]
  for p in rows:aff.append((sum(free[x.bit_length()-1] for x in p if x),int(0 in p)))
  mp,newd=M.affine_map(d,rows);assert newd==d-b.affine_rank
  candidate=lift(lift(0,[mp]),layers);work['candidate_models_checked']+=1
  if check(cs,candidate):status='SAT';model=candidate;break
  if newd==0:status='UNSAT';break
  if not rows or limit:break
  try:newfs=[sub(p,mp,work,deadline) for p in fs]
  except Budget as e:limit=str(e);break
  pivots={max(p) for p in rows};free=[v for i,v in enumerate(free) if (1<<i) not in pivots];layers.append(mp);d=newd;fs=newfs
 return dict(status=status,model=model,derived=aff,work=dict(work),trace=traces,limit=limit,proofs=proofs,ms=round((time.perf_counter()-t)*1000,4))

def dpll(n,cs,seconds,aff=()):
 t=time.perf_counter();deadline=t+max(0,seconds);work=Counter();clauses=[]
 for c in cs:
  p=m=0
  for l in c:
   if l>0:p|=1<<(l-1)
   else:m|=1<<(-l-1)
  if not p&m:clauses.append((p,m))
 def dfs(assigned,val):
  work['nodes']+=1
  while True:
   if time.perf_counter()>deadline:raise Budget('DPLL time')
   changed=False;short=[];scores=Counter()
   for p,m in clauses:
    work['clause_visits']+=1
    if p&val or m&assigned&~val:continue
    u=(p|m)&~assigned
    if not u:return None
    if not u&(u-1):assigned|=u;val|=p&u;changed=True;work['unit_assignments']+=1
    else:short.append(u)
   for mask,rhs in aff:
    work['xor_visits']+=1;u=mask&~assigned;needed=rhs^((mask&val).bit_count()&1)
    if not u:
     if needed:return None
    elif not u&(u-1):assigned|=u;val|=u if needed else 0;changed=True;work['xor_assignments']+=1
   if changed:continue
   if not short and check(cs,val):return val
   for u in short:
    weight=1<<max(0,8-min(8,u.bit_count()))
    for v in F.bits(u):scores[v]+=weight
   if not scores:return None
   v=max(scores,key=scores.get);work['decisions']+=1;break
  ans=dfs(assigned|v,val|v);return ans if ans is not None else dfs(assigned|v,val)
 try:x=dfs(0,0);status='SAT' if x is not None else 'UNSAT'
 except (Budget,RecursionError):x=None;status='UNKNOWN'
 return dict(status=status,model=x,work=dict(work),ms=round((time.perf_counter()-t)*1000,4))

class NativeZ3:
 def __init__(self):
  z=ctypes.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
  def f(n,args,ret):p=getattr(z,n);p.argtypes=args;p.restype=ret;return p
  P=ctypes.c_void_p;self.conf=f('Z3_mk_config',[],P);self.ctx=f('Z3_mk_context',[P],P);self.dc=f('Z3_del_config',[P],None);self.dx=f('Z3_del_context',[P],None);self.eval=f('Z3_eval_smtlib2_string',[P,ctypes.c_char_p],ctypes.c_char_p);self.version=f('Z3_get_full_version',[],ctypes.c_char_p)().decode()
 def solve(self,n,cs,seconds,aff=(),anf=False):
  c=self.conf();ctx=self.ctx(c);self.dc(c)
  try:
   text=[f'(set-option :timeout {max(1,int(seconds*1000))})']+[f'(declare-const x{i} Bool)' for i in range(1,n+1)]
   def lit(l):return f'x{l}' if l>0 else f'(not x{-l})'
   for row in cs:text.append('(assert '+('false' if not row else lit(row[0]) if len(row)==1 else '(or '+' '.join(map(lit,row))+')')+')')
   for mask,rhs in aff:
    vs=[f'x{v.bit_length()}' for v in F.bits(mask)];p=vs[0] if len(vs)==1 else '(xor '+' '.join(vs)+')';text.append(f'(assert {p})' if rhs else f'(assert (not {p}))')
   text.append('(check-sat-using (! sat :anf true :anf.exlin true))' if anf else '(check-sat-using sat)');ans=self.eval(ctx,'\n'.join(text).encode()).decode().strip();status={'sat':'SAT','unsat':'UNSAT','unknown':'UNKNOWN'}.get(ans,'ERROR');x=None
   if status=='SAT':
    s=self.eval(ctx,('(get-value ('+' '.join(f'x{i}' for i in range(1,n+1))+'))').encode()).decode();vals=re.findall(r'\(x(\d+) (true|false)\)',s);assert len(vals)==n,(n,s);x=sum(1<<(int(i)-1) for i,v in vals if v=='true')
   return dict(status=status,model=x)
  finally:self.dx(ctx)
class PythonZ3:
 def __init__(self):import z3;self.z=z3;self.version=z3.get_full_version()
 def solve(self,n,cs,seconds,aff=(),anf=False):
  z=self.z;vs=[z.Bool(f'x{i}') for i in range(n)];s=z.Tactic('sat').solver();s.set(timeout=max(1,int(seconds*1000)))
  if anf:s.set(anf=True,**{'anf.exlin':True})
  for c in cs:s.add(z.Or(*[vs[abs(l)-1] if l>0 else z.Not(vs[abs(l)-1]) for l in c]))
  for mask,rhs in aff:
   a=[vs[v.bit_length()-1] for v in F.bits(mask)];p=a[0]
   for v in a[1:]:p=z.Xor(p,v)
   s.add(p if rhs else z.Not(p))
  r=s.check();x=None
  if r==z.sat:
   m=s.model();x=sum(1<<i for i,v in enumerate(vs) if z.is_true(m.eval(v,model_completion=True)))
  return dict(status=str(r).upper(),model=x)
def sympy_solve(n,cs,seconds):
 from sympy.logic.algorithms.dpll2 import SATSolver
 if not hasattr(signal,'setitimer'):return dict(status='SKIPPED',reason='POSIX timer unavailable')
 def expire(*a):raise Budget('DPLL2 time')
 old=signal.signal(signal.SIGALRM,expire);signal.setitimer(signal.ITIMER_REAL,seconds)
 try:
  if any(not c for c in cs):return dict(status='UNSAT',model=None)
  clauses=[set(c) for c in cs if not any(-l in c for l in c)]
  if not clauses:return dict(status='SAT',model=0)
  s=SATSolver(clauses,set(range(1,n+1)),set());m=next(s._find_model(),None)
  return dict(status='SAT' if m is not None else 'UNSAT',model=None if m is None else sum(1<<(i-1) for i,v in m.items() if v))
 except (Budget,RecursionError):return dict(status='UNKNOWN',model=None)
 finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
def pysat_run(name,n,cs,seconds):
 from pysat.solvers import Solver
 with Solver(name=name,bootstrap_with=cs) as s:
  timer=threading.Timer(seconds,s.interrupt);timer.start()
  try:r=s.solve_limited(expect_interrupt=True);m=s.get_model() if r is True else None
  finally:timer.cancel();timer.join();s.clear_interrupt()
  return dict(status='SAT' if r is True else 'UNSAT' if r is False else 'UNKNOWN',model=sum(1<<(i-1) for i in m if 0<i<=n) if m is not None else None,work=s.accum_stats())

def opt_proof(p):
 fs=[set(f) for f in p['equations']];pairs=[tuple(v) for v in p['sources']];raw=[F.mul(fs[i],m) for i,m in pairs];terms=sorted(set().union(*raw,*[set(c['goal']) for c in p['certificates']]));ids={v:i for i,v in enumerate(pairs)};coords={t:i for i,t in enumerate(terms)};enc=lambda p:sum(1<<coords[t] for t in p)
 cols=[enc(p) for p in raw];goals=[enc(c['goal']) for c in p['certificates']];start=J.encode(p['certificates'],ids)
 t=time.perf_counter();_,ker,_=I.basis(cols,list(range(len(cols))));single=[I.descend(c,ker)[0] for c in start];single_ms=(time.perf_counter()-t)*1000
 t=time.perf_counter();joint,w,trace=J.optimize(cols,goals,[start,single],seed=SEED,restarts=8,pair_rounds=1);joint_ms=(time.perf_counter()-t)*1000
 for a in (start,single,joint):assert all(J.combine(cols,c)==g for c,g in zip(a,goals))
 return dict(goals=len(goals),columns=len(cols),original=J.score(start),individual=J.score(single),joint=J.score(joint),individual_ms=single_ms,joint_ms=joint_ms,work=w,trace=trace)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',default='SAT-ERGEBNIS.json');ap.add_argument('--seconds',type=float,default=.5);ap.add_argument('--external',action='store_true');ap.add_argument('--quick',action='store_true');ap.add_argument('--extra',action='store_true',help='only larger random 3-SAT and random matching parity suite, plus Z3 ANF');args=ap.parse_args();seconds=args.seconds
 if seconds<=0:ap.error('seconds > 0 required')
 try:z=PythonZ3()
 except ImportError:
  try:z=NativeZ3()
  except OSError:z=None
 try:import sympy;from sympy.logic.algorithms.dpll2 import SATSolver;has_sympy=True
 except ImportError:has_sympy=False
 report=dict(seed=SEED,platform=platform.platform(),python=sys.version,seconds=seconds,symbolic_seconds=min(.15,seconds*.3),z3_version=z.version if z else None,sympy_version=sympy.__version__ if has_sympy else None,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('HALVETH-*.py')},instances=[],certificate_postprocessing=[])
 for name,family,n,cs,expected in (extra_instances() if args.extra else instances()):
  if args.quick and family=='random3' and not name.endswith('-0'):continue
  cs=list(cs);dimacs=f'p cnf {n} {len(cs)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in cs)
  a=algebra(n,cs,min(.15,seconds*.3));proofs=a.pop('proofs');aff=a.pop('derived');res={'algebra':a};remaining=max(0,seconds-a['ms']/1000)
  if a['status']!='UNKNOWN':res['zipper']=dict(status=a['status'],model=a['model'],ms=a['ms'],work={},fallback=False);res['zipper_z3']=dict(res['zipper'])
  else:
   d=dpll(n,cs,remaining,aff);d['ms']=round(d['ms']+a['ms'],4);d['fallback']=True;res['zipper']=d
   if z:
    q=timed(lambda:z.solve(n,cs,remaining,aff)) if remaining>0 else dict(status='UNKNOWN',model=None,ms=0);q['ms']=round(q['ms']+a['ms'],4);q['fallback']=True;res['zipper_z3']=q
  res['dpll_control']=dpll(n,cs,seconds)
  if z:
   res['z3']=timed(lambda:z.solve(n,cs,seconds))
   if args.extra:res['z3_anf']=timed(lambda:z.solve(n,cs,seconds,anf=True))
  if has_sympy:res['sympy_dpll2']=timed(lambda:sympy_solve(n,cs,seconds))
  if args.external:
   for name2 in ('m22','g4'):
    try:res[name2]=timed(lambda:pysat_run(name2,n,cs,seconds))
    except ImportError:pass
    except (NotImplementedError,RuntimeError) as e:res[name2]=dict(status='SKIPPED',reason=str(e))
  decisions={v['status'] for v in res.values()}&{'SAT','UNSAT'};assert len(decisions)<=1,(name,decisions);assert expected is None or not decisions or decisions=={expected},(name,expected,decisions)
  for k,v in res.items():
   if v['status']=='SAT':assert check(cs,v['model']),(name,k,v)
  if len(report['certificate_postprocessing'])<8:
   for p in proofs:
    if 1<=len(p['certificates'])<=32 and len(p['sources'])<=300:
     r=opt_proof(p);r['instance']=name;report['certificate_postprocessing'].append(r);break
  report['instances'].append(dict(id=name,family=family,n=n,m=len(cs),dimacs_sha256=hashlib.sha256(dimacs.encode()).hexdigest(),known=expected,clauses=cs,derived_affine=aff,results=res,proofs=proofs))
  print(name,n,len(cs),' '.join(f'{k}={v["status"]}:{v.get("ms",0):.2f}ms' for k,v in res.items()),flush=True,file=sys.stderr)
  Path(args.out).write_text(json.dumps(report,indent=2),encoding='utf-8')
 report['all_model_and_cross_checks_passed']=True;Path(args.out).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(dict(instances=len(report['instances']),out=args.out,checks=True)))
if __name__=='__main__':main()
