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

import {execFileSync} from 'node:child_process';
import {mkdtempSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
test('Two actual captures, 11 scenarios and exhaustive binary attribution',()=>{
  const dir=mkdtempSync(join(tmpdir(),'halveth-runs-'));
  try {
    execFileSync(process.execPath,['catalog/bitcoin/provenance/run.mjs'],{
      cwd:join(import.meta.dirname,'..'), env:{...process.env,HALVETH_CAPTURE_DIR:dir}
    });
    const read=name=>readFileSync(join(dir,name+'.json'),'utf8');
    assert.equal(read('capture-X'),read('rewritten'));
    assert.notEqual(read('capture-X'),read('relabeled'));
    const r=JSON.parse(read('report'));
    assert.equal(Object.keys(r.checks).length,11);
    assert.deepEqual(r.checks.skip,{inventory:true,match:false,fixedX:false,equalsCaptureX:false});
    for(const name of ['missing','duplicate']){
      assert.deepEqual(r.checks[name],{inventory:false,match:false,fixedX:false,equalsCaptureX:false});
    }
    assert.deepEqual(r.checks.alteredValue,{inventory:true,match:true,fixedX:true,equalsCaptureX:false});
    assert.deepEqual(r.census,{total:131072,mixed:131070,inventoryMixed:131070,uniformMixed:0,uniform:2,fixedX:1});
  } finally {rmSync(dir,{recursive:true,force:true});}
});
test('Bitcoin demo and reproduction guides link to the run provenance discussion',()=>{
  const issue='https://github.com/Juri-Halveth/halveth-forschungslabor/issues/63';
  for(const path of ['view.mjs','README.md','provenance/README.md']){
    const source=readFileSync(new URL('../catalog/bitcoin/'+path,import.meta.url),'utf8');
    assert.ok(source.includes(path==='view.mjs'?`href="${issue}"`:`](${issue})`),path);
  }
});
