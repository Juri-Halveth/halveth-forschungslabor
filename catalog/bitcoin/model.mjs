// SPDX-License-Identifier: MIT
// Case names and expected disposition from the two pinned bitcoin/bips construction files.
export const revision = '79c931ea252c154f3afee2e2ca2c174f329e97cc';
export const paths = ['p2mr_construction.json','p2mr_pqc_construction.json']
  .map(file => 'bip-0360/ref-impl/common/tests/data/'+file);
const shared = ['single_leaf_script_tree','different_version_leaves','simple_lightning_contract',
  'two_leaf_same_version','three_leaf_complex','three_leaf_alternative'];
export const plan = [
  ['misuse_v2_witness_version_with_pubkey_error','null_or_missing_script_tree_error',
   ...shared,'duplicate_leaves','empty_leaf_script'],
  ['missing_leaf_script_tree_error',...shared]
].flatMap((labels,i)=>labels.map(label=>Object.freeze({
  revision, path:paths[i], id:'p2mr_'+label, outcome:label.endsWith('_error')?'reject':'construct'
})));
Object.freeze(plan);
const key = r => JSON.stringify([r.revision,r.path,r.id]);
const expected = new Map(plan.map(r=>[key(r),r]));
const names = new Set(plan.map(r=>r.id));
export function inspect(rows) {
  const unique = new Set(rows.map(r=>r.id));
  const seen = new Set(), duplicate=[], unexpected=[], changed=[];
  for(const row of rows){
    const k=key(row);
    if(seen.has(k)) duplicate.push(row);
    seen.add(k);
    if(!expected.has(k)) unexpected.push(row);
    else if(expected.get(k).outcome!==row.outcome) changed.push(row);
  }
  const missing=plan.filter(r=>!seen.has(key(r)));
  const inventory=!(duplicate.length||missing.length||unexpected.length);
  return {count:rows.length===plan.length, distinct:unique.size,
    labels:unique.size===names.size && [...unique].every(id=>names.has(id)),
    inventory, match:inventory&&!changed.length, missing,duplicate,unexpected,changed};
}
export function simulate(mode,i,j){
  const rows=plan.slice();
  if(!rows[i]||!rows[j]) throw Error('case index');
  switch(mode){
    case 'replace': rows[i]=rows[j];break;
    case 'omit': rows.splice(i,1);break;
    case 'revision': rows[i]={...rows[i],revision:'synthetic-other'};break;
    case 'outcome': rows[i]={...rows[i],outcome:'not_run'};break;
    case 'ok':break;
    default:throw Error('unknown scenario');
  }
  return rows;
}
// Exhaustive enumeration of the fixed 17-case report model. Distinct indices
// imply distinct scoped identities, so any proper subset fails exact inventory.
export function census(){
  const bits=plan.map(r=>1<<[...names].indexOf(r.id));
  const all=(1<<names.size)-1, full=(1<<plan.length)-1;
  let omissions=0, replacements=0, loose=0, exact=0;
  for(let mask=0;mask<full;mask++){
    let present=0;
    for(let i=0;i<bits.length;i++) if(mask & (1<<i)) present|=bits[i];
    if(present===all) omissions++;
  }
  for(let i=0;i<plan.length;i++) for(let j=0;j<plan.length;j++) if(i!==j){
    const a=inspect(simulate('replace',i,j));
    replacements++;
    if(a.count&&a.labels) loose++;
    if(a.match) exact++;
  }
  return {incomplete:full,omissions,replacements,loose,exact};
}
