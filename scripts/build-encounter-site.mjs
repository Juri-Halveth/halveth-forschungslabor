// SPDX-License-Identifier: MIT
import fs from "node:fs/promises";
import path from "node:path";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";
import { execFileSync } from "node:child_process";

export const moduleFiles = Object.freeze([
  "index.html",
  "style.css",
  "view.mjs",
  "dashboard.mjs",
  "model.mjs",
  "geometry.mjs",
  "results-data.mjs",
  "results.json",
  "RESEARCH_PLAN.json",
  "KNOWLEDGE.json",
  "SOURCE.json",
  "SOURCES.md",
  "README.md",
  "preview.png",
  "signals.html",
  "signal.css",
  "signal-view.mjs",
  "signal-model.mjs",
  "signal-results.json",
  "signal-results-data.mjs",
  "SIGNAL_PLAN.json",
  "SIGNAL_RESEARCH.md",
]);
export const licenseFiles = Object.freeze([
  "LICENSE",
  "LICENSES.md",
  "LICENSE-DATA.md",
  "LICENSE-CONTENT.md",
  "RIGHTS-RESERVATION.md",
]);

// Source and public addresses are explicit; adjacent files never enter Pages.
export const publicFiles = Object.freeze([
  { path: "strom/index.html", sourcePath: "research/strom/index.html" },
  ...["index.html", "style.css", "model.mjs", "view.mjs"].map(name => ({
    path: "bitcoin/" + name, sourcePath: "catalog/bitcoin/" + name,
  })),
  ...["vergleich/index.html", "vergleich/style.css", "vergleich/models.js", "vergleich/app.js",
    "catalog/catalog.js", ...["hol", "iset", "nf", "ql", "set"].flatMap(book =>
      [`beweise/${book}/labels.js`, ...Array.from({length: 16}, (_, n) => `beweise/${book}/${n.toString(16)}.js`)])].map(name => ({
    path: "mathematikraum/" + name, sourcePath: "mathematikraum/" + name,
    ...(name.startsWith("catalog/") || name.startsWith("beweise/") ? {generatorPath: "mathematikraum/build_web.py"} : {}),
  })),
  ...moduleFiles.map((name) => ({ path: name, sourcePath: "branches/encounter-systems/" + name })),
  ...[
    "index.html", "style.css", "app.mjs", "model.mjs", "http-status-data.mjs",
    "number-research-view.mjs", "number-research.mjs",
    "powers-square-view.mjs", "powers-square.mjs",
    "role-journey-view.mjs", "role-journey.mjs",
    "registry.json", "relations.json", "README.md", "FORWARD_PORT.md",
    "NUMBER_RESEARCH.md",
    "NUMBER_RESEARCH_RECEIPT.json", "ROLE_JOURNEY_RESEARCH.md",
    "ROLE_JOURNEY_RECEIPT.json", "POWERS_SQUARE_RESEARCH.md",
    "SOURCE_RECEIPT.json", "http-status-codes-source.csv",
  ].map((name) => ({ path: "branches/1001-doors/" + name, sourcePath: "branches/1001-doors/" + name })),
  { path: "scripts/plain-json.mjs", sourcePath: "scripts/plain-json.mjs" },
  { path: "assets/netz-starship-hero.svg", sourcePath: "assets/netz-starship-hero.svg" },
  ...licenseFiles.map((name) => ({ path: name, sourcePath: name })),
  ...["index.html", "fragment.html", "README.md", "SOURCE.json", "style.css", "model.mjs", "geometry.mjs", "view.mjs", "learning.mjs", "KNOWLEDGE.json"].map((name) => ({
    path: "endeck/" + name, sourcePath: "branches/endeck-observer/" + name,
  })),
  ...["index.html", "README.md", "results.json", "lifecycle_probe.py"].map((name) => ({
    path: "lifecycle/" + name, sourcePath: "research/lifecycle-echo/" + name,
  })),
  ...["demo.html", "demo.css", "demo.mjs", "model-core.mjs", "fixtures.mjs"].map((name) => ({
    path: "netzbild/" + (name === "demo.html" ? "index.html" : name), sourcePath: "branches/network-candidate/" + name,
  })),
  ...["index.html", "style.css", "view.mjs", "routes.json"].map((name) => ({
    path: "wissen/" + name, sourcePath: "catalog/wissen/" + name,
  })),
  ...["index.html", "style.css", "view.js", "model.js", "fold-motion.js", "fold-render.js", "sheet-motion.js", "sheet-render.js", "README.md"].map((name) => ({
    path: "faltgrenze/" + name, sourcePath: "branches/fold-resolution-lab/" + name,
  })),
  ...["index.html", "style.css", "view.mjs", "core.mjs", "catalog.mjs", "README.md", "SOURCES.md"].map((name) => ({
    path: "sicherheitslabor/" + name, sourcePath: "branches/security-workbench/" + name,
  })),
  ...["index.html", "style.css", "view.mjs", "model.mjs", "catalog.mjs", "hackwissen-catalog.mjs", "README.md", "SOURCES.md", "example-input.json"].map((name) => ({
    path: "security/" + name, sourcePath: "branches/security-research-hub/" + name,
  })),
  { path:"wissen/LEARNING_PIPELINE.md", sourcePath:"catalog/LEARNING_PIPELINE.md" },
].map(Object.freeze));

export async function buildSite({ repoRoot, outputRoot, commit }) {
  if (!/^[a-f0-9]{40}$/.test(commit))
    throw Error("A full source commit is required");
  const source = await fs.realpath(repoRoot);
  const destination = path.resolve(outputRoot);
  const files = [];
  for (const { path: name, sourcePath, generatorPath } of publicFiles) {
    const input = path.join(source, sourcePath);
    const stat = await fs.lstat(input);
    if (!stat.isFile() || stat.isSymbolicLink())
      throw Error("Only regular files: " + name);
    const real = await fs.realpath(input);
    if (!real.startsWith(source + path.sep))
      throw Error("Source boundary: " + name);
    const bytes = await fs.readFile(real);
    files.push({ name, bytes, sourcePath, generatorPath });
  }
  // A fresh output is mandatory: stale files can never enter the published artifact.
  await fs.mkdir(destination);
  for (const file of files) {
    await fs.mkdir(path.dirname(path.join(destination, file.name)), { recursive: true });
    await fs.writeFile(path.join(destination, file.name), file.bytes);
  }
  const receipt = {
    schema: "halveth.encounter-publication.v1",
    sourceCommit: commit,
    repository: "Juri-Halveth/halveth-forschungslabor",
    files: files.map(({ name, bytes, sourcePath, generatorPath }) => ({
      path: name,
      ...(generatorPath ? {generatorPath} : {sourcePath}),
      bytes: bytes.length,
      sha256: createHash("sha256").update(bytes).digest("hex"),
    })),
  };
  await fs.writeFile(
    path.join(destination, "release.json"),
    JSON.stringify(receipt, null, 2) + "\n",
  );
  return receipt;
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href
) {
  const repoRoot = path.resolve(import.meta.dirname, "..");
  const head = execFileSync("git", ["rev-parse", "HEAD"], {
    cwd: repoRoot,
    encoding: "utf8",
  }).trim();
  const dirty = execFileSync("git", ["status", "--porcelain"], {
    cwd: repoRoot,
    encoding: "utf8",
  }).trim();
  if (dirty || head !== process.argv[3])
    throw Error(
      "Publication requires a clean checkout at the supplied source commit",
    );
  const receipt = await buildSite({
    repoRoot,
    outputRoot: process.argv[2] || "_encounter-site",
    commit: process.argv[3] || "",
  });
  console.log(
    `Prepared ${receipt.files.length} approved files at source ${receipt.sourceCommit}`,
  );
}
