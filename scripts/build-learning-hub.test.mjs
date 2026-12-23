// SPDX-License-Identifier: MIT
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import { learningArtifacts, checkLearningArtifacts, safeSourcePath } from "./build-learning-hub.mjs";

const root=path.resolve(import.meta.dirname,"..");
test("every current module has real source and test bindings; generated knowledge stays current",async()=>{
  assert.equal(await checkLearningArtifacts(),3);
  const routes=JSON.parse(await fs.readFile(path.join(root,"catalog/wissen/routes.json"),"utf8"));
  const registry=JSON.parse(await fs.readFile(path.join(root,"catalog/learning-paths.json"),"utf8"));
  assert.equal(routes.entries.length,registry.entries.length);
  assert.equal(routes.entries.find(entry=>entry.id==='1001-doors').demo,'branches/1001-doors/');
  assert.equal(routes.entries.find(entry=>entry.id==='temporal-clock').source,
    'branches/temporal-clock/vector/ClockWindow.cs');
  assert.equal(routes.entries.find(entry=>entry.id==='fold-resolution-lab').demo,'faltgrenze/');
  assert.equal(routes.entries.find(entry=>entry.id==='security-workbench').demo,'sicherheitslabor/');
  const network=routes.entries.find(entry=>entry.id==='network-candidate');
  assert.equal(network.demo,'netzbild/');
  assert.ok(network.files.some(file=>file.path==='branches/network-candidate/adapter.mjs'));
  assert.ok(network.files.some(file=>file.path==='branches/network-candidate/demo.mjs'));
  assert.equal(routes.entries.find(entry=>entry.id==='security-research-hub').demo,'security/');
  assert.equal(routes.entries.find(entry=>entry.id==='aster-source-lens').source,
    'branches/aster-source-lens/src/aster-lens.mjs');
  assert.ok(routes.entries.every(entry=>entry.files.some(file=>file.path===entry.source)&&entry.files.some(file=>entry.tests.includes(file.path))));
});
test("missing test, unbound module and path traversal reject instead of producing a complete tunnel",async(t)=>{
  const temp=await fs.mkdtemp(path.join(os.tmpdir(),"halveth-hub-"));
  t.after(async()=>{
    const real=await fs.realpath(temp), parent=await fs.realpath(os.tmpdir());
    if(path.dirname(real)!==parent||!path.basename(real).startsWith("halveth-hub-"))throw Error("Cleanup boundary");
    await fs.rm(real,{recursive:true,force:true});
  });
  await fs.mkdir(path.join(temp,"catalog"));await fs.mkdir(path.join(temp,"branches/a"),{recursive:true});await fs.mkdir(path.join(temp,"research"));
  const entry={id:"a",title:"Synthetic",description:"Synthetic",source:"branches/a/source.mjs",tests:["branches/a/test.mjs"],docs:"branches/a/README.md",demo:null};
  await fs.writeFile(path.join(temp,"catalog/learning-paths.json"),JSON.stringify({schema:"halveth.learning-paths.v1",entries:[entry]}));
  for(const p of [entry.source,entry.docs])await fs.writeFile(path.join(temp,p),"synthetic");
  await assert.rejects(learningArtifacts(temp),/ENOENT/);
  await fs.writeFile(path.join(temp,entry.tests[0]),"synthetic");
  await fs.mkdir(path.join(temp,"branches/unregistered"));
  await assert.rejects(learningArtifacts(temp),/Unregistered module/);
  for(const p of ["../outside","branches/../secret","C:/private","/private","branches/.hidden/a","branches/a\\b"])
    assert.throws(()=>safeSourcePath(p),/Invalid public source path/);
});

test("Fegefeuer binds its evidence tests, implementation, launcher and example",async()=>{
  const routes=JSON.parse(await fs.readFile(path.join(root,"catalog/wissen/routes.json"),"utf8"));
  const id="fegefeuer-provenance-transducer";
  const entry=routes.entries.find(item=>item.id===id);
  const dir=`branches/${id}/`;
  assert.ok(entry.tests.includes(dir+"test_evidence.py"));
  for(const name of ["evidence.py","evidence.sh","example.json"])
    assert.ok(entry.assets?.includes(dir+name),name);
  const bound=new Set(entry.files.map(file=>file.path));
  for(const file of [...entry.tests,...entry.assets]) assert.ok(bound.has(file),file);
});
