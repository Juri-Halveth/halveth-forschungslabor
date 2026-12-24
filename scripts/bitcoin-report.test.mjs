// SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import {plan,census,inspect,simulate,paths} from '../catalog/bitcoin/model.mjs';
import {publicFiles} from './build-encounter-site.mjs';
test('17 planned construction cases include three expected rejections',()=>{
  assert.equal(plan.length,17);
  assert.deepEqual(paths.map(p=>plan.filter(r=>r.path===p).length),[10,7]);
  assert.equal(plan.filter(r=>r.outcome==='reject').length,3);
  assert.ok(inspect([...plan].reverse()).match);
  assert.equal(inspect(plan).distinct,11);
  assert.equal(inspect([]).match,false);
});
test('all substitutions and all incomplete subsets',()=>{
  assert.deepEqual(census(),{incomplete:131071,omissions:728,replacements:272,loose:192,exact:0});
  assert.equal(plan.filter((_,i)=>inspect(simulate('omit',i,0)).labels).length,12);
});
test('same labels and row count can hide different suites',()=>{
  const a=inspect(simulate('replace',11,2));
  assert.ok(a.count&&a.labels&&!a.match);
  assert.equal(a.missing[0],plan[11]);
  assert.equal(a.duplicate[0],plan[2]);
  assert.equal(plan[2].id,plan[11].id);
});
test('revision and outcome are separate',()=>{
  for(const [i,row] of plan.entries()){
    const a=inspect(simulate('revision',i,0)), b=inspect(simulate('outcome',i,0));
    assert.ok(!a.inventory&&a.unexpected.length===1);
    assert.ok(b.inventory&&!b.match&&b.changed.length===1);
    assert.ok(!inspect([...plan,row]).match);
  }
});
test('Pages includes just four demo files',()=>{
  assert.deepEqual(publicFiles.filter(x=>x.path.startsWith('bitcoin/')).map(x=>x.path.split('/')[1]).sort(),
    ['index.html','model.mjs','style.css','view.mjs']);
});
