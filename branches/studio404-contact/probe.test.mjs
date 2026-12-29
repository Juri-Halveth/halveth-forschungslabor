import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const probe=new URL('./probe.mjs',import.meta.url);
test('contact countercheck accepts contact and rejects inconsistent independent geometry',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'studio404-ci-'));
 const input=path.join(dir,'sample.json');
 try{
  const run=()=>spawnSync(process.execPath,[fileURLToPath(probe),input],{encoding:'utf8',timeout:5000});
  fs.writeFileSync(input,JSON.stringify([{clothYmm:0,topYmm:0,reportedGapMm:0}]));assert.equal(run().status,0);
  fs.writeFileSync(input,JSON.stringify([{clothYmm:0,topYmm:20,reportedGapMm:0}]));assert.equal(run().status,1);
 }finally{fs.unlinkSync(input);fs.rmdirSync(dir)}
});
