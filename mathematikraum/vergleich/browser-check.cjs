// node browser-check.cjs [path/to/mathematikraum] [screenshot-directory]
// Set CHROMIUM_BIN to an installed Chrome, Chromium, Edge or chrome-headless-shell.
const assert = require("node:assert/strict");
const {spawn} = require("node:child_process");
const {createHash} = require("node:crypto");
const fs = require("node:fs/promises");
const http = require("node:http");
const os = require("node:os");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {once} = require("node:events");
const {setTimeout: delay} = require("node:timers/promises");

const source = path.resolve(process.argv[2] || path.join(__dirname, ".."));
const screenshotDir = process.argv[3] && path.resolve(process.argv[3]);
const chrome = process.env.CHROMIUM_BIN || (process.platform === "win32"
  ? path.join(process.env["ProgramFiles(x86)"], "Microsoft/Edge/Application/msedge.exe") : "google-chrome");
const hash = input => createHash("sha256").update(input).digest("hex");
const fixtureCommit = "a".repeat(40);

function connect(child) {
  const pending = new Map(), requests = [], errors = [];
  let sequence = 0, bytes = Buffer.alloc(0);
  let closed = false;
  const disconnected = err => {
    closed = true;
    for (const entry of pending.values()) entry.reject(err);
    pending.clear();
  };
  child.once("error", disconnected);
  child.once("exit", () => disconnected(Error("Chromium wurde beendet.")));
  child.stdio[4].on("data", chunk => {
    bytes = Buffer.concat([bytes, chunk]);
    let end;
    while ((end = bytes.indexOf(0)) >= 0) {
      const message = JSON.parse(bytes.subarray(0, end).toString("utf8"));
      bytes = bytes.subarray(end + 1);
      if (message.method === "Network.requestWillBeSent") requests.push(message.params.request.url);
      if (message.method === "Runtime.exceptionThrown") errors.push(message.params.exceptionDetails.text);
      const entry = pending.get(message.id);
      if (!entry) continue;
      pending.delete(message.id);
      if (message.error) entry.reject(Error(message.error.message)); else entry.resolve(message.result);
    }
  });
  function call(method, params = {}, sessionId) {
    if (closed) return Promise.reject(Error("Chromium konnte nicht angesprochen werden. CHROMIUM_BIN prüfen."));
    return new Promise((resolve, reject) => {
      const id = ++sequence;
      const timer = setTimeout(() => { pending.delete(id); reject(Error("Zeitüberschreitung: " + method)); }, 15000);
      pending.set(id, {resolve: v => {clearTimeout(timer); resolve(v);}, reject: e => {clearTimeout(timer); reject(e);}});
      child.stdio[3].write(JSON.stringify({id, method, params, sessionId}) + "\0");
    });
  }
  return {call, requests, errors};
}

async function until(fn, label) {
  for (let n = 0; n < 180; n++) {
    if (await fn()) return;
    await delay(50);
  }
  throw Error("Prüfbedingung offen: " + label);
}
async function main() {
  const tmp = await fs.mkdtemp(path.join(os.tmpdir(), "halveth-vergleich-"));
  const site = path.join(tmp, "mathematikraum");
  const publicFiles = new Map();
  const copy = async (target, from) => {
    const bytes = await fs.readFile(from);
    const dest = path.join(site, target);
    await fs.mkdir(path.dirname(dest), {recursive: true});
    await fs.writeFile(dest, bytes);
    publicFiles.set("/mathematikraum/" + target, bytes);
  };
  let server, child;
  try {
    if (screenshotDir) await fs.mkdir(screenshotDir, {recursive: true});
    for (const file of ["index.html", "app.js", "models.js", "style.css"]) await copy("vergleich/" + file, path.join(__dirname, file));
    const syl = [...Buffer.from("syl")].reduce((a,b) => a+b, 0) % 16;
    for (const file of ["catalog/catalog.js", "beweise/set/" + syl.toString(16) + ".js", "beweise/hol/0.js", "beweise/set/labels.js", "beweise/hol/labels.js",
      "archiv/QUELLEN.md", "archiv/ERSTE-FRAGE.md"]) await copy(file, path.join(source, file));
    const release = {repository: "Juri-Halveth/halveth-forschungslabor", sourceCommit: fixtureCommit,
      files: [...publicFiles].map(([key, data]) => ({path: key.slice(1), sha256: hash(data)}))};
    server = http.createServer((request, response) => {
      const name = new URL(request.url, "http://localhost").pathname;
      const bytes = name === "/release.json" ? Buffer.from(JSON.stringify(release)) : publicFiles.get(name);
      const types = {".js":"application/javascript", ".html":"text/html", ".css":"text/css", ".json":"application/json"};
      response.writeHead(bytes ? 200 : 404, {"content-type": types[path.extname(name)] || "text/plain", "cache-control":"no-store"});
      response.end(bytes);
    });
    server.listen(0, "127.0.0.1"); await once(server, "listening");
    const base = "http://127.0.0.1:" + server.address().port;
    const downloads = path.join(tmp, "downloads");
    await fs.mkdir(downloads);
    child = spawn(chrome, ["--headless", "--no-first-run", "--disable-background-networking", "--disable-extensions",
      "--disable-gpu", "--disable-dev-shm-usage", "--remote-debugging-pipe", "--user-data-dir=" + path.join(tmp, "profile"), "about:blank"],
      {windowsHide: true, stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"]});
    const cdp = connect(child);
    const {targetId} = await cdp.call("Target.createTarget", {url:"about:blank"});
    const {sessionId} = await cdp.call("Target.attachToTarget", {targetId, flatten:true});
    const command = (method, params) => cdp.call(method, params, sessionId);
    await command("Page.enable"); await command("Runtime.enable"); await command("Network.enable");
    await cdp.call("Browser.setDownloadBehavior", {behavior:"allow", downloadPath:downloads});
    async function evaluate(expression) {
      const result = await command("Runtime.evaluate", {expression, awaitPromise:true, returnByValue:true});
      if (result.exceptionDetails) throw Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
      return result.result.value;
    }
    const ready = async () => {
      try { await until(() => evaluate("document.querySelector('#download')?.disabled === false"), "Laufbeleg"); }
      catch (error) { throw Error(error.message + " · " + await evaluate("JSON.stringify([location.href,document.querySelector('#catalog-note')?.textContent,document.querySelector('#run-status')?.textContent])") + " · " + cdp.errors.join(", ")); }
    };
    const set = (id, value, event = "change") => evaluate("(()=>{const e=document.getElementById(" + JSON.stringify(id) + ");e.value=" + JSON.stringify(value) + ";e.dispatchEvent(new Event(" + JSON.stringify(event) + ",{bubbles:true}));})()");
    const click = id => evaluate("document.getElementById(" + JSON.stringify(id) + ").click()");
    const text = sel => evaluate("document.querySelector(" + JSON.stringify(sel) + ").textContent");
    async function key(name, number) {
      for (const type of ["keyDown", "keyUp"]) await command("Input.dispatchKeyEvent", {type, key:name, code:name, windowsVirtualKeyCode:number});
    }
    async function shot(name) {
      if (!screenshotDir) return;
      const {data} = await command("Page.captureScreenshot", {format:"png"});
      await fs.writeFile(path.join(screenshotDir, name + ".png"), Buffer.from(data, "base64"));
    }
    const resize = (width, height) => command("Emulation.setDeviceMetricsOverride", {width, height, deviceScaleFactor:1, mobile:false});
    await resize(1280, 900);
    const local = pathToFileURL(path.join(site, "vergleich/index.html")).href;
    await command("Page.navigate", {url:local});
    await ready();
    assert.match(await text("#output"), /Schritt 111/);
    assert.match(await text("#output"), /23 im Schritt 96/);
    assert.match(await text("#side-a .card-name"), /Collatz/);
    assert.match(await text("#side-b .card-name"), /Weg bis eins/);
    assert.match(await text("#side-a"), /Nicht separat erfasst/);
    assert.match(await text("#version"), /Unversionierte Vorschau/);
    assert.equal(await evaluate("document.querySelector('#rights').href.startsWith('file:')"), true);
    assert.ok(await evaluate("document.querySelector('#offline').href.endsWith('/archiv/README.md') && document.querySelector('#connections').href.endsWith('/anbindungen/README.md')"));
    await shot("desktop-karten");
    await key("Tab", 9);
    assert.equal(await evaluate("document.activeElement.className"), "skip");
    await set("a-kind","proof"); await set("a-book","set"); await set("a-proof-label","syl","input");
    await until(() => evaluate("[...document.querySelectorAll('#a-labels option')].some(o=>o.value==='syl')"),"Vorschlagsliste set");
    assert.ok(await evaluate("document.querySelectorAll('#a-labels option').length<=20"));
    await evaluate("document.querySelector('#a-proof-label').focus()"); await key("Enter",13);
    await until(() => evaluate("document.querySelector('#side-a .card-name')?.textContent.includes('syl')"), "set/syl");
    assert.match(await text("#side-a"), /Bewiesen im angegebenen Kalkül/);
    await set("b-kind","proof"); await set("b-book","hol"); await set("b-proof-label","ax7","input");
    await until(() => evaluate("[...document.querySelectorAll('#b-labels option')].some(o=>o.value==='ax7')"),"Vorschlagsliste hol");
    await evaluate("document.querySelector('#side-b .proof-lookup').click()");
    await until(() => evaluate("document.querySelector('#side-b .card-name')?.textContent.includes('ax7')"), "hol/ax7");
    const link = await evaluate("document.querySelector('#pair-link').href");
    assert.equal(new URL(link).searchParams.get("a"),"set/syl"); assert.equal(new URL(link).searchParams.get("b"),"hol/ax7");
    assert.ok(cdp.requests.filter(url => !url.startsWith("file:") && url !== "about:blank").length === 0, "Offline-Modus hat Netzverkehr ausgelöst");
    await resize(375, 812);
    await command("Page.navigate", {url:local+"?a=set%2Fsyl&b=halveth-frageplan&modell=ring-identity-nine"});
    await ready();
    await evaluate("document.querySelector('#resultat').scrollIntoView()");
    await shot("mobil-gegenprobe");
    await command("Page.navigate", {url:base + "/mathematikraum/vergleich/index.html?a=set%2Fsyl&b=halveth-frageplan&modell=ring-identity-nine"});
    await ready();
    assert.match(await text("#output"), /8 von 16/);
    assert.equal(await evaluate("document.documentElement.scrollWidth <= innerWidth"), true);
    assert.equal(await evaluate("document.querySelector('#rights').href.includes('/blob/" + fixtureCommit + "/')"), true);
    assert.ok(await evaluate("document.querySelector('#connections').href.includes('/tree/" + fixtureCommit + "/mathematikraum/anbindungen')"));
    assert.equal(await evaluate("[...document.querySelectorAll('#side-b a')].some(a=>a.href.endsWith('/archiv/ERSTE-FRAGE.md'))"), true);
    await set("a-kind","custom"); await set("a-custom-title","Regel A","input"); await set("a-custom-claim","<script>window.__test=1</script>","input");
    await set("model","affine-pair"); await set("param-a","-1","input"); await set("param-c","15","input");
    assert.equal(await evaluate("document.getElementById('download').disabled"), true);
    await click("bind-affine"); await evaluate("document.getElementById('probe').requestSubmit()"); await ready();
    assert.equal(await evaluate("window.__test"), undefined);
    assert.match(await text("#output"), /auf allen 16/);
    await click("download");
    await until(async () => (await fs.readdir(downloads)).some(f => f.endsWith(".json")), "JSON-Download");
    const receipt = JSON.parse(await fs.readFile(path.join(downloads,(await fs.readdir(downloads)).find(f=>f.endsWith(".json"))),"utf8"));
    assert.equal(receipt.cards.a.title,"Regel A"); assert.equal(receipt.declaredMapping.type,"USER_DECLARED_REPRESENTATION");
    assert.equal(receipt.experimentSha256,hash(JSON.stringify(receipt.experiment)));
    assert.equal(receipt.provenance.releaseCommit,fixtureCommit);
    assert.match(receipt.cards.b.fieldNotes.assumptions,/Nicht separat erfasst/);
    assert.equal(receipt.result.observations.firstDifference,null);
    assert.equal(receipt.result.observations.rows.length,16);
    assert.equal(await evaluate("document.querySelector('#pair-link').hidden"), true);
    release.files.find(f=>f.path.endsWith("models.js")).sha256="0".repeat(64);
    await command("Page.navigate", {url:base + "/mathematikraum/vergleich/index.html?a=halveth-frageplan&b=hol%2Fax7"});
    await ready();
    assert.match(await text("#version"), /Unversionierte Vorschau/);
    assert.match(await text("#side-a"), /GitHub main, ohne Commitbindung/);
    assert.equal(await evaluate("document.querySelector('#side-a a').href.includes('/blob/main/')"), true);
    const contrast = await evaluate(`(() => {
      const lum = c => {
        const v=c.match(/\\d+/g).slice(0,3).map(n=>Number(n)/255).map(n=>n<=.04045?n/12.92:((n+.055)/1.055)**2.4);
        return .2126*v[0]+.7152*v[1]+.0722*v[2];
      };
      return ['body','a','footer','button[type="submit"]'].map(sel=>{
        let e=document.querySelector(sel), fg=lum(getComputedStyle(e).color);
        while(e && getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)')e=e.parentElement;
        const bg=e?lum(getComputedStyle(e).backgroundColor):1;
        return (Math.max(bg,fg)+.05)/(Math.min(bg,fg)+.05);
      });
    })()`);
    assert.ok(contrast.every(v=>v>=4.5), "Textkontrast " + contrast);
    assert.deepEqual(cdp.errors,[]);
    console.log("PASS file: und localhost, 1280/375 px, Tastatur, 2 Beweisbücher, Kartenpaar, Rechte-/Quellenlinks, Modellgrenzen, freie Prototypeingabe, echter JSON-Download, Digest, manipuliertes Testmanifest, gemessene Textkontraste " + contrast.map(x=>x.toFixed(2)).join(", "));
    await cdp.call("Browser.close");
  } finally {
    if (child && child.exitCode === null) {
      const stopped = once(child, "exit").catch(() => {});
      child.kill();
      await Promise.race([stopped, delay(2500)]);
    }
    if (child) for (const stream of child.stdio) stream?.destroy();
    if (server) {server.closeAllConnections(); await new Promise(resolve => server.close(resolve));}
    if (path.dirname(path.resolve(tmp)) === path.resolve(os.tmpdir()) && path.basename(tmp).startsWith("halveth-vergleich-")) {
      await fs.rm(tmp, {recursive:true,force:true,maxRetries:5,retryDelay:200});
    }
  }
}
main().catch(error => {console.error(error.message);process.exitCode=1;});
