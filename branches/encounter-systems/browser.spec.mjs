// SPDX-License-Identifier: MIT
import { test, expect } from "@playwright/test";
import path from "node:path";
import fs from "node:fs/promises";

test('security research creates a declared plan, preserves literal input and downloads its real state',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/security/');await expect(page.locator('.method-card')).toHaveCount(18);
  await page.getByRole('button',{name:'Denkprozess starten',exact:true}).click();
  await expect(page.locator('.task')).toHaveCount(6);
  await page.getByLabel('Was untersuchst du?',{exact:true}).selectOption('runtime');
  await page.getByLabel('Wo beginnt die Arbeit?',{exact:true}).selectOption('PROGRAM');
  await page.getByLabel('Deine konkrete Frage',{exact:false}).fill('<img src=x onerror=alert(1)> is literal input');
  await page.getByRole('button',{name:'Prüfplan berechnen',exact:true}).click();
  await expect(page.locator('#plan-title')).toContainText('Runtime & Fehler');
  await expect(page.locator('.task').first()).toContainText('Noch offen: target, owner, policyUrl, allowedAction');
  await page.getByLabel('Arbeitsstand: Gegenmodell und kleinste Gegenprobe formulieren',{exact:true}).selectOption('DONE');
  await expect(page.locator('.task').nth(2)).toHaveAttribute('data-state','DONE');
  const pending=page.waitForEvent('download');await page.getByRole('button',{name:'JSON herunterladen',exact:true}).click();
  const download=await pending;const doc=JSON.parse(await fs.readFile(await download.path(),'utf8'));
  expect(doc.tasks[2].state).toBe('DONE');expect(doc.tasks[2].evidenceState).toBe('USER_DECLARED_PROGRESS');
  expect(doc.authority.state).toBe('DECLARED_NOT_VERIFIED');expect(doc.authority.externalExecution).toBe('NONE');
  expect(doc.exportReceipt.timeBasis).toBe('CLIENT_WALL_CLOCK_NOT_CALIBRATED');expect(doc.input.question).toContain('<img');
  await expect(page.locator('#plan-output img')).toHaveCount(0);
  await page.getByRole('button',{name:'Plan & Eingaben leeren',exact:true}).click();
  await expect(page.locator('.task')).toHaveCount(0);await expect(page.locator('#question')).toHaveValue('');
  expect(errors).toEqual([]);
});

test('security research countercontrols, search and mobile layout stay usable',async({page},info)=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/security/');await expect(page.locator('.method-card')).toHaveCount(18);
  for(const name of ['01 Feldgrenzen','02 Objektbindung','03 Request-Zustand','04 Chain-Sichten']){
    await page.getByRole('button',{name,exact:true}).click();const before=await page.locator('#fixture-output').innerText();
    await page.getByLabel('Normale Gegenkontrolle',{exact:true}).check();expect(await page.locator('#fixture-output').innerText()).not.toBe(before);
  }
  await page.getByLabel('Methoden durchsuchen',{exact:true}).fill('no-such-method');await expect(page.locator('.method-card')).toHaveCount(0);await expect(page.locator('#no-methods')).toBeVisible();
  await page.getByLabel('Methoden durchsuchen',{exact:true}).fill('');await page.getByRole('button',{name:'Chain & Contracts',exact:true}).click();await expect(page.locator('.method-card')).toHaveCount(4);
  for(const width of [320,390,768,1280]){await page.setViewportSize({width,height:844});expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);}
  // A changed query creates a fresh document; an in-page anchor must still work normally.
  await page.setViewportSize({width:390,height:844});await page.goto('/security/?fresh=1#labor');
  await expect.poll(()=>page.evaluate(()=>scrollY)).toBe(0);
  await page.screenshot({path:info.outputPath('security-mobile-390.png'),fullPage:false});expect(errors).toEqual([]);
});

test("ENDECK uses native controls, preserves source identities and remembers only correct learning answers",async({page},info)=>{
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("/endeck/");
  await expect(page.locator("html")).toHaveAttribute("data-endeck-ready","true");
  await expect(page.locator("iframe")).toHaveCount(0);
  await expect(page.locator("#endeck-flat-count")).toHaveText("1 Bildort");
  await expect(page.locator("#endeck-space-count")).toHaveText("4 Raumorte · 4 IDs");
  await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption("merge");
  for(const [t,n]of [["0",4],["1000",3],["2000",2],["3000",1]]){
    await page.getByLabel("Modellzeit",{exact:true}).fill(t);
    await expect(page.locator("#endeck-space-count")).toHaveText(`${n} ${n===1?"Raumort":"Raumorte"} · 4 IDs`);
  }
  await page.getByRole("button",{name:"Einen Ort",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("0 / 4");
  await page.getByRole("button",{name:"Zwei Orte",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  await page.getByRole("button",{name:"Zwei Orte",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  await page.reload();await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption("history");
  await page.getByLabel("Modellzeit",{exact:true}).fill("1500");
  const flat=await page.locator("#endeck-flat").innerHTML(),straight=await page.locator("#endeck-space").innerHTML();
  await page.getByRole("button",{name:"Bogen",exact:true}).click();
  expect(await page.locator("#endeck-flat").innerHTML()).toBe(flat);
  expect(await page.locator("#endeck-space").innerHTML()).not.toBe(straight);
  await page.getByRole("button",{name:"Eine Aufnahme bei t = 0,5",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("2 / 4");
  await page.screenshot({path:info.outputPath("endeck-desktop.png"),fullPage:true});
  expect(errors).toEqual([]);
});

test("ENDECK mobile controls and labels fit without nested scrolling at four widths",async({page},info)=>{
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto("/endeck/");await expect(page.locator("html")).toHaveAttribute("data-endeck-ready","true");
  for(const width of [320,390,768,1024]){
    await page.setViewportSize({width,height:900});
    for(const mode of ["projection","shrink","merge","history"]){
      await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption(mode);
      for(const time of ["0","1000","2000","3000"]){
        await page.getByLabel("Modellzeit",{exact:true}).fill(time);
        const layout=await page.evaluate(()=>{
          const labelsFit=[...document.querySelectorAll(".chart")].every(svg=>{
            const box=svg.getBoundingClientRect();
            return[...svg.querySelectorAll(".point-label")].every(label=>{
              const b=label.getBoundingClientRect();return b.left>=box.left-1&&b.right<=box.right+1&&b.top>=box.top-1&&b.bottom<=box.bottom+1;
            });
          });
          const controls=[...document.querySelectorAll(".experiment-top button,.experiment-top select")].map(el=>el.getBoundingClientRect());
          return{horizontal:document.documentElement.scrollWidth<=innerWidth,labelsFit,touch:controls.every(b=>b.height>=44),frames:document.querySelectorAll("iframe").length};
        });
        expect(layout).toEqual({horizontal:true,labelsFit:true,touch:true,frames:0});
      }
    }
    await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption("projection");
    await page.screenshot({path:info.outputPath(`endeck-${width}.png`),fullPage:true});
  }
  expect(errors).toEqual([]);
});

test("a corrupt saved score is visible and cannot award progress",async({page})=>{
  await page.addInitScript(()=>{try{localStorage.setItem("halveth.endeck.learning.v1",'{"schema":"endeck.learning.v1","completed":["invented"]}');}catch{}});
  await page.goto("/endeck/");
  await expect(page.locator("#learning-count")).toHaveText("0 / 4");
  await expect(page.locator("#storage-note")).toContainText("nicht übernommen");
  await page.getByRole("button",{name:"Vier Raumorte",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  await page.getByRole("button",{name:"Lernstand zurücksetzen",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("0 / 4");
});

test("animation pauses correctly and reduced motion stops the active run",async({page})=>{
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.goto("/endeck/");
  await page.getByLabel("Modellzeit",{exact:true}).fill("0");
  await page.getByRole("button",{name:"Ablauf zeigen",exact:true}).click();
  await expect.poll(async()=>Number(await page.locator("#experiment").getAttribute("data-progress"))).toBeGreaterThan(0);
  await page.getByRole("button",{name:"Anhalten",exact:true}).click();
  const paused=await page.locator("#experiment").getAttribute("data-progress");
  await page.getByRole("button",{name:"Blick kippen",exact:true}).click();
  await expect(page.locator("#camera-label")).toHaveText("0° · x / y / z");
  expect(await page.locator("#experiment").getAttribute("data-progress")).toBe(paused);
  await page.getByRole("button",{name:"Ablauf zeigen",exact:true}).click();
  await page.emulateMedia({reducedMotion:"reduce"});
  await expect(page.locator("#endeck-play")).toHaveText("Endzustand zeigen");
  await page.getByRole("button",{name:"Endzustand zeigen",exact:true}).click();
  await expect(page.locator("#experiment")).toHaveAttribute("data-progress","1");
  expect(errors).toEqual([]);
});

test("frame-clock skew cannot freeze playback, camera, mode changes or recovery",async({page})=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  const errors=[];page.on("pageerror",error=>errors.push(error.message));
  // A queued frame may be older than a click-time reading. Amplify that
  // real boundary deterministically; the model must never receive t < 0.
  await page.addInitScript(()=>{
    const original=performance.now.bind(performance);
    Object.defineProperty(performance,"now",{value:()=>original()+1000});
  });
  await page.goto("/endeck/");
  for(const mode of ["projection","shrink","merge","history"]){
    await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption(mode);
    const reset=page.getByRole("button",{name:"Zum Anfang",exact:true});
    if(await reset.isEnabled())await reset.click();
    const before=await page.locator("#endeck-space").innerHTML();
    await page.getByRole("button",{name:"Ablauf zeigen",exact:true}).click();
    await expect.poll(async()=>Number(await page.locator("#experiment").getAttribute("data-progress"))).toBeGreaterThan(.025);
    await expect(page.locator("#endeck-playback")).toContainText("Läuft");
    expect(await page.locator("#endeck-space").innerHTML()).not.toBe(before);
    await page.getByRole("button",{name:"Anhalten",exact:true}).click();
    const paused=await page.locator("#experiment").getAttribute("data-progress");
    await page.getByRole("button",{name:"Blick kippen",exact:true}).click();
    await expect(page.locator("#camera-label")).toHaveText("0° · x / y / z");
    expect(await page.locator("#experiment").getAttribute("data-progress")).toBe(paused);
    await page.getByRole("button",{name:"Blick kippen",exact:true}).click();
    await expect(page.locator("#camera-label")).toHaveText("64° · x / y / z");
    await page.getByLabel("Modellzeit",{exact:true}).fill("2950");
    await page.getByRole("button",{name:"Ablauf zeigen",exact:true}).click();
    await expect(page.locator("#experiment")).toHaveAttribute("data-progress","1");
    await expect(page.locator("#endeck-playback")).toContainText("Am Ende");
  }
  expect(errors).toEqual([]);
});

test("one click completes the full visible eight-second trajectory",async({page})=>{
  await page.emulateMedia({reducedMotion:"no-preference"});
  const errors=[];page.on("pageerror",error=>errors.push(error.message));
  await page.goto("/endeck/");
  await page.getByRole("button",{name:"Ablauf zeigen",exact:true}).click();
  await expect.poll(async()=>Number(await page.locator("#experiment").getAttribute("data-progress"))).toBeGreaterThan(.05);
  await expect(page.locator("#experiment")).toHaveAttribute("data-progress","1",{timeout:12000});
  await expect(page.locator("#endeck-flat-count")).toHaveText("1 Bildort");
  await expect(page.locator("#endeck-space-count")).toHaveText("4 Raumorte · 4 IDs");
  await expect(page.locator("#endeck-play")).toHaveText("Ablauf zeigen");
  expect(errors).toEqual([]);
});

test("unavailable browser storage keeps the experiment and temporary learning usable",async({page})=>{
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.addInitScript(()=>Object.defineProperty(window,"localStorage",{get(){throw new DOMException("Synthetic storage denial","SecurityError");}}));
  await page.goto("/endeck/");
  await expect(page.locator("html")).toHaveAttribute("data-endeck-ready","true");
  await expect(page.locator("#storage-note")).toContainText("nicht verfügbar");
  await page.getByRole("button",{name:"Vier Raumorte",exact:true}).click();
  await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  await page.getByLabel("Was möchtest du vergleichen?",{exact:true}).selectOption("merge");
  await expect(page.locator("#learning-count")).toHaveText("1 / 4");
  expect(errors).toEqual([]);
});

test("the repository tunnel exposes every bound source and test route and mobile navigation fits",async({page},info)=>{
  const routeResponse=await page.request.get('/wissen/routes.json');
  expect(routeResponse.ok()).toBe(true);
  const registered=(await routeResponse.json()).entries.length;
  expect(registered).toBeGreaterThan(0);
  await page.goto("/wissen/");await expect(page.locator(".route")).toHaveCount(registered);
  await expect(page.getByRole("link",{name:"Code",exact:true})).toHaveCount(registered);
  await expect(page.getByRole("link",{name:"Tests",exact:true})).toHaveCount(registered);
  await expect(page.locator('.route').filter({hasText:'Quelllinse – vier Adressen getrennt prüfen'})).toHaveCount(1);
  await expect(page.locator('.route').filter({hasText:'1001 Türen'}).getByRole('link',{name:'Ansicht öffnen ↗',exact:true})).toHaveAttribute('href','../branches/1001-doors/');
  await expect(page.locator('.route').filter({hasText:'Sicherheitsprüfungen'}).getByRole('link',{name:'Ansicht öffnen ↗',exact:true})).toHaveAttribute('href','../sicherheitslabor/');
  await expect(page.locator('.route').filter({hasText:'Security Research'}).getByRole('link',{name:'Ansicht öffnen ↗',exact:true})).toHaveAttribute('href','../security/');
  await page.getByRole('button',{name:'Direkt ausprobieren',exact:true}).click();
  await expect(page.locator('.route[data-kind=code]:visible')).toHaveCount(0);
  expect(await page.locator('.route:visible').count()).toBeGreaterThan(0);
  await page.getByLabel('Was möchtest du machen?',{exact:true}).fill('no-such-tool');
  await expect(page.locator('.route:visible')).toHaveCount(0);
  await page.getByRole('button',{name:'Alle Werkzeuge zeigen',exact:true}).click();
  await expect(page.locator('.route:visible')).toHaveCount(registered);
  for(const url of ["/wissen/","/signals.html","/"]){
    await page.goto(url);
    for(const width of [320,390,768,1024]){
      await page.setViewportSize({width,height:900});
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    }
  }
  await page.goto("/wissen/");await page.setViewportSize({width:390,height:900});
  await page.screenshot({path:info.outputPath("learning-tunnel-mobile.png"),fullPage:true});
});

test('fold lab keeps stacking and compression separate when the formal threshold changes',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/faltgrenze/');
  await expect(page.locator('#fold-count')).toHaveText('0');
  await expect(page.locator('#fold-status')).toContainText('Ausgangsblatt');
  await page.getByRole('button',{name:'Weiter →'}).click();
  await expect(page.locator('#fold-count')).toHaveText('1');
  await expect(page.locator('#scene-readout')).toContainText('HALVETH-A4-001');
  await expect(page.locator('#scene-readout')).toContainText('2^1 ideale Lagen');
  await page.getByRole('button',{name:/111 · Gedankenversuch/}).click();
  await expect(page.locator('#fold-status')).toContainText('nur formale Fortsetzung');
  await expect(page.locator('#scene-readout')).toContainText('Reine Formel: keine 3D-Blattgeometrie berechnet');
  await page.getByRole('button',{name:/96 · rₛ/}).click();
  await expect(page.locator('#fold-count')).toHaveText('96');
  await expect(page.locator('#comparison')).toContainText('Radius ≤ rₛ im Rechenmodell');
  await expect(page.locator('#stack-extent')).not.toContainText('7,43');
  await page.getByLabel('Prüffrage').selectOption('regression');
  await expect(page.locator('#reentry')).toContainText('UNKNOWN');
  for(const width of [320,390,768]){
    await page.setViewportSize({width,height:900});
    const layout=await page.evaluate(()=>({viewport:innerWidth,client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,
      unusual:[...document.querySelectorAll('*')].filter(element=>element.getBoundingClientRect().right>document.documentElement.clientWidth+1 || element.getBoundingClientRect().left < -1 || element.scrollWidth>element.clientWidth+1)
        .slice(0,16).map(element=>({tag:element.tagName,id:element.id,className:typeof element.className==='string'?element.className:'',
          left:Math.round(element.getBoundingClientRect().left),right:Math.round(element.getBoundingClientRect().right),width:element.clientWidth,scroll:element.scrollWidth}))}));
    expect(layout.scroll,JSON.stringify({width,...layout})).toBeLessThanOrEqual(layout.viewport);
  }
  expect(errors).toEqual([]);
});

test('security workbench executes counterexamples, rejects invalid input and exports actual local results',async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/sicherheitslabor/');await expect(page.locator('#run-count')).toHaveText('6');
  await expect(page.locator('.advisory')).toHaveCount(10);
  await page.getByLabel('Exakte stabile Version',{exact:true}).fill('24.22');
  await page.getByRole('button',{name:'Vergleichen',exact:true}).click();
  await expect(page.locator('#suite-status')).toContainText('5/6');
  await page.getByLabel('Exakte stabile Version',{exact:true}).fill('24.22.1');
  await page.getByRole('button',{name:'Vergleichen',exact:true}).click();
  await expect(page.locator('#runtime-summary')).toContainText('Patchschwelle erreicht');
  await page.getByRole('button',{name:'Unicode-Gegenprobe',exact:true}).click();
  await expect(page.locator('#identity-summary')).toContainText('127.0.0.1');
  await page.getByLabel('Formatfehler als endgültig behandeln',{exact:true}).uncheck();
  await expect(page.locator('#decoder-summary')).toContainText('2 Datenereignis');
  await page.getByLabel('Subjekt vor Freigabe abgleichen',{exact:true}).uncheck();
  await expect(page.locator('#session-summary')).toContainText('fremdes Subjekt freigegeben');
  await page.getByLabel('Formatfehler als endgültig behandeln',{exact:true}).check();
  await page.getByLabel('Subjekt vor Freigabe abgleichen',{exact:true}).check();
  await expect(page.locator('#decoder-summary')).toContainText('Formatfehler beendet');
  await expect(page.locator('#session-summary')).toContainText('zurückgewiesen');
  await page.getByLabel('Textprobe, maximal 32768 Zeichen',{exact:true}).fill('<img src=x> // documentation: eval(example)');
  await page.getByRole('button',{name:'Text lokal sichten',exact:true}).click();
  await expect(page.locator('#triage img')).toHaveCount(0);
  const downloadPromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'Ergebnisse als JSON speichern',exact:true}).click();
  const download=await downloadPromise;
  const result=JSON.parse(await fs.readFile(await download.path(),'utf8'));
  expect(Object.keys(result.results)).toHaveLength(6);expect(result.networkRequests).toBe(0);
  expect(result.results.triage.verdict).toBe('UNDETERMINED');
  expect(errors).toEqual([]);
});

test('security workbench fits five measured viewport widths and retains six live result areas',async({page},info)=>{
  await page.goto('/sicherheitslabor/');await expect(page.locator('#run-count')).toHaveText('6');
  for(const width of [320,390,768,1024,1440]){
    await page.setViewportSize({width,height:900});
    expect(await page.evaluate(()=>({width:innerWidth,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth,results:document.querySelectorAll('.outcome').length}))).toEqual({width,overflow:false,results:6});
  }
  await page.screenshot({path:info.outputPath('security-workbench-desktop.png'),fullPage:true});
});

test("signal controls change received samples and decoded image", async ({
  page,
}, info) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/signals.html");
  await expect(page.locator("#signal-correct")).toHaveText("64 / 64");
  const sent = await page.locator("#signal-sent-path").getAttribute("d");
  const received = await page
    .locator("#signal-received-path")
    .getAttribute("d");
  await page.locator("#signal-mode").selectOption("inverted");
  await expect(page.locator("#signal-wrong")).toHaveText("64 / 64");
  expect(await page.locator("#signal-received-path").getAttribute("d")).toBe(
    received,
  );
  await page.locator("#signal-mode").selectOption("detuned");
  await expect(page.locator("#signal-unknown")).toHaveText("64 / 64");
  await page.locator("#signal-mode").selectOption("matched");
  await page.locator("#signal-connected").uncheck();
  await expect(page.locator("#signal-unknown")).toHaveText("64 / 64");
  expect(
    await page.locator("#signal-received-path").getAttribute("d"),
  ).not.toBe(received);
  await page.locator("#signal-connected").check();
  await page.locator("#signal-input button").first().click();
  expect(await page.locator("#signal-sent-path").getAttribute("d")).not.toBe(
    sent,
  );
  await expect(page.locator("#signal-correct")).toHaveText("64 / 64");
  await page.locator("#signal-noise").fill("4");
  expect(
    await page.locator("#signal-received-path").getAttribute("d"),
  ).not.toBe(await page.locator("#signal-sent-path").getAttribute("d"));
  await page.locator("#signal-pattern").selectOption("pulse");
  await expect(page.locator("#signal-results-table tr")).toHaveCount(12);
  await page.screenshot({
    path: info.outputPath("signal-desktop.png"),
    fullPage: true,
  });
  for (const width of [390, 320]) {
    await page.setViewportSize({ width, height: 900 });
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
  }
  await page.screenshot({
    path: info.outputPath("signal-mobile.png"),
    fullPage: true,
  });
  expect(errors).toEqual([]);
});
test("the guided example computes a full result with one click and keeps manual controls optional",async({page},info)=>{
  const errors=[];page.on("pageerror",error=>errors.push(error.message));
  await page.goto("/");
  await expect(page.locator("#ew-manual-controls")).not.toHaveAttribute("open","");
  await page.getByRole("button",{name:"Beispiel starten",exact:true}).click();
  await expect(page.locator("#ew-done")).toHaveText("48 / 48");
  await expect(page.locator("#ew-copies")).toHaveText("3 / 3");
  await expect(page.locator("#ew-demo-status")).toContainText("Fertig");
  expect(Number(await page.locator("#ew-contribution").innerText())).toBeGreaterThan(0);
  await page.getByRole("button",{name:"Beispiel neu starten",exact:true}).click();
  await expect(page.locator("#ew-copies")).toHaveText("3 / 3");
  await page.setViewportSize({width:390,height:844});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  await page.screenshot({path:info.outputPath("guided-example-mobile.png"),fullPage:true});
  expect(errors).toEqual([]);
});

test("reduced-motion manual actions remain usable after the solo result", async ({page}) => {
  const errors=[];
  page.on("pageerror",error=>errors.push(error.message));
  await page.goto("/");
  await page.locator("#ew-manual-controls summary").click();
  await page.locator("#ew-visit").click();
  await expect(page.locator("#ew-copies")).toHaveText("3 / 3");
  const before=await page.evaluate(()=>document.getElementById("halveth-encounter-work").__encounter.inspect());
  expect(before.time).toBeGreaterThan(30);
  await page.locator("#ew-write").click();
  await expect.poll(()=>page.evaluate(()=>document.getElementById("halveth-encounter-work").__encounter.inspect().denied)).toBeGreaterThan(before.denied);
  const after=await page.evaluate(()=>document.getElementById("halveth-encounter-work").__encounter.inspect());
  expect(after.denied).toBeGreaterThan(before.denied);
  expect(after.time).toBeGreaterThan(before.time);
  expect(after.time).toBeLessThanOrEqual(90);
  await page.locator("#ew-partner").click();
  expect(errors).toEqual([]);
});

test("commands, timeline, workloads, corruption and repair are connected to model state", async ({
  page,
}, info) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.emulateMedia({reducedMotion:"no-preference"});
  await page.goto("/");
  await page.locator("#ew-manual-controls summary").click();
  await page.waitForFunction(
    () => !!document.getElementById("halveth-encounter-work")?.__encounter,
  );
  const advance = (t) =>
    page.evaluate(
      (t) =>
        document
          .getElementById("halveth-encounter-work")
          .__encounter.advanceTo(t),
      t,
    );
  await advance(3);
  await page.locator("#ew-partner").click();
  await page.locator("#ew-visit").click();
  await advance(6);
  await expect(page.locator("#ew-copies")).toHaveText("3 / 3");
  await expect(page.locator("#result-runs")).toHaveText("12");
  const before = await page.evaluate(() =>
    JSON.stringify(
      document.getElementById("halveth-encounter-work").__encounter.snapshot(),
    ),
  );
  await page.locator("#history").fill("0");
  await expect(page.locator("#ew-partner")).toBeDisabled();
  const after = await page.evaluate(() =>
    JSON.stringify(
      document.getElementById("halveth-encounter-work").__encounter.snapshot(),
    ),
  );
  expect(after).toBe(before);
  await page.locator("#ew-view").click();
  await page.locator("#history-live").click();
  await expect(page.locator("#ew-partner")).toBeEnabled();
  await page.locator("#ew-view").click();
  await page.locator("#ew-write").click();
  await advance(7);
  await expect(page.locator("#ew-event")).toContainText("gestoppt");
  await page.locator("#ew-guard").uncheck();
  await page.locator("#ew-write").click();
  await advance(8);
  await expect(page.locator("#ew-repair")).toBeVisible();
  await page.locator("#ew-repair").click();
  expect(
    await page.evaluate(
      () =>
        document.getElementById("halveth-encounter-work").__encounter.inspect()
          .corrupted,
    ),
  ).toEqual([]);
  await page.screenshot({
    path: info.outputPath("desktop.png"),
    fullPage: true,
  });
  if (process.env.UPDATE_PREVIEW === "1")
    await page
      .locator("#experiment")
      .screenshot({ path: path.join(import.meta.dirname, "preview.png") });
  await page.locator("#ew-task").selectOption("wave");
  await advance(5);
  expect(
    await page.evaluate(
      () =>
        document.getElementById("halveth-encounter-work").__encounter.inspect()
          .task,
    ),
  ).toBe("wave");
  await page.locator("#ew-reset").click();
  await page.waitForFunction(
    () =>
      document.getElementById("halveth-encounter-work").__encounter.inspect()
        .time > 0.2,
  );
  await page.locator("#ew-play").click();
  await page.setViewportSize({ width: 390, height: 900 });
  await page.screenshot({
    path: info.outputPath("mobile.png"),
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  expect(errors).toEqual([]);
  await page.setViewportSize({ width: 320, height: 900 });
  await page.screenshot({
    path: info.outputPath("mobile-320.png"),
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  // Header navigation must reflow when a platform uses wider system glyphs.
  await page.addStyleTag({
    content:
      ".site-header { font-family: monospace } .site-header nav a { font-size: 14px }",
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("network image demo changes pixel evidence without turning 3D illustrations into observations",async({page})=>{
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/netzbild/');
  await expect(page.locator('#measurement')).toContainText('1 vierarmige Muster');
  await expect(page.locator('#candidate-cards')).toBeVisible();
  const a=await page.locator('#pixel-grid').evaluate(element=>[...element.children].map(pixel=>pixel.style.getPropertyValue('--pixel')));
  await page.getByRole('button',{name:'B · Überlagerung'}).click();
  const b=await page.locator('#pixel-grid').evaluate(element=>[...element.children].map(pixel=>pixel.style.getPropertyValue('--pixel')));
  expect(b).toEqual(a);
  await page.locator('#threshold').fill('120');
  await expect(page.locator('#measurement')).toContainText('0 vierarmige Muster');
  await expect(page.locator('#candidate-cards')).toBeHidden();
  await page.getByRole('button',{name:'C · Filamente'}).click();
  await page.locator('#threshold').fill('80');
  await expect(page.locator('#measurement')).toContainText('3 Pixelgruppen');
  await expect(page.locator('#candidate-cards')).toBeHidden();
  for(const width of [320,390,768,1024]){
    await page.setViewportSize({width,height:900});
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  }
  expect(errors).toEqual([]);
});
