// SPDX-License-Identifier: MIT
import {plan,paths,revision,inspect,simulate,census} from './model.mjs';
const $=id=>document.getElementById(id);
let de=(new URLSearchParams(location.search).get('lang')||navigator.language).startsWith('de');
const L=(en,german)=>de?german:en;
const modes=['replace','omit','revision','outcome','ok'];
let mode='replace',i=11,j=2;
function tag(k){return k<10?'A'+(k+1):'B'+(k-9)}
function options(index,exclude=-1){
  return plan.map((r,k)=>k===exclude?'':'<option value="'+k+'" '+(index===k?'selected':'')+'>'+tag(k)+' · '+r.id.slice(5)+'</option>').join('');
}
function draw(){
  document.documentElement.lang=de?'de':'en';
  $('lang').textContent=de?'EN':'DE';
  const base='https://github.com/bitcoin/bips/blob/'+revision+'/';
  const titles=L(['Replace','Remove','Other revision','Not run','Original'],['Ersetzen','Entfernen','Andere Version','Nicht ausgeführt','Original']);
  $('app').innerHTML=`
    <h1>${L('17 results. All tests covered?','17 Ergebnisse. Alles geprüft?')}</h1>
    <p>${L('Two public Bitcoin proposal files share six test names. Simulate a reporting mistake and see which checks notice it. The upstream runner keeps both files separate.','Zwei Testdateien zu einem Bitcoin-Vorschlag teilen sich sechs Fallnamen. Simuliere einen Fehler beim Zusammenführen. Welche Prüfung merkt es? Die Referenz verarbeitet beide Dateien getrennt.')}</p>
    <div class="flex controls">${modes.map((m,k)=>'<button data-mode="'+m+'">'+titles[k]+'</button>').join('')}</div>
    <div class="flex inputs"><label id="target">${L('Planned case','Geplanter Fall')}<select id="a"></select></label>
    <label id="copy">${L('Copy result from','Ergebnis kopieren von')}<select id="b"></select></label></div>
    <article><div class="grid"><div><small>${L('REPORT SLOTS · A / B','BERICHTSPLÄTZE · A / B')}</small><div id="rows"></div>
    <div id="reason" aria-live="polite"></div></div><div id="tests"></div></div></article>
    <div class="flex"><button id="all">${L('Check every combination','Alle Kombinationen prüfen')}</button>
    <button id="save">${L('Export JSON','JSON exportieren')}</button></div>
    <div id="stats" aria-live="polite"></div>
    <article>
    <small>002 / 003 · X + Y</small>
    <h2>${L('Can you tell which run produced the report?','Aus welchem Lauf stammt der Bericht?')}</h2>
    <p>${L('Two runs produce the same values. Follow one row from Y as its labels change. This browser example uses synthetic data.','Zwei Läufe liefern gleiche Werte. Verfolge eine Zeile aus Y, während sich ihre Kennungen ändern. Der Browser simuliert die Daten.')}</p>
    <div class="flex"><button id="step"></button><code id="sample"></code></div>
    <p id="explain" aria-live="polite"></p>
    <a href="https://github.com/Juri-Halveth/halveth-forschungslabor/tree/main/catalog/bitcoin/provenance">${L('Run both processes locally and review all 131,072 assignments','Beide Prozesse lokal starten und 131.072 Zuordnungen prüfen')}</a>
    <p>${L('What evidence outside the report would distinguish a single run from a mix of runs?', 'Welche Belege außerhalb des Berichts würden zeigen, ob die Ergebnisse aus einem oder mehreren Läufen stammen?')}
    <a href="https://github.com/Juri-Halveth/halveth-forschungslabor/issues/63">${L('Share a public or synthetic example in GitHub issue #63', 'Öffentliches oder synthetisches Beispiel in GitHub-Issue #63 teilen')}</a></p>
    </article>
    <article><h2>${L('What does this tell us about Bitcoin?','Was sagt das über Bitcoin?')}</h2>
    <p>${L('BIP 360 proposes a new output format. A wallet team needs separate evidence for constructing an output, spending it and recovering a backup. A complete construction report alone proves none of the later steps.','BIP 360 schlägt ein neues Ausgabeformat vor. Ein Wallet-Team muss das Erstellen eines Ausgangs, das Ausgeben und die Wiederherstellung aus einer Sicherung getrennt prüfen. Ein vollständiger Bericht zum ersten Schritt belegt die weiteren Schritte nicht.')}</p>
    <p>${L('This simulation compares record identities and expected categories only. No transactions, signatures, funds or wallet software are tested. No Bitcoin defect is claimed. BIP 360 was a draft on 24 Dec 2026.','Die Simulation vergleicht nur Datensatzidentitäten und Soll-Kategorien. Sie testet weder Transaktionen noch Signaturen, Guthaben oder Wallet-Software. Es wurde kein Bitcoin-Fehler nachgewiesen. BIP 360 war am 24.12.2026 ein Entwurf.')}</p>
    <small>bitcoin/bips · ${revision.slice(0,12)}</small><footer>
    <a href="${base+paths[0]}">A · 10</a><a href="${base+paths[1]}">B · 7</a>
    <a href="${base}bip-0360.mediawiki">BIP 360</a>
    <a href="https://bip360.org/implementations.html">${L('Reference tests','Referenztests')}</a>
    <a href="https://github.com/Juri-Halveth/halveth-forschungslabor/tree/main/catalog/bitcoin">GitHub · MIT</a>
    </footer></article>`;
  for(const btn of document.querySelectorAll('[data-mode]')) btn.onclick=()=>{mode=btn.dataset.mode;update()};
  let phase=0;
  function showRun(){
    const record=[['Y','02'],['X','02'],['X','01']][phase];
    $('sample').textContent='X / 01 / 42  ↔  '+record.join(' / ')+' / 42';
    $('step').textContent=L(['Set run to X','Set session to 01','Restart'],['Lauf auf X setzen','Sitzung auf 01 setzen','Neu starten'])[phase];
    $('explain').textContent=L([
      'Run and session differ. The value 42 matches.',
      'The run now matches. Session 02 still differs from 01.',
      'All fields match. The row came from Y. The report alone can no longer show that.'
    ],[
      'Lauf und Sitzung unterscheiden sich. Der Wert 42 stimmt überein.',
      'Der Lauf stimmt jetzt überein. Sitzung 02 weicht noch von 01 ab.',
      'Alle Felder stimmen überein. Die Zeile stammt aus Y. Im Bericht allein ist das nicht mehr erkennbar.'
    ])[phase];
  }
  $('step').onclick=()=>{phase=(phase+1)%3;showRun()};
  showRun();
  $('a').onchange=()=>{i=Number($('a').value);if(i===j)j=(i+1)%17;update()};
  $('b').onchange=()=>{j=Number($('b').value);update()};
  $('all').onclick=()=>{
    const s=census();
    $('stats').innerHTML=`<article><h2>${L('Incomplete reports accepted by a simple check','Trotz Lücke von einfacher Prüfung akzeptiert')}</h2>
    <strong class="metric">${s.loose} / ${s.replacements}</strong>
    ${L('One record replaced by another. The count and set of labels still match. File + label catches all replacements at this fixed revision.','Eine Kopie ersetzt einen anderen Fall. Anzahl und Namensmenge stimmen weiterhin. Datei + Name erkennt bei dieser festen Version alle Ersetzungen.')}
    <strong class="metric">${s.omissions} / ${s.incomplete}</strong>
    ${L('Incomplete subsets with every label present. Each of six pairs can keep A, B or both, giving 3⁶ − 1. This is a finite model, not an observed failure rate.','Unvollständige Teilmengen mit allen Namen. Für jedes der sechs Paare bleiben A, B oder beide. Das ergibt 3⁶ − 1. Modellrechnung, keine gemessene Fehlerquote realer Wallets.')}</article>`;
  };
  $('save').onclick=()=>{
    const observed=simulate(mode,i,j);
    const file=new Blob([JSON.stringify({scope:'report simulation only',mode,plan,observed,checks:inspect(observed),census:census()},null,2)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download='halveth-bip360-'+mode+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
  update();
}
function update(){
  const rows=simulate(mode,i,j), v=inspect(rows);
  for(const btn of document.querySelectorAll('[data-mode]')) btn.setAttribute('aria-pressed',String(btn.dataset.mode===mode));
  $('target').hidden=mode==='ok';$('copy').hidden=mode!=='replace';
  $('a').innerHTML=options(i);$('b').innerHTML=options(j,i);
  const cell=k=>{
    const active=k===i&&mode!=='ok';
    const name=active?({replace:tag(j),omit:'—',revision:'V?',outcome:'?'})[mode]:tag(k);
    return '<span class="cell '+(k>=10?'b ':'')+(active?(mode==='omit'?'gone':'bad'):'')+'">'+name+'</span>';
  };
  $('rows').innerHTML=[[0,10],[10,17]].map(([a,b])=>'<div class="row">'+plan.slice(a,b).map((_,k)=>cell(a+k)).join('')+'</div>').join('');
  const why={
    replace:L(tag(j)+' appears twice. Missing: ',tag(j)+' steht zweimal im Bericht. Es fehlt '),
    omit:L('Missing: ','Es fehlt '),revision:L('Different revision for ','Andere Version für '),
    outcome:L('No result for ','Kein Ergebnis für '),ok:L('All 17 planned records match.','Alle 17 geplanten Einträge stimmen überein.')};
  $('reason').innerHTML=why[mode]+(mode==='ok'?'':'<em>'+tag(i)+'</em><br><code>'+plan[i].id+'</code>');
  const labels=[L('Rows','Zeilen')+' · '+rows.length+'/17',L('Names','Namen')+' · '+v.distinct+'/11',L('Revision + file + name','Version + Datei + Name'),L('Inventory + outcomes','Bestand + Ergebnisse')];
  $('tests').innerHTML=[v.count,v.labels,v.inventory,v.match].map((ok,k)=>'<div class="verdict">'+labels[k]+'<strong class="'+(ok?'':'fail')+'">'+(ok?L('MATCH','PASST'):L('CHECK','PRÜFEN'))+'</strong></div>').join('');
}
$('lang').onclick=()=>{de=!de;draw()};
draw();
