// SPDX-License-Identifier: MIT
import {plan,inspect} from '../model.mjs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {writeFileSync,mkdtempSync} from 'node:fs';
import {isDeepStrictEqual as equal} from 'node:util';
import assert from 'node:assert/strict';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const output=process.env.HALVETH_CAPTURE_DIR||mkdtempSync('results-');
const save=(name,data)=>writeFileSync(output+'/'+name+'.json', JSON.stringify(data,null,2),{flag:'wx'});
function record(run){
 const rows=JSON.parse(execFileSync(process.env.PYTHON||(process.platform==='win32'?'python':'python3'),['-B','capture.py',run],{encoding:'utf8'}));
 assert.ok(inspect(rows).match && rows.every(r=>r.run===run&&r.session===rows[0].session));
 save('capture-'+run,rows);
 return rows;
}
const X=record('X'), Y=record('Y');
assert.deepEqual(X.map(keyOf),Y.map(keyOf));
function keyOf({revision,path,id}) {return JSON.stringify([revision,path,id]);}
assert.notEqual(X[0].session,Y[0].session);
const labelOK=(rows,run)=>['X','Y'].includes(run)&&rows.every(r=>r.run===run);
const key=keyOf;
const ledger=new Map(X.map(r=>[key(r),r]));
function grade(rows){
 const {inventory,match}=inspect(rows);
 const fixedX=match&&labelOK(rows,'X');
 return {inventory,match,fixedX,equalsCaptureX:fixedX&&rows.every(r=>equal(ledger.get(key(r)),r))};
}
const mixed=X.map((r,i)=>i%2?Y[i]:r);
const labelOnly=mixed.map(r=>({...r,run:'X'}));
const rewritten=labelOnly.map(r=>({...r,session:X[0].session}));
const altered=structuredClone(X);
altered.find(r=>r.outcome==='construct').actual.merkleRoot='changed';
const checks={};
function test(name,rows,expected){
 const verdict=grade(rows);
 assert.deepEqual(Object.values(verdict),expected);
 checks[name]=verdict;
}
const yes=[true,true,true,true],no=[false,false,false,false];
test('original',X,yes);
test('reverse',[...X].reverse(),yes);
test('other',Y,[true,true,false,false]);
test('mixed',mixed,[true,true,false,false]);
test('relabel',labelOnly,[true,true,true,false]);
test('alteredValue',altered,[true,true,true,false]);
test('padded',X.map(r=>({...r,run:' X '})),[true,true,false,false]);
test('skip',X.map((r,i)=>i?r:{...r,outcome:'not_run'}),[true,false,false,false]);
test('duplicate',[...X,X[0]],no);
test('missing',X.slice(1),no);
test('rewriteAllMetadata',rewritten,yes);
assert.deepEqual(rewritten,X);
save('relabeled',labelOnly);save('rewritten',rewritten);
const census={total:0,mixed:0,inventoryMixed:0,uniformMixed:0,uniform:0,fixedX:0};
for(let m=0;m<2**plan.length;m++){
 const rows=X.map((r,i)=>m>>i&1?Y[i]:r);
 const {inventory,match:ok}=inspect(rows);
 const x=ok&&labelOK(rows,'X'), uniform=x||(ok&&labelOK(rows,'Y'));
 census.total++;census.uniform+=Number(uniform);census.fixedX+=Number(x);
 if(m!==0&&m!==2**plan.length-1){
  census.mixed++;census.inventoryMixed+=Number(inventory);census.uniformMixed+=Number(uniform);
 }
}
assert.deepEqual(census,{total:131072,mixed:131070,inventoryMixed:131070,uniformMixed:0,uniform:2,fixedX:1});
save('report',{checks,census,node:process.version,scope:'local consistency only, unauthenticated captures'});
console.table(checks);console.table(census);console.log(output);
