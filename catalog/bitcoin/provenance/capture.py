"""One child process per run. Capture computed values before the report editor."""
import json, sys, uuid
import check
label = sys.argv[1]
if label not in ('X','Y'): raise ValueError('run')
session = str(uuid.uuid4())
rows=[]
for name,digest in check.PINS.items():
    for case in json.loads(check.pinned(name,digest))['test_vectors']:
        actual=check.construct(case['given'])
        status=check.evaluate(case,actual)
        rows.append(dict(revision=check.REV,path=check.DIR+name,id=case['id'],
                         outcome={'constructed':'construct','expected_rejection':'reject'}[status],
                         actual=actual,session=session,run=label))
print(json.dumps(rows,sort_keys=True))
