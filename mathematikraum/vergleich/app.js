(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const elem = (name, value, cls) => {
    const node = document.createElement(name);
    if (value !== undefined) node.textContent = value;
    if (cls) node.className = cls;
    return node;
  };
  const model = globalThis.MathCompareModels;
  const catalog = globalThis.MATH_CATALOG;
  const cards = new Map((catalog?.cards || []).map(card => [card.id, card]));
  const books = ["set", "iset", "hol", "nf", "ql"];
  const registered = new Map();
  const labelIndexes = new Map();
  const sides = {};
  const repository = "Juri-Halveth/halveth-forschungslabor";
  const missingCatalogField = "Nicht separat erfasst. Siehe Aussage und Einordnung.";
  const statusSources = {catalog: "Einstufung im Kartenkatalog", proof: "Eintrag im formalen Beweisindex", custom: "Lokale Eigenangabe"};
  const validHash = value => typeof value === "string" && /^[0-9a-f]{64}$/.test(value);
  const snapshotDate = /^\d{4}-\d{2}-\d{2}$/.test(catalog?.snapshotDate || "") ? catalog.snapshotDate : null;
  const publicFile = relative => new URL(relative, location.href);
  const encode = text => new TextEncoder().encode(text);
  const option = (value, label) => new Option(label, value);
  let release = null;
  let lastReceipt = null;
  let revision = 0;
  const invalidRelease = {releaseCommit: null, checkedFiles: []};
  async function sha256(bytes) {
    if (!globalThis.crypto?.subtle) throw Error("SHA-256 benötigt eine lokale Datei, localhost oder HTTPS.");
    const buffer = await crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(buffer), byte => byte.toString(16).padStart(2, "0")).join("");
  }
  async function readRelease() {
    if (!/^https?:$/.test(location.protocol)) return null;
    try {
      const request = await fetch(publicFile("../../release.json"), {
        cache: "no-store", redirect: "error", signal: AbortSignal.timeout(6000)
      });
      if (!request.ok) return null;
      const manifest = await request.json();
      if (manifest.repository !== repository || !/^[0-9a-f]{40}$/.test(manifest.sourceCommit) || !Array.isArray(manifest.files)) return null;
      return manifest;
    } catch { return null; }
  }
  const verified = new Map();
  async function checkFile(manifest, path) {
    if (verified.has(path)) return verified.get(path);
    const record = manifest.files.find(file => file.path === path && validHash(file.sha256));
    if (!record) return null;
    const response = await fetch(publicFile("../../" + path), {
      cache: "no-store", redirect: "error", signal: AbortSignal.timeout(6000)
    });
    if (!response.ok || await sha256(await response.arrayBuffer()) !== record.sha256) return null;
    const checked = {path, sha256: record.sha256};
    verified.set(path, checked);
    return checked;
  }
  async function bindRelease(proofFiles = []) {
    const manifest = await manifestReady;
    if (!manifest) return invalidRelease;
    const paths = [...new Set(["mathematikraum/catalog/catalog.js", "mathematikraum/vergleich/index.html",
      "mathematikraum/vergleich/app.js", "mathematikraum/vergleich/models.js", ...proofFiles])];
    try {
      const checkedFiles = await Promise.all(paths.map(path => checkFile(manifest, path)));
      return checkedFiles.every(Boolean) ? {releaseCommit: manifest.sourceCommit, checkedFiles} : invalidRelease;
    } catch { return invalidRelease; }
  }
  const manifestReady = readRelease();
  const asList = raw => (Array.isArray(raw) ? raw : [raw]).filter(item => typeof item === "string" && item.trim());
  function sourceURL(raw, repoPath) {
    if (typeof raw !== "string" || raw.trim() !== raw || /[\u0000-\u0020\u007f\\]/.test(raw)) return null;
    try {
      if (raw.startsWith("https://")) {
        const url = new URL(raw);
        return url.username || url.password ? null : url.href;
      }
      if (!raw.startsWith("../archiv/") || !/^[a-zA-Z0-9_.\-/]+(?:#[\w.-]+)?$/.test(raw)) return null;
      const rest = raw.slice("../archiv/".length);
      if (rest.split("#")[0].split("/").some(part => !part || part === "." || part === "..")) return null;
      if (location.protocol !== "file:") {
        const path = repoPath || "mathematikraum/archiv/" + rest.split("#")[0];
        if (!/^[\w.\-/]+$/.test(path) || path.split("/").some(part => !part || part === "." || part === "..")) return null;
        return "https://github.com/" + repository + "/blob/" + (release?.releaseCommit || "main") + "/" + path + (new URL(raw, location.href).hash || "");
      }
      return publicFile(raw).href;
    } catch { return null; }
  }
  function sourcesList(raw) {
    const list = elem("ul");
    for (const source of raw || []) {
      const item = elem("li");
      const name = typeof source === "string" ? source : source.label || source.url;
      const target = typeof source === "string" ? sourceURL(source) : sourceURL(source.url, source.repoPath);
      if (target) {
        const fallback = typeof source !== "string" && source.url?.startsWith("../archiv/") && location.protocol !== "file:" && !release?.releaseCommit;
        const link = elem("a", (name || "Quelle öffnen") + (fallback ? " (GitHub main, ohne Commitbindung)" : ""));
        link.href = target;
        item.append(link);
      } else item.textContent = name || "Quelle ohne Bezeichnung";
      list.append(item);
    }
    return list.childElementCount ? list : document.createTextNode("Keine Quelle angegeben.");
  }
  function footerLinks() {
    $("rights").href = sourceURL("../archiv/QUELLEN.md");
    for (const [id, folder] of [["offline", "archiv"], ["connections", "anbindungen"]]) {
      $(id).href = location.protocol === "file:" ? publicFile("../" + folder + "/README.md").href :
        "https://github.com/" + repository + "/tree/" + (release?.releaseCommit || "main") + "/mathematikraum/" + folder;
    }
  }
  function valueList(values) {
    const lines = asList(values);
    if (lines.length < 2) return document.createTextNode(lines[0] || "Keine Angabe.");
    const list = elem("ul");
    lines.forEach(line => list.append(elem("li", line)));
    return list;
  }
  function field(parent, id, label, node) {
    const text = elem("label", label);
    text.htmlFor = id;
    node.id = id;
    parent.append(text, node);
    return node;
  }
  function showCard(side, card) {
    side.display.replaceChildren();
    if (!card) return;
    const info = elem("dl");
    const pair = (key, node) => {
      const dd = elem("dd");
      dd.append(node);
      info.append(elem("dt", key), dd);
    };
    pair("Status", valueList(side.kind.value === "proof" ? "Bewiesen im angegebenen Kalkül" : card.status));
    pair("Herkunft der Einstufung", valueList(statusSources[side.kind.value]));
    const catalogFallback = side.kind.value === "catalog" ? missingCatalogField : undefined;
    pair("Voraussetzungen", valueList(asList(card.assumptions).length ? card.assumptions : catalogFallback));
    pair("Quellen", sourcesList(card.sources));
    pair("Geltungsgrenzen", valueList(asList(card.limits).length ? card.limits : catalogFallback));
    if (card.assessment) pair("Einordnung", valueList(card.assessment));
    if (card.check) pair("Prüfansatz", valueList(card.check));
    side.display.append(elem("h4", card.title, "card-name"), elem("p", card.claim, "claim"), info);
  }
  function changed() {
    revision++;
    lastReceipt = null;
    $("download").disabled = true;
    $("output").replaceChildren();
    $("run-status").textContent = "Für diese Auswahl kannst du einen neuen Laufbeleg berechnen.";
    updatePairLink();
  }
  function updatePairLink() {
    if (!sides.a || !sides.b) return;
    const link = $("pair-link");
    const available = [sides.a, sides.b].every(s => s.kind.value !== "custom" && s.card);
    link.hidden = !available;
    if (!available) { link.removeAttribute("href"); return; }
    const url = publicFile("./index.html");
    for (const key of ["a", "b"]) url.searchParams.set(key, sides[key].card.id);
    link.href = url.href;
  }
  const bucket = label => (encode(label).reduce((sum, byte) => sum + byte, 0) % 16).toString(16);
  function getLabels(book) {
    if (!books.includes(book)) return Promise.resolve([]);
    if (!labelIndexes.has(book)) {
      labelIndexes.set(book, new Promise(resolve => {
        const script = document.createElement("script");
        script.src = publicFile("../beweise/" + book + "/labels.js").href;
        script.onload = () => resolve(globalThis.MATH_LABELS?.[book] || []);
        script.onerror = () => resolve([]);
        document.head.append(script);
      }));
    }
    return labelIndexes.get(book);
  }
  function getBucket(book, hex) {
    const key = book + "/" + hex;
    if (!registered.has(key)) {
      const loading = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = publicFile("../beweise/" + book + "/" + hex + ".js").href;
        script.onload = () => {
          const record = globalThis.MATH_PROOFS?.[key];
          if (record && typeof record === "object") resolve(record);
          else reject(Error("Die Beweisdatei enthält das gewählte Register nicht."));
        };
        script.onerror = () => reject(Error("Die lokale Beweisdatei ist nicht verfügbar."));
        document.head.append(script);
      });
      registered.set(key, loading);
      loading.catch(() => registered.delete(key));
    }
    return registered.get(key);
  }
  async function loadProof(side) {
    const label = side.proofLabel.value;
    const book = side.book.value;
    const seq = ++side.seq;
    side.card = null;
    side.proofFile = null;
    showCard(side, null);
    changed();
    if (!books.includes(book) || !/^[A-Za-z0-9._-]{1,128}$/.test(label)) {
      side.message.textContent = "Gib ein exaktes Metamath-Label mit Buchstaben, Ziffern, Bindestrich, Punkt oder Unterstrich ein.";
      return;
    }
    side.message.textContent = "Beweisregister wird gelesen …";
    const hex = bucket(label);
    try {
      const entries = await getBucket(book, hex);
      if (seq !== side.seq) return;
      const card = Object.hasOwn(entries, label) && entries[label];
      if (!card || card.id !== book + "/" + label) throw Error("Dieses Label steht nicht im gewählten Buch.");
      side.card = card;
      side.proofFile = "mathematikraum/beweise/" + book + "/" + hex + ".js";
      side.message.textContent = card.id;
      showCard(side, card);
      updatePairLink();
    } catch (error) {
      if (seq === side.seq) side.message.textContent = error.message;
    }
  }
  function createSide(key, id, position) {
    const root = $("side-" + key);
    root.append(elem("h3", "Seite " + key.toUpperCase(), "side-heading"));
    const kind = field(root, key + "-kind", "Material", elem("select"));
    kind.add(option("catalog", "Katalogkarte"));
    kind.add(option("proof", "Formaler Beweis aus einem Buch"));
    kind.add(option("custom", "Eigener lokaler Prototyp"));
    const picker = elem("div"), proof = elem("div"), custom = elem("div"), display = elem("div");
    root.append(picker, proof, custom, display);
    const select = field(picker, key + "-catalog", "Katalogkarte", elem("select"));
    for (const card of cards.values()) select.add(option(card.id, card.title));
    const exampleId = key === "a" ? "collatz" : "labor-collatz";
    const fallback = cards.has(exampleId) ? exampleId : [...cards.keys()][Math.min(position, cards.size - 1)];
    if (cards.has(id)) select.value = id;
    else if (fallback) select.value = fallback;
    const book = field(proof, key + "-book", "Beweisbuch", elem("select"));
    for (const name of books) book.add(option(name, name));
    const proofLabel = field(proof, key + "-proof-label", "Exaktes Beweislabel", elem("input"));
    proofLabel.maxLength = 128;
    proofLabel.placeholder = "z. B. syl im Buch set";
    const suggestions = elem("datalist");
    suggestions.id = key + "-labels";
    proofLabel.setAttribute("list", suggestions.id);
    proof.append(suggestions);
    const suggestionHint = elem("p", "Tippe einen Teil der Kennung. Bis zu 20 passende Labels erscheinen zur Auswahl.", "hint");
    suggestionHint.id = key + "-label-hint";
    proofLabel.setAttribute("aria-describedby", suggestionHint.id);
    proof.append(suggestionHint);
    const load = elem("button", "Beweis laden", "proof-lookup");
    load.type = "button";
    const message = elem("p", "", "proof-note muted");
    message.setAttribute("role", "status");
    proof.append(load, message);
    custom.append(elem("p", "Die Eingaben bleiben bis zum Schließen oder Neuladen in dieser Seite. Der JSON-Export enthält den eingegebenen Text.", "hint"));
    const fields = {};
    for (const [k, label, multiline] of [["title", "Titel", false], ["claim", "Aussage oder Vorhersage", true],
      ["assumptions", "Voraussetzungen (eine pro Zeile)", true], ["sources", "Quellen oder Herkunft (eine pro Zeile)", true],
      ["limits", "Geltungsgrenzen (eine pro Zeile)", true]]) {
      const input = elem(multiline ? "textarea" : "input");
      if (multiline) input.rows = 2;
      input.maxLength = multiline ? 6000 : 160;
      fields[k] = field(custom, key + "-custom-" + k, label, input);
    }
    const side = {kind, select, book, proofLabel, message, fields, display, card: null, proofFile: null, seq: 0};
    sides[key] = side;
    async function suggest() {
      const selectedBook = book.value, typed = proofLabel.value;
      suggestions.replaceChildren();
      const labels = await getLabels(selectedBook);
      if (kind.value !== "proof" || book.value !== selectedBook || proofLabel.value !== typed) return;
      const hits = [];
      for (const prefix of [true, false]) {
        for (const label of labels) {
          if (hits.length === 20) break;
          if (prefix ? label.startsWith(typed) : label.includes(typed) && !label.startsWith(typed)) hits.push(label);
        }
        if (hits.length === 20 || !typed) break;
      }
      hits.forEach(label => suggestions.append(option(label, label)));
      suggestionHint.textContent = labels.length ? "Bis zu 20 passende Labels. Präfixtreffer stehen zuerst." :
        "Ohne Vorschlagsliste kannst du ein exaktes Label direkt laden.";
    }
    function selectKind() {
      side.seq++;
      side.proofFile = null;
      picker.hidden = kind.value !== "catalog";
      proof.hidden = kind.value !== "proof";
      custom.hidden = kind.value !== "custom";
      side.card = kind.value === "catalog" ? cards.get(select.value) : null;
      message.textContent = "";
      if (kind.value === "proof") suggest();
      showCard(side, side.card);
      changed();
    }
    function forgetProof() {
      side.seq++;
      side.card = null; side.proofFile = null;
      message.textContent = "Über „Beweis laden“ holst du den gewählten Eintrag.";
      suggest();
      showCard(side, null); changed();
    }
    kind.addEventListener("change", selectKind);
    select.addEventListener("change", selectKind);
    load.addEventListener("click", () => loadProof(side));
    proofLabel.addEventListener("keydown", event => { if (event.key === "Enter") { event.preventDefault(); loadProof(side); } });
    book.addEventListener("change", forgetProof);
    proofLabel.addEventListener("input", forgetProof);
    custom.addEventListener("input", changed);
    let initialProof = false;
    if (id && !cards.has(id) && id.includes("/")) {
      const [wantedBook, label, ...rest] = id.split("/");
      if (books.includes(wantedBook) && label && !rest.length) {
        kind.value = "proof"; book.value = wantedBook; proofLabel.value = label; initialProof = true;
      }
    }
    if (id && !cards.has(id) && !initialProof) {
      $("catalog-note").append(document.createTextNode(" Die angefragte Kennung für Seite " + key.toUpperCase() + " fehlt. Angezeigt wird die Standardauswahl."));
    }
    selectKind();
    return initialProof ? loadProof(side) : Promise.resolve();
  }
  function snapshot(key) {
    const side = sides[key];
    if (side.kind.value === "custom") {
      const read = k => side.fields[k].value.trim();
      for (const k of ["title", "claim"]) if (!read(k)) {
        side.fields[k].focus();
        throw Error("Seite " + key.toUpperCase() + " benötigt einen Titel und eine Aussage.");
      }
      const lines = k => read(k).split(/\r?\n/).map(x => x.trim()).filter(Boolean);
      return {id: "local:" + key, kind: "local-prototype", title: read("title"), claim: read("claim"),
        assumptions: lines("assumptions"), sources: lines("sources").map(label => ({label})),
        limits: lines("limits"), status: "Eigenangabe", statusSource: statusSources.custom};
    }
    if (!side.card) throw Error("Wähle oder lade zuerst einen Eintrag auf Seite " + key.toUpperCase() + ".");
    const fieldNotes = {};
    if (side.kind.value === "catalog") {
      for (const key of ["assumptions", "limits"]) if (!asList(side.card[key]).length) fieldNotes[key] = missingCatalogField;
    }
    return {...side.card, kind: side.kind.value === "proof" ? "formal-entry" : "catalog-card",
      statusSource: statusSources[side.kind.value], fieldNotes};
  }
  function setParameters() {
    const spec = model.specs[$("model").value];
    $("rule").textContent = spec.rule; $("question").textContent = spec.question;
    const inputs = $("parameters");
    inputs.replaceChildren();
    $("bind-affine").checked = false;
    $("affine-binding").hidden = $("model").value !== "affine-pair";
    for (const [key, label, min, max, initial] of spec.inputs) {
      const wrapper = elem("div");
      const control = field(wrapper, "param-" + key, label, elem("input"));
      control.type = "number"; control.min = min; control.max = max; control.step = 1;
      control.required = true; control.value = initial;
      const hint = elem("span", min.toLocaleString("de-DE") + " bis " + max.toLocaleString("de-DE"), "hint");
      hint.id = "range-" + key; control.setAttribute("aria-describedby", hint.id);
      wrapper.append(hint); inputs.append(wrapper);
    }
    changed();
  }
  function table(headers, rows, title) {
    const details = elem("details");
    details.append(elem("summary", title));
    const scroll = elem("div", undefined, "table-wrap");
    scroll.tabIndex = 0; scroll.setAttribute("role", "region"); scroll.setAttribute("aria-label", title);
    const table = elem("table"), head = elem("thead"), cols = elem("tr");
    headers.forEach(v => { const th = elem("th", v); th.scope = "col"; cols.append(th); });
    head.append(cols);
    const body = elem("tbody");
    for (const row of rows) {
      const tr = elem("tr");
      row.forEach(value => tr.append(elem("td", value)));
      body.append(tr);
    }
    table.append(head, body); scroll.append(table); details.append(scroll);
    return details;
  }
  function showResult(receipt) {
    const out = $("output");
    out.replaceChildren();
    const {observations: obs, scope, modelId, parameters} = receipt.result;
    if (receipt.declaredMapping) {
      out.append(elem("p", "Manuelle Zuordnung: " + receipt.cards.a.title + " verwendet Regel 1 und " + receipt.cards.b.title + " Regel 2."));
    }
    if (modelId === "collatz-prefix") {
      const reached = receipt.result.outcome === "REACHED_ONE";
      out.append(elem("p", reached ? "Die Bahn erreicht 1 im Schritt " + obs.stepsTaken + "." :
        "Schrittbudget ausgeschöpft. Letzter Wert: " + obs.trajectory.at(-1) + ".", "summary"),
        elem("p", (obs.firstBelowStart ? "Erster Wert unter dem Startwert: " + obs.firstBelowStart.value + " im Schritt " + obs.firstBelowStart.step + "." :
          "Im berechneten Abschnitt liegt kein Wert unter dem Startwert.") + " Höchster beobachteter Wert: " + obs.peak + "."),
        table(["Schritt", "Wert"], obs.trajectory.map((x, i) => [i, x]), "Vollständige Bahn mit " + obs.trajectory.length + " Werten"));
    } else {
      const diff = obs.firstDifference;
      out.append(elem("p", diff ? obs.different + " von " + obs.checked + " Restklassen unterscheiden die Regeln." :
        "Beide Regeln stimmen auf allen " + obs.checked + " Restklassen überein.", "summary"),
        elem("p", diff ? "Die erste Abweichung liegt bei x = " + diff.x + ". Regel 1 gibt " + diff.left + ", Regel 2 gibt " + diff.right + " (mod " + parameters.modulus + ")." :
          "Für den gewählten Modulus ergibt jede Eingabe denselben Ausgabewert in beiden Regeln."));
      const strip = elem("div", undefined, "dotstrip");
      strip.setAttribute("aria-hidden", "true");
      obs.rows.forEach(row => strip.append(elem("span", "", row.left === row.right ? "" : "diff")));
      out.append(strip, elem("p", "Restklassen ab 0 von links nach rechts. Grün: gleicher Wert. Schraffiert: Abweichung.", "hint"),
        table(["x", "Regel 1", "Regel 2", "Vergleich"], obs.rows.map(r => [r.x, r.left, r.right, r.left === r.right ? "gleich" : "verschieden"]), "Alle " + obs.checked + " Eingaben anzeigen"));
    }
    out.append(elem("p", "Reichweite des Laufs: " + scope));
    const details = elem("details");
    details.append(elem("summary", "Rechenvertrag und Herkunft"), elem("p", "Vor dem Lauf gebunden: Modellkennung, Version, Parameter, Regel, Prüffrage und Geltungsbereich."),
      elem("p", "Modell " + modelId + " · Version " + model.version, "digest"),
      elem("p", "SHA-256 des Rechenvertrags: " + receipt.experimentSha256, "digest"),
      elem("p", receipt.provenance.releaseCommit ? "Release-Commit: " + receipt.provenance.releaseCommit : "Unversionierte Vorschau · Release-Commit offen.", "digest"),
      elem("p", "Die Release-Zuordnung vergleicht neu abgerufene Dateien mit dem Manifest desselben Servers. Sie liefert keine unabhängige Herkunftsbestätigung."),
      elem("p", "Katalog-SHA-256 (Quelldaten): " + (receipt.provenance.catalogueSha256 || "ohne Angabe"), "digest"));
    out.append(details);
  }
  async function execute() {
    const seq = ++revision;
    lastReceipt = null; $("download").disabled = true; $("output").replaceChildren();
    $("run-status").textContent = "Rechenvertrag wird gebunden …";
    try {
      const context = {a: snapshot("a"), b: snapshot("b")};
      const modelId = $("model").value;
      const params = {};
      for (const [key] of model.specs[modelId].inputs) params[key] = $("param-" + key).valueAsNumber;
      const experiment = model.prepare(modelId, params);
      const declaredMapping = modelId === "affine-pair" && $("bind-affine").checked ? {
        type: "USER_DECLARED_REPRESENTATION",
        domain: "Integer residue classes modulo " + params.modulus,
        a: {cardId: context.a.id, factor: params.a, offset: params.b},
        b: {cardId: context.b.id, factor: params.c, offset: params.d}
      } : null;
      const experimentSha256 = await sha256(encode(JSON.stringify(experiment)));
      const result = model.run(modelId, params);
      const provenance = await bindRelease([sides.a.proofFile, sides.b.proofFile].filter(Boolean));
      if (seq !== revision) return;
      release = provenance;
      footerLinks();
      for (const side of Object.values(sides)) if (side.card) showCard(side, side.card);
      const catalogueSha256 = validHash(catalog?.catalogueSha256) ? catalog.catalogueSha256 : null;
      lastReceipt = {schema: "halveth.math-comparison.v1", recordedAt: new Date().toISOString(),
        provenance: {...provenance, catalogueSha256, snapshotDate}, cards: context, declaredMapping, experiment, experimentSha256,
        digestEncoding: "SHA-256 of UTF-8 JSON.stringify(experiment), without whitespace or trailing newline",
        attribution: "Die ausgewählten Karten sind Lesekontext. Der Lauf prüft ausschließlich den gebundenen Rechenvertrag.",
        result};
      $("run-status").textContent = "Berechnet · " + model.specs[modelId].title;
      $("version").textContent = "Modell " + model.version + " · " + (provenance.releaseCommit ? "Commit " + provenance.releaseCommit.slice(0, 12) : "Unversionierte Vorschau");
      showResult(lastReceipt); $("download").disabled = false;
    } catch (error) { if (seq === revision) $("run-status").textContent = error.message; }
  }
  $("download").addEventListener("click", () => {
    if (!lastReceipt) return;
    const blob = new Blob([JSON.stringify(lastReceipt, null, 2) + "\n"], {type: "application/json"});
    const anchor = elem("a");
    const url = URL.createObjectURL(blob);
    anchor.href = url; anchor.download = "laufbeleg-" + lastReceipt.experiment.modelId + "-" + lastReceipt.experimentSha256.slice(0, 12) + ".json";
    document.body.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });
  for (const [id, spec] of Object.entries(model.specs)) $("model").add(option(id, spec.title));
  $("model").addEventListener("change", setParameters);
  $("parameters").addEventListener("input", changed);
  $("bind-affine").addEventListener("change", changed);
  $("probe").addEventListener("submit", event => { event.preventDefault(); execute(); });
  $("catalog-note").textContent = cards.size ? cards.size + " Karten im Katalog. Je Seite kannst du auch ein Beweislabel oder eigene Angaben wählen." :
    "Der Kartenkatalog ist nicht verfügbar. Beweislabel und eigene Angaben bleiben wählbar.";
  if (snapshotDate) $("catalog-note").append(" Katalogstichtag: " + snapshotDate.split("-").reverse().join(".") + ".");
  $("version").textContent = "Modell " + model.version;
  if (/^https?:$/.test(location.protocol)) $("brand").href = publicFile("../../").href;
  footerLinks();
  const query = new URLSearchParams(location.search);
  const a = createSide("a", query.get("a"), 0);
  const b = createSide("b", query.get("b"), 1);
  if (Object.hasOwn(model.specs, query.get("modell"))) $("model").value = query.get("modell");
  else if (sides.a.card?.id === "collatz" && sides.b.card?.id === "labor-collatz") $("model").value = "collatz-prefix";
  setParameters();
  const initialRevision = revision;
  Promise.all([a, b]).then(() => { if (revision === initialRevision && sides.a.card && sides.b.card) execute(); });
})();
