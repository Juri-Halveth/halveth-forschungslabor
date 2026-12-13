"""Tiny brute-force rank 1 and 2 controls, plus strict completion batch identities."""
from pathlib import Path
import tempfile,random,subprocess as sp,sys,runpy,os,hashlib
from itertools import product
from collections import Counter
from gegenprobe import require,rank,xor


def test(root):
    os.environ['OMP_NUM_THREADS']='1'
    for row in (root/'SHA256SUMS.txt').read_text().splitlines():
        h,n=row.split('  ',1)
        require(hashlib.sha256((root/n).read_bytes()).hexdigest()==h,n)
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        for name in ['fasern','rang2','finish']:
            src=(root if name=='finish' else root/'basis')/(name+'.cpp')
            sp.run(['g++','-std=c++17','-O3','-march=native','-fopenmp',src,'-o',folder/name],check=True)
        rng=random.Random(301219)
        cnt=Counter()
        for case in range(52):
            ax=[1,1<<63,1<<64,1<<127]
            cols=ax+[xor(c for c in ax if rng.getrandbits(1)) for _ in range(3)]
            if case%4==0:
                cols[4]=cols[0]^cols[1]
                cols[5]=cols[2]^cols[3]
            if case%7==0:
                cols[5:]=[0,0]
            p=bytes([1,1,2,2,0,0,0] if case%4==0 else [rng.randint(1,3) for _ in ax]+[0]*3)
            want={1:set(),2:set()}
            for q in product(range(4),repeat=7):
                if q.count(0)<4:
                    continue
                diff=[a^b for a,b in zip(p,q)]
                if all(xor(c for c,x in zip(cols,diff) if x&w)==0 for w in (1,2)):
                    want[rank(diff)].add(bytes(q))
            for k,name,args,head in [(1,'fasern',[3,5,1000],'7 1 2'),(2,'rang2',[3,5],'7 2 1')]:
                text='\n'.join([head]+[f'{x>>64} {x%(2**64)}' for x in cols]+[' '.join(map(str,p))])+'\n'
                cp=sp.run([folder/name,*map(str,args)],input=text,text=True,capture_output=True,check=True)
                got=set()
                for line in cp.stdout.splitlines():
                    if line.startswith("E "):
                        require(line.split()[7]=='1','partial')
                        continue
                    target=bytes.fromhex(line.split()[-1])
                    require(target in want[k],'false positive')
                    got.add(target)
                if k==1:
                    require("skipped_large=0 dependent=0" in cp.stderr,"incomplete")
                require(got==want[k],f"tiny rank-{k}, case {case}")
                cnt[k,bool(got)]+=1
        require(len(cnt)==4,'tiny coverage')
        print("PASS tiny rank controls",dict(cnt),"tested",52*4**7,"plans")
        original=sp.run
        batches=[]
        def checked(command,*a,**kw):
            cp=original(command,*a,**kw)
            n=int(kw['input'].splitlines()[0].split()[1])
            ids=sorted(int(row.split()[0]) for row in cp.stdout.splitlines())
            require(ids==list(range(n)), 'control IDs missing or duplicate')
            batches.append(n)
            return cp
        sp.run=checked
        sys.argv=['controls_new.py',str(folder/'finish')]
        try:
            runpy.run_path(str(root/'controls_new.py'),run_name='__main__')
        finally:
            sp.run=original
        require(len(batches)==12 and sum(batches)==248,'control coverage')
        print('PASS 248 completion IDs across 12 batches')


if __name__=="__main__":
    test(Path(sys.argv[1]))
