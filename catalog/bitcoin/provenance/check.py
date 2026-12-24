"""HALVETH | public BIP 360 construction vectors only. No signing or networking."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REV = '79c931ea252c154f3afee2e2ca2c174f329e97cc'
DIR = 'bip-0360/ref-impl/common/tests/data/'
PINS = {
    'p2mr_construction.json':'6d14251b5812b8c1c990f473db8014aeda892bbbd7fa91659fab116e0e05cdf5',
    'p2mr_pqc_construction.json':'a576c784a52dcd0cf93437c2783dffd34a622cff2c4dfbc61d319eeccc16f758'
}
CODEC = 'fbeb2a01fdae651877262c4902d237dd28d56f0e35b0fc137d3dd97854b18b08'

def check(ok, label):
    if not ok:
        raise ValueError(label)

def pinned(name, digest):
    data = (HERE / name).read_bytes()
    check(hashlib.sha256(data).hexdigest() == digest, 'Input differs from pin: '+name)
    return data

pinned('segwit_addr.py', CODEC)
import segwit_addr as codec
check(Path(codec.__file__).resolve() == HERE/'segwit_addr.py', 'Unexpected codec')

def sha(b):
    return hashlib.sha256(b).digest()

def tagged(name, data):
    return sha(sha(name)*2+data)

def tree(t, depth=0):
    """Subset for the pinned vectors. Preserve leaf occurrences, including repeats."""
    check(depth <= 128, 'depth')
    if isinstance(t, list):
        check(len(t)==2,'binary tree')
        a,left = tree(t[0],depth+1)
        b,right = tree(t[1],depth+1)
        root = tagged(b'TapBranch',min(a,b)+max(a,b))
        return root, ([(i,h,path+b) for i,h,path in left] +
                      [(i,h,path+a) for i,h,path in right])
    script = bytes.fromhex(t['script'])
    v = t['leafVersion']
    check(v%2==0 and len(script)<253,'outside short fixture subset')
    leaf = tagged(b'TapLeaf',bytes([v,len(script)])+script)
    return leaf,[(t['id'],leaf,bytes([v|1]))]

def construct(g):
    if g.get('internalPubkey') is not None:
        return {'error':'P2MR does not support internal pubkeys'}
    if g.get('scriptTree') is None:
        return {'error':'P2MR requires a script tree with at least one leaf'}
    root,leaves = tree(g['scriptTree'])
    check([i for i,_,_ in leaves]==list(range(len(leaves))), 'leaf id order')
    return {'leafHashes':[h.hex() for _,h,_ in leaves], 'merkleRoot':root.hex(),
            'scriptPubKey':'5220'+root.hex(), 'scriptPathControlBlocks':[c.hex() for _,_,c in leaves],
            'bip350Address':codec.encode_segwit_address('bc',2,list(root))}

def evaluate(case, actual):
    exp = case['expected']
    if 'error' in actual:
        check(actual['error']==exp.get('error'), 'unexpected rejection')
        return 'expected_rejection'
    check('error' not in exp,'expected rejection')
    for key in ('scriptPubKey','scriptPathControlBlocks','bip350Address'):
        check(actual[key]==exp[key], key)
    for key in ('leafHashes','merkleRoot'):
        check(actual[key]==case['intermediary'][key],key)
    check(codec.decode_segwit_address('bc',exp['bip350Address'])==
          (2,list(bytes.fromhex(actual['merkleRoot']))),'address decoding')
    return 'constructed'

def report(inputs):
    rows = {}
    groups = defaultdict(list)
    for name,cases in inputs:
        for case in cases:
            uid = (REV,DIR+name,case['id'])
            check(uid not in rows,'duplicate within source')
            result = evaluate(case, construct(case['given']))
            rows[uid] = dict(revision=REV,path=uid[1],case_id=uid[2],result=result,
                             expected_merkle_root=case['intermediary'].get('merkleRoot'))
            groups[uid[2]].append(case)
    pairs=[]
    for label,group in sorted(groups.items()):
        if len(group)>1:
            pairs.append(dict(case_id=label, occurrences=len(group),
                              different_given=group[0]['given']!=group[1]['given'],
                              different_expected=group[0]['expected']!=group[1]['expected'],
                              different_root=group[0]['intermediary']['merkleRoot']!=group[1]['intermediary']['merkleRoot']))
    return {'scope':'construction only','not_tested':['spending','signature','activation','wallet restore','migration'],
            'total':len(rows),'constructed':sum(x['result']=='constructed' for x in rows.values()),
            'expected_rejection':sum(x['result']=='expected_rejection' for x in rows.values()),
            'bare_id_count':len(groups),'reused_ids':pairs,'cases':[rows[k] for k in sorted(rows)]}

def run():
    return report([(n,json.loads(pinned(n,d))['test_vectors']) for n,d in PINS.items()])

if __name__=='__main__':
    data=run()
    if sys.argv[1:]==['--json']:
        print(json.dumps(data,indent=2,sort_keys=True))
    elif not sys.argv[1:]:
        print({k:v for k,v in data.items() if k not in ('cases','reused_ids')})
        print('Repeated labels across files:',len(data['reused_ids']))
    else:
        sys.exit('Usage: python check.py [--json]')
