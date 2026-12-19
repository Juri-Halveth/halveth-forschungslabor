// SPDX-License-Identifier: MIT
// Local catalogue projection of the supplied research manifest.
// Source bytes remain bound in NOVA; this is a search index, not a mirrored corpus.
export const HACKWISSEN_MANIFEST_SHA256 = '7df43bba66518222222d31f8e7b81bc496c07827e34e9746aea94b7efb879fd7';
export const HACKWISSEN_ENTRIES = Object.freeze([
  {
    "id": "B01",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Foundry (Forge / Anvil)",
    "area": "Solidity / EVM",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein bestandenes Testset beweist keine Fehlerfreiheit; Fork-Block und EVM-Version festhalten.",
    "sources": [
      "https://github.com/foundry-rs/foundry"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B02",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Echidna",
    "area": "Solidity / EVM",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Aussage hängt von Harness, zulässigen Aktionen, Bounds und konkretem Testmodus ab.",
    "sources": [
      "https://github.com/crytic/echidna"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B03",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Slither",
    "area": "Solidity / Vyper",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Detektorbefund ist kein Impact- oder Erreichbarkeitsnachweis.",
    "sources": [
      "https://github.com/crytic/slither"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B04",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Medusa",
    "area": "Solidity / EVM / Go",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Zusätzlicher Fuzzer nur bei eigenständigem Nutzen; Go-API laut README noch änderbar.",
    "sources": [
      "https://github.com/crytic/medusa"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B05",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Kani Rust Verifier",
    "area": "Rust",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Eigenschaften gelten innerhalb der Harness-Annahmen und Bounds; Unsupported/Timeout nicht als proved verbuchen.",
    "sources": [
      "https://github.com/model-checking/kani",
      "https://model-checking.github.io/kani/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B06",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Miri",
    "area": "Rust",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Kein allgemeiner Soundness-Beweis; FFI und Systeminteraktionen können begrenzen.",
    "sources": [
      "https://github.com/rust-lang/miri"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B07",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "cargo-fuzz / libFuzzer",
    "area": "Rust / Parser",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "README verlangt Unix-artiges OS, Nightly, LLVM-Sanitizer und passende Architektur; kein natives Windows versprechen.",
    "sources": [
      "https://github.com/rust-fuzz/cargo-fuzz"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B08",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Go Fuzzing",
    "area": "Go / Nodes",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Nur ausgeführte Eingaben abgedeckt; Semantik benötigt eigene Orakel.",
    "sources": [
      "https://go.dev/doc/security/fuzz/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B09",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "AFL++",
    "area": "C / C++ / native Parser",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Keine pauschale Apache-Lizenzannahme; Coverage und Crashanzahl sind keine Anzahl bestätigter Schwachstellen.",
    "sources": [
      "https://github.com/AFLplusplus/AFLplusplus"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B10",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Clang Sanitizers (ASan / UBSan / TSan)",
    "area": "C / C++ / native Grenzen",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Diagnostik setzt Ausführung betroffener Pfade voraus; Harness und Fremdbibliotheken können Fehlinterpretationen verursachen.",
    "sources": [
      "https://clang.llvm.org/docs/AddressSanitizer.html",
      "https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html",
      "https://clang.llvm.org/docs/ThreadSanitizer.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B11",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "wasm-tools (wasm-smith / mutate / shrink)",
    "area": "WebAssembly",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Generierte Module sind Testmaterial; Host-Aufrufe, Feature-Flags und Determinismus müssen vergleichbar sein.",
    "sources": [
      "https://github.com/bytecodealliance/wasm-tools"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B12",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Wasmtime Fuzzing Guide",
    "area": "WebAssembly / Runtime",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "WASIp1 ist laut eigener Doku teilweise zu wenig spezifiziert: Engine-Abweichung allein ist kein Bug.",
    "sources": [
      "https://docs.wasmtime.dev/contributing-fuzzing.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B13",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "WebAssembly specification / reference interpreter / tests",
    "area": "WebAssembly",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Feature-/Proposal-Stand passend zum geprüften Runtime-Stand wählen.",
    "sources": [
      "https://github.com/WebAssembly/spec"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B14",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "TLA+ / TLC",
    "area": "Verteilte Zustandsmaschinen",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Modell muss Implementierung abbilden; endliche Exploration beweist nicht automatisch das reale Netzwerk.",
    "sources": [
      "https://github.com/tlaplus/tlaplus"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B15",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Z3",
    "area": "Bitvektoren / SMT",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "SAT liefert ein Modell unter Annahmen; UNSAT sichert nur die modellierte Formel, nicht den gesamten Quellcode.",
    "sources": [
      "https://github.com/Z3Prover/z3"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B16",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Ethereum Execution Layer Specifications (EELS)",
    "area": "EVM / Execution Clients",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "execution-spec-tests ist seit 02.07.2026 archiviert und nach execution-specs migriert; nicht parallel als zwei aktuelle Korpora zählen.",
    "sources": [
      "https://github.com/ethereum/execution-specs",
      "https://github.com/ethereum/execution-spec-tests"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B17",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Ethereum Consensus Specifications / reference tests",
    "area": "Konsens / SSZ / BLS / States",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Upgrades ändern gültige Eingaben; kein Quer-Vergleich unpassender Versionen.",
    "sources": [
      "https://github.com/ethereum/consensus-specs",
      "https://github.com/ethereum/consensus-spec-tests"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B18",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Project Wycheproof",
    "area": "Kryptografische Implementierung",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Bekannte Fehlerklassen, keine Sicherheitsgarantie; alte testvectors liegen nur noch im historischen Tag.",
    "sources": [
      "https://github.com/C2SP/wycheproof"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B19",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "NIST ACVP-Server vectors",
    "area": "Kryptografische Konformität",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Lokales Bestehen ist keine NIST-Zertifizierung; voller Generator-Stack für bloßen Vektorimport unnötig.",
    "sources": [
      "https://github.com/usnistgov/ACVP-Server"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B20",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "PQClean (historischer Korpus)",
    "area": "Post-Quantum / C",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Seit 04.08.2026 archiviert/retired; nicht als gepflegte Produktionsbasis ausgeben.",
    "sources": [
      "https://github.com/PQClean/PQClean"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B21",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "mldsa-native",
    "area": "ML-DSA / C90 / Verification",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Projektclaims zu Verifikation sind keine eigene Validierung; konkrete Beweisabdeckung und Voraussetzungen lesen.",
    "sources": [
      "https://github.com/pq-code-package/mldsa-native",
      "https://github.com/pq-code-package/mldsa-native/blob/main/LICENSE"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B22",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "OSS-Fuzz",
    "area": "Harnesses / native / Rust / Go / JVM / weitere",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Nicht jeder Fuzz-Corpus ist frei als Gesamtdump erhältlich; Builds führen Fremdcode aus.",
    "sources": [
      "https://github.com/google/oss-fuzz"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B23",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "NIST SARD / Juliet-Auswahl",
    "area": "C / C++ / Java / C# / PHP",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Synthetische Fälle sind leichter als echte Node-Semantik; Dateinamen/Kommentare können Labels verraten.",
    "sources": [
      "https://samate.nist.gov/SARD/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B24",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "OSV data",
    "area": "Abhängigkeiten / Advisories",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein Versionsmatch beweist keine Erreichbarkeit; ein CVE-/OSV-Text ist kein vollständiger PoC-Korpus.",
    "sources": [
      "https://google.github.io/osv.dev/data/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B25",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Building Secure Contracts",
    "area": "EVM / Substrate / Solana / Cairo / Sui / TON",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Trainingsbeispiele getrennt vom verdeckten Evaluationssatz halten.",
    "sources": [
      "https://github.com/crytic/building-secure-contracts"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B26",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Circom 2 compiler / constraints / assertions",
    "area": "ZK-Schaltkreise",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein erfolgreicher Witness-Generator beweist nicht Vollständigkeit des Constraint-Systems.",
    "sources": [
      "https://github.com/iden3/circom",
      "https://docs.circom.io/circom-language/code-quality/code-assertion/",
      "https://docs.circom.io/circom-language/constraint-generation/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B27",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Move Prover (Aptos)",
    "area": "Move / Ressourcen / Verträge",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Aptos-Move und Sui-Move nicht als identische Laufzeit behandeln; Legacy-Diem-Buch ist keine aktuelle gemeinsame Referenz.",
    "sources": [
      "https://aptos.dev/build/smart-contracts/prover",
      "https://aptos-labs.github.io/move-book/prover-guide.html",
      "https://move-book.com/reference/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B28",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "The Cairo Book (Starknet)",
    "area": "Cairo / Starknet / ZK-VM",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Beweisbarkeit der VM bedeutet nicht, dass die Anwendungslogik die gewünschte Eigenschaft erzwingt.",
    "sources": [
      "https://www.starknet.io/cairo-book/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B29",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "NIST FIPS 204 / ML-DSA",
    "area": "Post-Quantum Signaturen",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "ML-DSA-Standard und alte Dilithium-Varianten/Versionsstände explizit unterscheiden.",
    "sources": [
      "https://csrc.nist.gov/pubs/fips/204/final",
      "https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B30",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Ghidra",
    "area": "Binäranalyse / Decompiler / Native Nodes",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Decompiler-Ausgabe ist eine Rekonstruktion; sie ersetzt weder Originalsemantik noch lokalen Impact-Nachweis. Nicht als vorhandene HALVETH-Anbindung bestätigt.",
    "sources": [
      "https://github.com/NationalSecurityAgency/ghidra"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B31",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "angr",
    "area": "Symbolische Ausführung / Binärprogramme / Zustandsmodelle",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Umgebungsmodell, nicht unterstützte Instruktionen, Pfadexplosion und Solvergrenzen begrenzen die Aussage. Nicht als angebundener Prüfer bestätigt.",
    "sources": [
      "https://docs.angr.io/en/latest/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B32",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Kaitai Struct",
    "area": "Binärformate / Deklarative Parser / DSL",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Eine Formatbeschreibung beweist keine sichere Semantik oder ausreichende Ressourcenlimits; Compiler und Runtime bleiben Teil der Vertrauensbasis. Keine bestehende HALVETH-Integration bestätigt.",
    "sources": [
      "https://doc.kaitai.io/user_guide.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "B33",
    "kind": "B_METHOD_OR_CORPUS",
    "title": "Stateful Protocol Fuzzing: ProFuzzBench / AFLNet / StateAFL",
    "area": "P2P / Protokollzustände / Lokale Netzwerkserver",
    "mechanism": null,
    "experiment": null,
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Für lokale Laborziele; generierte Crashes, Hänger oder Zustandsunterschiede sind zunächst Kandidaten. Instrumentierung und Serveränderungen dürfen nicht als Beleg für unveränderte Produktionsbedingungen ausgegeben werden. Keine bestehende HALVETH-Anbindung bestätigt.",
    "sources": [
      "https://github.com/profuzzbench/profuzzbench",
      "https://github.com/aflnet/aflnet",
      "https://github.com/stateafl/stateafl"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "H01",
    "kind": "H_RESEARCH_FAMILY",
    "title": "LangSec und Weird Machines",
    "area": "Protokollparser; Dateiformate; Zustandsmaschinen",
    "mechanism": "Eingaben können mehr Zustandsänderungen auslösen, als das beabsichtigte Protokollmodell beschreibt. LangSec untersucht formale Eingabesprachen, Erkenner und unerwartete Berechenbarkeit.",
    "experiment": "Für jeden Node-Eingang eine Grammatik und ein Zustandsmodell festhalten; Parsing von Verarbeitung trennen; Akzeptanz und Ablehnung systematisch vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Turing-Vollständigkeit ist weder notwendige noch hinreichende Bedingung für eine Sicherheitslücke. Entscheidend sind erreichbare verbotene Zustände und verletzte Garantien.",
    "sources": [
      "https://langsec.org/",
      "https://weirdmachines.gitlab.io/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H02",
    "kind": "H_RESEARCH_FAMILY",
    "title": "FORCEDENTRY: Rechenarchitektur aus JBIG2-Bildoperationen",
    "area": "PDF; JBIG2; ImageIO/CoreGraphics; C/C++",
    "mechanism": "Die untersuchte iMessage-Anlage trug eine GIF-Endung, enthielt aber PDF-Daten. Ein Speicherfehler im JBIG2-Decoder ermöglichte die Zweckentfremdung von über 70.000 Segmentbefehlen zu einer kleinen Rechenarchitektur mit Registern, 64-Bit-Addierer und Vergleicher.",
    "experiment": "Komposition zulässiger Operationen, Zähler-/Längengrenzen und die Trennung von Formatkennung, Decoder und Sandbox untersuchen. Modelle können harmlose Bits verarbeiten; daraus folgt noch keine Codeausführung.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Es waren Segmentbefehle, keine 70.000 Textzeilen. Weder ein physisches Faxgerät noch bloß ein alter Codec verursacht diese Fähigkeit; ein konkreter Implementierungsfehler und weitere Angriffsstufen waren erforderlich.",
    "sources": [
      "https://projectzero.google/2021/12/a-deep-dive-into-nso-zero-click.html",
      "https://projectzero.google/2022/03/forcedentry-sandbox-escape.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H03",
    "kind": "H_RESEARCH_FAMILY",
    "title": "DWARF: ausführbare Semantik in Exception-Metadaten",
    "area": "C++; GCC; DWARF; Stack-Unwinding",
    "mechanism": "Oakley und Bratus untersuchten, wie DWARF-Bytecode und Exception-Handling-Daten eigene Berechnungen und Änderungen am Kontrollfluss beschreiben können.",
    "experiment": "Bei nativen Nodes auch Unwind-Informationen, Fehlerpfade und Bibliotheks-ABI in die Vertrauensbasis aufnehmen. Debug-/Metadatenparser separat testen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Die Forschung setzt Kontrolle über relevante Metadaten voraus. Ein Node mit DWARF-Unterstützung ist dadurch nicht automatisch remote angreifbar.",
    "sources": [
      "https://digitalcommons.dartmouth.edu/cs_tr/341/",
      "https://www.usenix.org/conference/woot11/exploiting-hard-working-dwarf-trojan-and-exploit-techniques-no-native-executable"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H04",
    "kind": "H_RESEARCH_FAMILY",
    "title": "ELF-Loader und Relocations als unerwartete Laufzeit",
    "area": "ELF; RTLD; ABI; Native Plugins",
    "mechanism": "Die Autoren zeigten einen Compiler, der Berechnung in wohlgeformte ELF-Metadaten übersetzt, welche vom dynamischen Laufzeitlader verarbeitet werden.",
    "experiment": "Beim Prüfen von Node-Binärdateien und Plugins Build-Herkunft, Loader-Metadaten und Initialisierung berücksichtigen; eine Prüfung nur der sichtbaren Codeabschnitte ist unvollständig.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Das ist eine Aussage über Loader-Semantik und Vertrauensmodelle, kein pauschaler Nachweis einer aktuellen ELF-Lücke.",
    "sources": [
      "https://www.usenix.org/conference/woot13/workshop-program/presentation/shapiro"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H05",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Page-Fault Weird Machine",
    "area": "IA32; MMU; Page Tables; Interruptzustände",
    "mechanism": "Das Paper konstruiert Berechnung über Page-Fault-/Double-Fault-Behandlung und Speicherübersetzung, ohne dass normale CPU-Instruktionen erfolgreich abgeschlossen werden.",
    "experiment": "Forschungsmodelle müssen auch Fehlerbehandlung und implizite Zustandsänderungen außerhalb des offensichtlichen Hauptprogramms berücksichtigen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Die Autoren bezeichnen ihr Modell ausdrücklich weder als IA32-Schwachstelle noch als x86-Exploit. Es benötigt physische Energie; 'ohne Instruktionsabschluss' bedeutet nicht 'ohne Strom'.",
    "sources": [
      "https://www.usenix.org/conference/woot13/workshop-program/presentation/bangert",
      "https://www.usenix.org/system/files/conference/woot13/woot13-bangert.pdf"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H06",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Datenorientierte Berechnung ohne Kontrollflussübernahme",
    "area": "C/C++; Programmsynthese; Speicherzustände",
    "mechanism": "Die DOP-Forschung beschreibt, wie fehlerhaft veränderbare Daten vorhandene Programmlogik zu unerwünschten Berechnungen lenken können. Die Arbeit von 2025 modelliert die realisierbare Angriffssprache formal.",
    "experiment": "Neben Kontrollflussintegrität Invarianten über Daten prüfen: Besitzer, Zähler, Berechtigungsbits, Salden, Referenzen und nicht vertrauenswürdige Metadaten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "DOP benötigt geeignete Kontrollmöglichkeiten und einen konkreten Fehler. Das Vorhandensein komplexer Datenstrukturen genügt nicht.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity25/presentation/ling"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H07",
    "kind": "H_RESEARCH_FAMILY",
    "title": "ZIP und semantische Unterschiede zwischen Parsern",
    "area": "ZIP; JAR; Office-Container; Paketmanager; Snapshots",
    "mechanism": "ZipDiff untersuchte 50 ZIP-Parser in 19 Sprachen und dokumentierte 14 Arten von Parsing-Mehrdeutigkeiten. Dieselben Bytes konnten unterschiedliche Sichtweisen auf den Inhalt erzeugen.",
    "experiment": "Snapshot-, Backup-, Paket- und Artefakt-Importer mit mehreren Implementierungen vergleichen; Signaturprüfung und tatsächliche Nutzung müssen denselben Inhalt meinen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein Unterschied ist zunächst ein Kandidat. Formatkonformität, Einsatzzweck und konkrete Vertrauensgrenze entscheiden über den Sicherheitsimpact.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity25/presentation/you"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H08",
    "kind": "H_RESEARCH_FAMILY",
    "title": "HTTP Desync und Request Smuggling",
    "area": "HTTP; Reverse Proxy; RPC-Gateway; Caches",
    "mechanism": "PortSwiggers Forschung zeigt Sicherheitsfolgen unterschiedlicher Interpretation von Nachrichtenlängen und Grenzen durch Frontend und Backend.",
    "experiment": "Im lokalen Gateway-/RPC-Modell Nachrichtenframing, Normalisierung und Parser-Übereinstimmung testen. Mehrere Komponenten müssen dieselbe Nachrichtenfolge erkennen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Funde an Web-Gateways fallen nicht automatisch in den Scope eines Blockchain-Programms. Keine Schlussfolgerung von einem Versionsbanner auf eine ausnutzbare Lücke.",
    "sources": [
      "https://portswigger.net/research/http-desync-attacks-request-smuggling-reborn"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H09",
    "kind": "H_RESEARCH_FAMILY",
    "title": "PostScript/Ghostscript: Dokument als bewusstes Programm",
    "area": "PostScript; Ghostscript; C; Dokumenten-Pipeline",
    "mechanism": "PostScript besitzt Programmiersprachen-Semantik. Ghostscript beschreibt die Isolation von Datei- und Gerätezugriffen und die Verlagerung der SAFER-Durchsetzung aus veränderbarem PostScript-Zustand.",
    "experiment": "Interpreter in Reporting-/Dokumenten-Pipelines als ausführende Komponenten modellieren; Berechtigungen müssen auch nach Fehler-, Save-/Restore- und Konfigurationspfaden erhalten bleiben.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Die Fähigkeit, PostScript auszuführen, ist vorgesehen. Eine Schwachstelle wäre die Verletzung der zugesagten Isolation, nicht die bloße Existenz des Interpreters.",
    "sources": [
      "https://ghostscript.readthedocs.io/en/latest/Use.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H10",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Objektserialisierung als Programmladen",
    "area": "Python pickle; Objektdeserialisierung; KI-Caches; Modellartefakte",
    "mechanism": "Pythons Dokumentation stellt klar, dass pickle beim Laden Funktionen aufrufen kann und deshalb nicht für ungeprüfte fremde Daten geeignet ist.",
    "experiment": "In HALVETHs Wissensimporten, Checkpoints und Caches aktive Formate identifizieren. Für passive Inhalte streng deklarative Formate nutzen; Herkunft und zugelassene Typen explizit halten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Das Laden eines vertrauenswürdigen eigenen Pickles ist nicht automatisch ein Sicherheitsfund. JSON allein garantiert ebenfalls weder sichere Geschäftslogik noch Ressourcenlimits.",
    "sources": [
      "https://docs.python.org/3.12/library/pickle.html",
      "https://docs.oracle.com/en/java/javase/24/core/addressing-serialization-vulnerabilities.html",
      "https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/io/ObjectInputFilter.html",
      "https://learn.microsoft.com/dotnet/standard/serialization/binaryformatter-security-guide",
      "https://learn.microsoft.com/en-us/dotnet/standard/serialization/binaryformatter-migration-guide/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H11",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Trusting Trust: Compiler als Teil der Vertrauensbasis",
    "area": "Compiler; Bootstrap; Build Toolchain; Reproduzierbare Builds",
    "mechanism": "Ken Thompsons Arbeit erklärt die Grenze einer Sicherheitsprüfung allein am sichtbaren Quelltext: Die Übersetzungskette kann Verhalten hinzufügen, das im untersuchten Quelltext nicht erscheint.",
    "experiment": "Compilerstände, Abhängigkeiten und Build-Rezepte pinnen; Binärartefakte ihrer Entstehung zuordnen. Reproduzierbarkeit und unabhängige Toolchains prüfen verschiedene Teile dieses Problems.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Gleiche Binärdateien aus derselben kompromittierten Toolchain beweisen keine Vertrauenswürdigkeit. Der historische Artikel ist keine Behauptung über heutige Compiler.",
    "sources": [
      "https://doi.org/10.1145/358198.358210",
      "https://osm.hpi.de/bsArch/2003-2004/Unit6/Security-Threat/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H12",
    "kind": "H_RESEARCH_FAMILY",
    "title": "C/C++: undefiniertes Verhalten und Optimierer",
    "area": "C; C++; LLVM IR; FFI",
    "mechanism": "LLVM erklärt, dass C nicht wie ein einfacher portabler Assembler behandelt werden kann: Undefiniertes Verhalten verändert die zulässigen Compilerannahmen und kann intuitive Sicherheitsprüfungen entwerten.",
    "experiment": "Native Parser und Kryptobindings mit Sanitizern, mehreren Optimierungsstufen und präzisen Integer-/Aliasing-Regeln prüfen. Semantische Abweichungen minimieren und reproduzieren.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Compilerunterschiede können von nicht spezifizierten oder undefinierten Programmen stammen. Daraus folgt nicht automatisch ein Compilerfehler.",
    "sources": [
      "https://blog.llvm.org/2011/05/what-every-c-programmer-should-know.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H13",
    "kind": "H_RESEARCH_FAMILY",
    "title": "JavaScript-JIT: falsche Optimierungsannahmen",
    "area": "JavaScript; V8; JIT; Garbage Collector; Hostprozess",
    "mechanism": "V8 erläutert, dass semantische Fehler im Compiler erst im erzeugten Maschinencode Speicherkorruption verursachen können. Speicher sichere Implementierungssprache allein löst diese Klasse nicht vollständig.",
    "experiment": "Wenn ein Ziel JavaScript ausführt: Interpreter, verschiedene Optimierungsstufen und erzeugten Code differential testen; Sandbox-Grenzen gesondert beurteilen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Node.js als Projektname oder JavaScript als Sprache belegt keine JIT-Lücke. Ein JIT-Fehler, Engine-Codeausführung und Sandbox-Ausbruch sind unterschiedliche Nachweise.",
    "sources": [
      "https://v8.dev/blog/sandbox"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H14",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Wasm/Cranelift/Winch: Spezifikation gegen Ausführung",
    "area": "Wasm; WAT; Rust; Cranelift IR; x86_64; aarch64",
    "mechanism": "Wasmtime verwendet Differentialtests zwischen Engines und Referenzinterpretation. Im April 2026 beschrieb das Team zwölf Advisories, davon elf mit LLM-Werkzeugen gefunden, sowie Lücken bei Negativtests und Architekturabdeckung.",
    "experiment": "Gültige Programme und ihre Laufzeiteingaben auf Resultatgleichheit und spezifikationsgemäße Traps prüfen; ungültige Module müssen bei der Validierung abgelehnt werden. Zielarchitektur, Compiler-Backend und Runtime-Version festhalten. Beweise müssen zur geprüften Codeversion passen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein formaler Beweis älterer Lowering-Regeln deckt spätere Codeänderungen nicht ab. Ein Wasmtime-Advisory ist kein Nachweis, dass eine bestimmte Chain die betroffene Version, Architektur oder Funktion nutzt.",
    "sources": [
      "https://bytecodealliance.org/articles/cranelift-progress-2021",
      "https://bytecodealliance.org/articles/wasmtime-security-advisories"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H15",
    "kind": "H_RESEARCH_FAMILY",
    "title": "eBPF: Verifier-Soundness und abstrakte Interpretation",
    "area": "eBPF; Linux-Kernel; Abstrakte Interpretation; Integerbereiche",
    "mechanism": "Die AEE-Arbeit untersucht, wie falsche Zustandsapproximationen im eBPF-Verifier Sicherheitsgarantien untergraben können, und schlägt eine zusätzliche Laufzeitdurchsetzung vor.",
    "experiment": "Bei Bytecode- und Vertragsverifiern prüfen, ob abstrakte Zustände sämtliche konkreten Werte einschließen. Grenzwerte, Verzweigungen und Kombinationen unterschiedlicher Integerdomänen vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein Beweis unter einem zu schwachen Modell genügt nicht. eBPF-Relevanz besteht nur, wenn der konkrete Stack diese Ausführung oder die übertragbare Verifier-Architektur nutzt.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity25/presentation/sun-hao"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H16",
    "kind": "H_RESEARCH_FAMILY",
    "title": "TLS: Zusammensetzung korrekter Zustandsmaschinen",
    "area": "TLS; Handshake; Versionen; Authentifizierung; Netzwerkzustände",
    "mechanism": "Primärforschung zeigte Logikfehler durch fehlerhafte Kombination von Protokollzuständen. Protokoll-State-Fuzzing lernte Zustandsmaschinen aus Implementierungen und identifizierte unerwartetes Verhalten.",
    "experiment": "P2P-Handshake, Authentifizierung und Version Negotiation als Sequenzen testen; wiederholte, fehlende, vertauschte und abgebrochene lokale Nachrichtenfolgen gegen das Zustandsmodell prüfen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Unerwartetes Verhalten ist ein Untersuchungspunkt. Die Autoren betonen, dass die Sicherheitsauswirkung anschließend manuell geprüft werden muss.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/de-ruiter",
      "https://www.microsoft.com/en-us/research/publication/messy-state-union-taming-composite-state-machines-tls-2/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H17",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Blockchain-Konsens: Differentialtests mehrerer Transaktionen",
    "area": "EVM; Go; Mehrere Clients; State Roots; Transaktionsfolgen",
    "mechanism": "Fluffy vergleicht mehrere unabhängig implementierte Ethereum-Clients über Folgen von Transaktionen. Historische Geth-Advisories zeigen, dass kleine Kopier-/Speichersemantikfehler unterschiedliche Konsenszustände erzeugen konnten.",
    "experiment": "Gleicher gepinnter Anfangszustand plus gleiche Folge muss bei konformen Clients denselben Endzustand liefern. Abweichungen samt Trace reduzieren; Versions-/Forkregeln berücksichtigen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Unterschiedliche Fork-Konfigurationen oder erlaubte Nichtdeterminismen dürfen nicht als Bug gezählt werden. Übereinstimmung mehrerer Clients beweist keine vollständige Korrektheit.",
    "sources": [
      "https://www.usenix.org/conference/osdi21/presentation/yang",
      "https://github.com/ethereum/go-ethereum/security/advisories/GHSA-9856-9gg9-qcmq"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H18",
    "kind": "H_RESEARCH_FAMILY",
    "title": "ZK-Systeme: Witness-/Advice-Werte müssen vollständig beschränkt sein",
    "area": "zkVM; Miden Assembly; Finite Fields; Lean; Abstrakte Interpretation",
    "mechanism": "Trail of Bits beschreibt eigene Analysewerkzeuge und ein Lean-Modell für Miden. Fehlende Beschränkung eines provergelieferten Werts führte zu einem schweren Befund; die Arbeit erzeugte außerdem 95 maschinengeprüfte Korrektheitsbeweise.",
    "experiment": "Die mathematisch beabsichtigte Relation mit allen tatsächlich erlaubten Feldwerten vergleichen. Bereichsbedingungen, Boolesche Werte, Reste und Modulararithmetik explizit modellieren; Statement und Übersetzung auditieren.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein korrekt durchgeprüfter Beweis gilt für seine Aussage und Voraussetzungen. Falsche oder zu enge Voraussetzungen können genau die fehlerhaften Eingaben ausschließen.",
    "sources": [
      "https://blog.trailofbits.com/2026/09/18/auditing-in-the-age-of-good-enough-ai/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H19",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Signaturprüfung: mathematisch gültig versus konsensweit identisch",
    "area": "Ed25519; Serialisierung; Kryptobibliotheken; Batch Verification",
    "mechanism": "ZIP 215 dokumentiert, dass Ed25519-Implementierungen bei Akzeptanzregeln uneinig sein können und konkretisiert Regeln für den Zcash-Konsens. Auch Konfiguration und Bibliotheksversion spielten eine Rolle.",
    "experiment": "Akzeptanzmengen und Fehlerausgaben verschiedener Bibliotheken anhand offizieller Testvektoren vergleichen; Einzel- und Batchprüfung müssen die definierten Konsensregeln erhalten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein mathematisch starkes Signaturverfahren allein garantiert weder identische Serialisierung noch korrekte Aufruferlogik. ZIP-215-Regeln dürfen nicht wahllos auf andere Protokolle übertragen werden.",
    "sources": [
      "https://zips.z.cash/zip-0215",
      "https://github.com/C2SP/wycheproof/blob/main/doc/rsa.md"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H20",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Mikroarchitektur: sichtbarer Programmzustand ist nicht alles",
    "area": "CPU-Spekulation; Caches; JIT; Kryptografie",
    "mechanism": "Spectre zeigt, dass verworfene spekulative Ausführung dennoch messbare Mikroarchitekturspuren hinterlassen kann.",
    "experiment": "Bei kryptografischen Implementierungen und Sandboxmodellen die Nebenkanalannahmen festhalten; Zeitverhalten und Vertraulichkeit sind andere Eigenschaften als nur funktionale Korrektheit.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Hardwaregeneration, Mitigations, Zugriff und Messbedingungen bestimmen die Relevanz. Ein lokaler Zeitunterschied ist noch keine praktisch erreichbare Schlüsseloffenlegung.",
    "sources": [
      "https://www.spectreattack.com/spectre.pdf"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H21",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Algorithmische Komplexität und Ressourceninvarianten",
    "area": "Hash-Tabellen; Bäume; Parser; Mempools; Dekompression",
    "mechanism": "Crosby und Wallach untersuchten den Abstand zwischen gewöhnlichem und schlechtestem Aufwand von Datenstrukturen unter kontrollierten Eingaben.",
    "experiment": "Lokal Arbeit, Speicher und maximale Verschachtelung gegen Eingabegröße und Gas-/Fee-Abrechnung messen. Grenzwerte müssen vor teuren Operationen wirksam sein.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein langsamer Test ist noch kein Netzwerk-DoS. Kosten für Angreifer und Verteidiger, erreichbare Eingaben, Rate-Limits und Scope sind Teil des Impact-Nachweises.",
    "sources": [
      "https://www.usenix.org/conference/12th-usenix-security-symposium/denial-service-algorithmic-complexity-attacks"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H22",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Nebenläufigkeit: Zeit und Reihenfolge als Eingabe",
    "area": "Go; Goroutines; Rust async; Locks; Transaktionszustände",
    "mechanism": "Go stellt einen dynamischen Race Detector bereit. Die Dokumentation zeigt, dass unsynchronisierte Zugriffe unerwartetes Verhalten auslösen können und dass dynamische Tests nur ausgeführte Pfade erfassen.",
    "experiment": "Node-Shutdown, Wiederverbindung, Mempooländerungen und parallele Validierung unter reproduzierbaren Ablaufvarianten testen. Funktionale Invarianten ergänzen Speicherrace-Prüfungen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Race-frei bedeutet nicht automatisch frei von logischen Reihenfolgefehlern. Ein erfolgreicher dynamischer Lauf schließt nicht ausgeführte Interleavings nicht aus.",
    "sources": [
      "https://go.dev/doc/articles/race_detector"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H23",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Font-VMs und gemeinsame alte Implementierungsstämme",
    "area": "Type 1/CFF; OpenType; Charstring Interpreter; Native Renderer",
    "mechanism": "Project Zero untersuchte eine BLEND-Instruktion in Font-Interpretern; verwandte Implementierungen teilten historische Codevorfahren. Weitere systematische Font-Fuzzing-Arbeit fand zusätzliche Fehler.",
    "experiment": "Abhängigkeiten nach Codeverwandtschaft und übernommenen Parsern untersuchen, nicht allein nach Paketnamen. Kleine eingebettete Sprachen in Artefakten als eigene Komponenten erfassen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein gemeinsamer Vorfahr beweist keinen aktuellen gemeinsamen Fehler. Patchstand, Implementierungszweig und Erreichbarkeit müssen separat geprüft werden.",
    "sources": [
      "https://projectzero.google/2015/07/one-font-vulnerability-to-rule-them-all.html",
      "https://projectzero.google/2016/06/a-year-of-windows-kernel-font-fuzzing-1_27.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H24",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Ledger-Invarianten: optimierte Checks und Geldmengenerhaltung",
    "area": "C++; UTXO; Blockvalidierung; Assertions; Caching",
    "mechanism": "Bitcoin Core dokumentierte einen zunächst als Absturz gemeldeten Fehler, dessen gemeinsamer Ursprung auch Inflation ermöglichte. Änderungen an Prüfungen und UTXO-Verarbeitung beeinflussten den möglichen Impact.",
    "experiment": "Doppelte Referenzen, Verbrauch exakt einmal, Salden-/Geldmengenerhaltung und Verhalten bei Rollback/Cachezuständen explizit als Invarianten testen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Der historische Fall rechtfertigt keine pauschale Behauptung über heutige Bitcoin-Versionen oder neue Chains. Eine Assertion und ein wirtschaftlicher Schaden sind getrennte Befundstufen.",
    "sources": [
      "https://bitcoincore.org/en/2018/09/20/notice/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H25",
    "kind": "H_RESEARCH_FAMILY",
    "title": "JavaScript-Prototypen: geerbter Zustand statt eigener Konfiguration",
    "area": "JavaScript; TypeScript; Node.js; Objektgraphen",
    "mechanism": "Eigenschaftszugriff in JavaScript kann entlang der Prototypenkette auf Werte treffen, die das Objekt nicht selbst besitzt. Veränderungen an Prototypen können deshalb viele scheinbar unabhängige Objekte beeinflussen.",
    "experiment": "In einem eigenen kleinen Konfigurationsmodell nur harmlose Markierungen einsetzen und eigene versus geerbte Eigenschaften bei Kopie, Merge, Iteration und Zugriff vergleichen.",
    "oracle": "Eine vorher definierte Tabelle eigener und geerbter Eigenschaften stimmt mit allen beobachteten Entscheidungen überein; fachliche Berechtigungen beruhen auf den vorgesehenen Feldern.",
    "oracle_status": "SUPPLIED",
    "limitations": "Vererbung ist vorgesehen. Ein Sicherheitsfehler entsteht erst bei fremd beeinflussbarer Veränderung und einer konkreten unerlaubten Wirkung.",
    "sources": [
      "https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/Prototype_pollution"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H26",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Template- und Expression-Sprachen: Daten werden zu Programmsyntax",
    "area": "Jinja; Twig; FreeMarker; Java; Python; PHP",
    "mechanism": "PortSwiggers Forschung untersucht die Sicherheitsfolgen, wenn Nutzereingaben Teil einer Template-Definition werden und nicht ausschließlich gebundene Daten bleiben.",
    "experiment": "Eigene harmlose Textvorlagen mit festen Datenparametern und dynamisch zusammengesetzter Vorlage vergleichen; nur Text und arithmetische Platzhalter verwenden, ohne Datei-, Netzwerk- oder Prozessfunktionen.",
    "oracle": "Der Parsebaum und die ausgeführten Vorlagenoperationen bleiben beim vorgesehenen Datenpfad unabhängig von den Textwerten.",
    "oracle_status": "SUPPLIED",
    "limitations": "Die Auswertung ausdrücklich erlaubter Vorlagen ist eine Funktion. Ob eine Grenze verletzt wird, hängt von den zugesagten Fähigkeiten und der Isolation ab.",
    "sources": [
      "https://portswigger.net/research/server-side-template-injection"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H27",
    "kind": "H_RESEARCH_FAMILY",
    "title": "SQL-Planer: logisch gleiche Abfragen, andere Beobachtungsreihenfolge",
    "area": "SQL; PostgreSQL; Views; PL/pgSQL; ORM-Abfragen",
    "mechanism": "PostgreSQL dokumentiert, dass gewöhnliche Views keine sichere Auswertungsreihenfolge zum Verbergen von Zeilen garantieren. Sicherheitsbarrieren begrenzen, wann möglicherweise Informationen preisgebende Funktionen Daten erhalten.",
    "experiment": "In einer kleinen eigenen Datenbank ausschließlich synthetische Zeilen und eine harmlose Zählfunktion verwenden; dokumentierte Auswertungspläne und Sicherheitsbarrieren vergleichen.",
    "oracle": "Die Funktion erhält nur die laut Modell erlaubten Zeilen; Plan und beobachtete Funktionsaufrufe werden getrennt protokolliert.",
    "oracle_status": "SUPPLIED",
    "limitations": "Umordnung ist normale Optimierung. Auch eine Sicherheitsbarriere verspricht keinen allgemeinen Schutz vor sämtlichen statistischen oder zeitlichen Rückschlüssen.",
    "sources": [
      "https://www.postgresql.org/docs/16/rules-privileges.html",
      "https://www.postgresql.org/docs/current/sql-createfunction.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H28",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Unicode: Darstellung, Normalisierung und tatsächlich gelesene Token",
    "area": "Unicode; Bidi; Editoren; Compiler; Identifikatoren; Mehrsprachige Daten",
    "mechanism": "Trojan Source zeigt, dass Quelltext für Menschen und Compiler unterschiedlich erscheinen kann. Unicode definiert außerdem mehrere Normalformen mit unterschiedlichen Äquivalenzbegriffen; Normalisierung ist nicht einfach das Entfernen ungewöhnlicher Zeichen.",
    "experiment": "Mit eigenen nichtausführenden Textbeispielen Anzeige, Codepoints, Token und gewählte Normalform nebeneinanderlegen; Identität und Vergleichsregeln vorab festlegen.",
    "oracle": "Jede beabsichtigte Identität besitzt eine dokumentierte Byte-/Tokenzuordnung; unsichtbare Steuerzeichen und verwechslungsfähige Namen bleiben erkennbar.",
    "oracle_status": "SUPPLIED",
    "limitations": "Nichtlateinische Zeichen sind kein Sicherheitsbefund. Eine pauschale Normalisierung kann legitime Bedeutung verändern; die Regel muss zum Anwendungsfall passen.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity23/presentation/boucher",
      "https://arxiv.org/abs/2111.00169",
      "https://www.unicode.org/reports/tr15/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H29",
    "kind": "H_RESEARCH_FAMILY",
    "title": "HTML und DOM-Mutationen: Parsing ist kontextabhängige Transformation",
    "area": "HTML; DOM; Browser; Sanitizer; MathML/SVG-Kontexte",
    "mechanism": "Die dokumentierte mXSS-Forschung zeigt, dass Sicherheitsannahmen über einen bereinigten DOM-Baum durch spätere Interpretation und Kontextwechsel unzutreffend werden konnten.",
    "experiment": "Eigene HTML-Fragmente ausschließlich mit inerten Markierungen durch Parser, Sanitizer, Serialisierung und erneutes Parsing schicken; Knotenarten, Namespaces und Textgrenzen vergleichen.",
    "oracle": "Verbotene Knoteneigenschaften bleiben in jeder Verarbeitungsstufe abwesend; erwartete zulässige Baumänderungen sind spezifiziert.",
    "oracle_status": "SUPPLIED",
    "limitations": "Eine DOM-Mutation ist nicht automatisch XSS. Ein heutiger Befund benötigt die konkrete Version, Pipeline und eine nachgewiesene Verletzung der Inhaltsregel.",
    "sources": [
      "https://portswigger.net/research/bypassing-dompurify-again-with-mutation-xss"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H30",
    "kind": "H_RESEARCH_FAMILY",
    "title": "URL, Origin und Zielidentität über Komponentengrenzen",
    "area": "Browser; HTTP-Clients; URL-Parser; CORS; Redirects; Resolver",
    "mechanism": "WHATWG definiert Parsing, Serialisierung und Origin als zusammenhängende Operationen. Die ursprüngliche PortSwigger-Recherche dokumentiert Sicherheitsfolgen, wenn Validierung und tatsächlicher Verbraucher mehrdeutige URLs unterschiedlich verstehen.",
    "experiment": "Ohne Netzwerkzugriff lokale Parser und einen gemockten Resolver vergleichen; Host, Schema, Port, Origin und simulierte Weiterleitungen als strukturierte Werte prüfen.",
    "oracle": "Die genehmigte Zielidentität entspricht in jedem Schritt der tatsächlich verwendeten Identität; Parse-/Serialize-Rundläufe erfüllen die dokumentierte Stabilität.",
    "oracle_status": "SUPPLIED",
    "limitations": "Parser dürfen unterschiedliche Spezifikationen implementieren. Sicherheitsrelevant wird eine Differenz, wenn sie eine konkrete erlaubte Zielmenge überschreitet.",
    "sources": [
      "https://url.spec.whatwg.org/",
      "https://portswigger.net/research/introducing-the-url-validation-bypass-cheat-sheet"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H31",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Android Binder: Aufruferidentität gehört zum IPC-Kontext",
    "area": "Android; Java/Kotlin; Binder; AIDL; IPC",
    "mechanism": "Die Binder-API unterscheidet echte Caller-UID, Prozess-ID und zurückgesetzte beziehungsweise wiederhergestellte Aufruferidentität. Sie warnt ausdrücklich, eine PID nicht als verlässlichen Sicherheitsidentifikator zu verwenden.",
    "experiment": "Ein eigenes IPC-Modell mit drei fiktiven Identitäten bauen; eingehende, delegierte und lokale Aufrufe samt Fehlerpfaden durchspielen, ohne fremde Android-Dienste anzusprechen.",
    "oracle": "Jede Berechtigungsentscheidung ist an die im Modell geforderte Identität gebunden; temporäre Identitätswechsel werden auch nach Fehlern korrekt beendet.",
    "oracle_status": "SUPPLIED",
    "limitations": "Eine korrekt verwendete Binder-Funktion ist keine Schwachstelle. Eine Authentifizierungsbehauptung muss zum konkreten Aufrufkontext passen.",
    "sources": [
      "https://developer.android.com/reference/android/os/Binder"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H32",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Windows COM: Delegation, Impersonation und Proxyidentität",
    "area": "Windows; COM/DCOM; C++; C#; Proxies; Thread-/Prozesstoken",
    "mechanism": "COM trennt die erlaubte Stellvertretung eines Clients von der Identität, die ein nachgelagerter Server sieht. Statisches und dynamisches Cloaking binden die verwendete Identität unterschiedlich.",
    "experiment": "Ein reines lokales Modell von Client, Vermittler und Dienst mit künstlichen Tokenlabels verwenden; erlaubte Delegationsmodi und Wiederverwendung desselben Proxyobjekts vergleichen.",
    "oracle": "Der nachgelagerte Dienst sieht die für den gewählten Modus dokumentierte Identität und gewährt nur die dazu modellierten Rechte.",
    "oracle_status": "SUPPLIED",
    "limitations": "Delegation ist eine vorgesehene Funktion. Ein falsches Sicherheitsmodell der Anwendung kann problematisch sein, ohne dass COM selbst einen Fehler enthält.",
    "sources": [
      "https://learn.microsoft.com/en-us/windows/desktop/com/cloaking",
      "https://learn.microsoft.com/en-us/windows/win32/com/delegation-and-impersonation"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H33",
    "kind": "H_RESEARCH_FAMILY",
    "title": "XML-Signaturen: geprüftes Element und verwendete Aussage",
    "area": "XML; SAML; Namespaces; DOM; Signaturreferenzen; SSO",
    "mechanism": "Die SAML-Primärstudie beschreibt Fälle, in denen Signaturprüfung und nachgelagerte Verarbeitung unterschiedliche Teile einer XML-Nachricht zugrunde legten.",
    "experiment": "Mit selbst erzeugten Dokumenten, eigenen Testschlüsseln und harmlosen Aussagen nachverfolgen, welches konkrete Element geprüft und welches verarbeitet wird.",
    "oracle": "Der fachlich genutzte Knoten ist genau der vom Prüfer bestätigte Knoten; ein bloßes globales Gültigkeits-Boolean ersetzt diese Zuordnung nicht.",
    "oracle_status": "SUPPLIED",
    "limitations": "Verschachtelte XML-Strukturen oder valide Signaturen sind keine Funde. Ein Befund erfordert eine konkret nachgewiesene Fehlzuordnung im untersuchten System.",
    "sources": [
      "https://www.usenix.org/conference/usenixsecurity12/technical-sessions/presentation/somorovsky"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H34",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Shells: mehrere Expansionsphasen zwischen Text und Argumenten",
    "area": "Bash; POSIX-artige Shells; argv; Quoting; Globbing; Prozessstarter",
    "mechanism": "Das Bash-Handbuch beschreibt eine festgelegte Folge verschiedener Expansionen; einzelne Phasen können die Anzahl und Bedeutung der Wörter verändern.",
    "experiment": "Eine eigene harmlose Argument-Anzeige mit festen Testdateinamen nutzen und direkte Argumentübergabe gegen ausdrücklich modellierte Shell-Auswertung vergleichen. Keine fremden Eingaben ausführen.",
    "oracle": "Anzahl und Byteinhalt der beim Ziel ankommenden Argumente entsprechen dem vorher definierten Vertrag; Daten werden nicht unbeabsichtigt erneut interpretiert.",
    "oracle_status": "SUPPLIED",
    "limitations": "Expansion ist vorgesehen. Andere Shells und Windows-Prozessstarter haben eigene Regeln; korrektes Escaping für einen Interpreter ist nicht automatisch für den nächsten korrekt.",
    "sources": [
      "https://www.gnu.org/software/bash/manual/bash.pdf"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H35",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Modul- und DLL-Suchpfade: Name ist nicht Herkunft",
    "area": "Python; Windows DLLs; Importpfade; Arbeitsverzeichnis; Abhängigkeiten",
    "mechanism": "Python und Windows dokumentieren Suchregeln für Module beziehungsweise DLLs. Arbeitsverzeichnis, konfigurierte Pfade, Paketkontext und Abhängigkeiten können an der Auflösung beteiligt sein.",
    "experiment": "In einem eigenen temporären Verzeichnis zwei harmlose Dummy-Module mit gleichem Namen und verschiedenen Identitätsmarkern verwenden; ausschließlich Auflösung, Pfad und Hash beobachten.",
    "oracle": "Jeder Import- oder Ladevorgang stimmt mit der erwarteten Quelle überein; ein Wechsel der Umgebung wird als geänderter Forschungsstand sichtbar.",
    "oracle_status": "SUPPLIED",
    "limitations": "Mehrere Suchorte sind normale Funktionalität. Eine Schwachstelle setzt eine nicht vorgesehene Einflussmöglichkeit auf einen relevanten Suchort und tatsächliche Nutzung voraus.",
    "sources": [
      "https://docs.python.org/3/library/sys_path_init.html",
      "https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H36",
    "kind": "H_RESEARCH_FAMILY",
    "title": "JVM/.NET: Typidentität und Ladeisolation sind verschiedene Verträge",
    "area": "Java; JVM; ClassLoader; C#; .NET; AssemblyLoadContext; Reflection",
    "mechanism": "Die JVM bestimmt einen Klassentyp durch Binärnamen und definierenden Loader. Microsoft beschreibt AssemblyLoadContext als Ladescope und stellt ausdrücklich klar, dass dieser keine eigene Sicherheitsgrenze bereitstellt.",
    "experiment": "Eigene harmlose Klassen in getrennten Ladebereichen untersuchen; Namen, reale Typidentität, gemeinsame Schnittstellen und Initialisierungszeitpunkte vergleichen.",
    "oracle": "Akzeptanzentscheidungen folgen echten Typ-/Schnittstellenregeln. Das Sicherheitsmodell beansprucht nur die Isolation, die die gewählte Laufzeit tatsächlich zusagt.",
    "oracle_status": "SUPPLIED",
    "limitations": "Gleichnamige unterschiedliche Typen und ein nicht sicherheitsisolierender Ladescope sind vorgesehenes Verhalten. Daraus allein folgt weder ein Runtimefehler noch eine ausnutzbare Anwendungsschwäche.",
    "sources": [
      "https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-5.html",
      "https://learn.microsoft.com/en-us/dotnet/api/system.runtime.loader.assemblyloadcontext?view=net-10.0"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H37",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Rowhammer: physikalische Speicherannahmen",
    "area": "DRAM; Betriebssystem; Speicherverwaltung",
    "mechanism": "Project Zero dokumentierte 2015, dass wiederholte Speicherzugriffe auf anfälliger DRAM-Hardware benachbarte Bits verändern konnten. Damit kann eine Annahme der Software über unveränderliche Speicherinhalte scheitern, obwohl der fehlerauslösende Prozess keine reguläre Schreibberechtigung dafür besitzt.",
    "experiment": "In einem eigenen Speichermodell gezielte Bitfehler injizieren und prüfen, welche Integritätsinvarianten sie erkennen. Hardwaremodell, Fehlerannahme und tatsächlich beobachteten Effekt getrennt halten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Der historische Nachweis sagt nicht, dass die eigene heutige Hardware betroffen ist. Eine Simulation prüft die Softwareannahme, nicht die Anfälligkeit eines RAM-Moduls.",
    "sources": [
      "https://projectzero.google/2015/03/exploiting-dram-rowhammer-bug-to-gain.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H38",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Reguläre Ausdrücke: gleiche Sprache, anderer Aufwand",
    "area": "Regex; NFA/DFA; Backtracking; RE2",
    "mechanism": "Russ Cox beschreibt den Unterschied zwischen Automatenverfahren und rekursivem Backtracking. Bei geeigneten Mustern kann die Wahl des Verfahrens den Aufwand stark verändern; zusätzliche Sprachmerkmale wie Rückreferenzen beeinflussen, welche Garantien möglich sind.",
    "experiment": "Eigene kleine Ausdrücke mit geometrisch wachsenden, hart begrenzten Eingaben vergleichen. Akzeptiertes Ergebnis, Zeit, Speicher und unterstützte Sprachmerkmale gemeinsam protokollieren.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein langsames Muster in einer lokalen Übung ist kein Beweis eines erreichbaren Dienstfehlers. Unterschiedliche Engines unterstützen nicht dieselbe Sprache.",
    "sources": [
      "https://swtch.com/~rsc/regexp/regexp1.html",
      "https://swtch.com/~rsc/regexp/regexp3.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H39",
    "kind": "H_RESEARCH_FAMILY",
    "title": "XSLT und XPath als eingebettete Programmiersprachen",
    "area": "XML; XSLT; XPath; Dokumentenpipeline",
    "mechanism": "XSLT ist eine Sprache mit eigener Syntax und Semantik für Transformationen; XPath liefert Ausdrücke und Funktionssemantik. Ein als Stylesheet bezeichnetes Artefakt enthält daher ausführbare Transformationslogik.",
    "experiment": "Ein eigenes Dokument durch zwei festgelegte Transformationsschritte führen und Daten, Transformationscode, externe Ressourcenauflösung sowie Ausgabeidentität separat erfassen. Zunächst mit einer vollständig lokalen Ressourcentabelle arbeiten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Die vorgesehene Berechnung ist keine Schwachstelle. Sicherheitsrelevant wird eine verletzte Grenze etwa bei Herkunft, erlaubten Ressourcen oder Ausführungsrechten.",
    "sources": [
      "https://www.w3.org/TR/xslt-30/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H40",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Tabellenformeln und LAMBDA: Berechnung im Dokument",
    "area": "Tabellenkalkulation; Formelsprache; LAMBDA",
    "mechanism": "Microsoft Research erläutert, dass Excel mit LAMBDA benutzerdefinierte und rekursive Formelfunktionen erhält. Tabellenformeln können damit allgemeine Berechnungen ausdrücken; die Dokumentoberfläche verdeckt nicht die Existenz einer Sprache.",
    "experiment": "Eine kleine reine Funktion in einer Tabellenformel und in Python unabhängig berechnen. Eingabewerte, Formeltext, Abhängigkeiten und resultierende Werte als unterschiedliche Belegarten führen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Allgemeine Berechenbarkeit bedeutet weder Systemzugriff noch einen Sandbox-Ausbruch. Die erklärte Formelfähigkeit ist vorgesehenes Produktverhalten.",
    "sources": [
      "https://www.microsoft.com/en-us/research/blog/lambda-the-ultimatae-excel-worksheet-function/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H41",
    "kind": "H_RESEARCH_FAMILY",
    "title": "TeX: Tokenisierung und Makroexpansion",
    "area": "TeX; Makros; Dokumenterzeugung",
    "mechanism": "TeX by Topic beschreibt die Arbeitsweise der TeX-Engine im Detail. Für eine Analyse sind Tokenisierung, Expansion, Gruppierung und Zustandsänderungen eigenständige Schritte; sichtbarer Text und vom Interpreter verarbeitete Token sind verschiedene Ebenen.",
    "experiment": "Ein eigenes kleines Makrobeispiel mit begrenzter Expansion nachvollziehen und Tokenfolge, Makrodefinition sowie Ausgabe gegenüberstellen. Die jeweilige Engine und Konfiguration zum Versuch festhalten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Makroverarbeitung allein ist kein Exploit. Datei- oder Prozesszugriffe hängen von Engine, Konfiguration und erlaubten Funktionen ab und müssen gesondert beurteilt werden.",
    "sources": [
      "https://ctan.org/pkg/texbytopic",
      "https://www.eijkhout.net/tex/tex-by-topic.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H42",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Buildsprachen: Auswertung schon vor dem fertigen Programm",
    "area": "Make; CMake; Buildsystem; Prozesse",
    "mechanism": "GNU Make kann mit eval erneut Makefile-Syntax erzeugen und auswerten. CMake dokumentiert ausdrücklich, dass execute_process bereits während der Konfiguration Prozesse starten kann. Quelltextbeschaffung, Projektkonfiguration und Programmstart sind daher verschiedene Ausführungsgrenzen.",
    "experiment": "Ein eigenes Minimalprojekt mit harmloser Versionsausgabe verwenden und dokumentieren, welche Schritte nur Bytes lesen, welche Konfigurationslogik ausführen und welche Kindprozesse erzeugen. Diese Phasen in HIVE getrennt kennzeichnen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Solches Verhalten ist vorgesehen. Ein Research-Importer darf aus erfolgreichem Herunterladen nicht automatisch die Berechtigung zum Konfigurieren oder Bauen ableiten.",
    "sources": [
      "https://www.gnu.org/software/make/manual/make.pdf",
      "https://cmake.org/cmake/help/latest/command/execute_process.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H43",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Binärkodierung und kanonische Darstellung",
    "area": "CBOR; Binärprotokolle; Signaturen; Normalisierung",
    "mechanism": "RFC 8949 unterscheidet Datenmodell, bevorzugte Serialisierung und deterministische Kodierungsanforderungen. Gleiche fachliche Werte können ohne zusätzliche Festlegung mehr als eine Bytefolge besitzen.",
    "experiment": "Wert, Originalbytes und normalisierte Bytes nebeneinander speichern. Für die verwendete Spezifikation prüfen, welche Darstellung signiert, gehasht, verglichen und später konsumiert wird; zulässige Mehrdeutigkeit ausdrücklich beibehalten.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Abweichende Bytes sind bei manchen Protokollen erlaubt. Erst eine verletzte geforderte Bindung oder eine widersprüchliche Interpretation begründet einen Sicherheitsbefund.",
    "sources": [
      "https://www.rfc-editor.org/rfc/rfc8949.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H44",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Dateiformat-Polyglots und überlappende Grammatiken",
    "area": "PE; PDF; Archive; Formatdetektion",
    "mechanism": "Corkami sammelt formatbezogene Demonstrationen und Dokumentation unter anderem zu PE und PDF. Diese Forschung macht sichtbar, dass Dateiformate und akzeptierte Strukturen präzise untersucht werden müssen, statt allein Dateiendungen zu vertrauen.",
    "experiment": "Mit eigenen harmlosen Minimaldateien die Klassifikation und ausgewählten Datenbereiche zweier Parser vergleichen. Parserurteil, tatsächlich interpretierter Bereich und Endnutzerwirkung getrennt erfassen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Zwei akzeptierende Parser ergeben nicht automatisch eine ausnutzbare Schwachstelle. Historische Beispielbinärdateien sind Forschungsartefakte und kein pauschal ausführbares Lernpaket.",
    "sources": [
      "https://github.com/corkami/pocs"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "H45",
    "kind": "H_RESEARCH_FAMILY",
    "title": "Gleitkomma: Rundung und Sonderwerte als Semantik",
    "area": "IEEE-Gleitkomma; Compiler; Numerik; FFI",
    "mechanism": "Goldbergs Primärarbeit erklärt Rundungsfehler, Sonderwerte und die Wechselwirkung zwischen Gleitkomma und Systementwurf. Reelle Algebra lässt sich nicht ohne Voraussetzungen auf endliche Maschinenzahlen übertragen.",
    "experiment": "Eigene numerische Invarianten gegen eine rationale oder höherpräzise Referenz vergleichen. NaN, vorzeichenbehaftete Null, Rundungsmodus und Übersetzungseinstellungen ausdrücklich in die Fallbeschreibung aufnehmen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Eine numerische Abweichung kann spezifikationskonform sein. Ob sie eine Entscheidung verfälscht oder eine Grenze verletzt, hängt von der Anwendungsinvariante ab.",
    "sources": [
      "https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "NOT_APPLICABLE"
  },
  {
    "id": "X01",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "GDB",
    "area": "Debugger und Laufzeitbeobachtung",
    "mechanism": null,
    "experiment": "Einen eigenen kleinen C-Parser in einer korrekten und einer absichtlich fehlerhaften Längenprüfung kompilieren. Dieselbe Eingabe mit Debugsymbolen durch beide Varianten verfolgen und den ersten abweichenden Wert bestimmen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Eine beobachtete Ausführung deckt andere Pfade nicht ab. Optimierung kann Variablen entfernen; Debugging verändert Timing. Ein Stacktrace allein beweist weder Sicherheitswirkung noch Ursache.",
    "sources": [
      "https://www.sourceware.org/gdb/",
      "https://www.sourceware.org/gdb/current/onlinedocs/gdb.html/Interpreters.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X02",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "LLDB",
    "area": "Debugger und Laufzeitbeobachtung",
    "mechanism": null,
    "experiment": "Ein eigenes C++-Programm verarbeitet eine kurze Folge von Zustandsänderungen. Ein Python-Skript protokolliert an zwei festen Haltepunkten den gleichen Zustand wie ein normaler Referenzlauf.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Python-LLDB-Bindung und LLDB-Build müssen zusammenpassen. Expression Evaluation kann Zielcode ausführen; für Beobachtungsaufträge sind eingeschränkte Abfragen zu wählen. Kein automatischer Beweis der Fehlerfreiheit.",
    "sources": [
      "https://lldb.llvm.org/",
      "https://lldb.llvm.org/use/python-reference.html",
      "https://lldb.llvm.org/python_api.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X03",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Frida",
    "area": "Dynamische Instrumentierung",
    "mechanism": null,
    "experiment": "Eine selbst kompilierte Spielanwendung ruft eine reine Zahlenfunktion auf. Ein festes Beobachtungsskript erfasst Argumente und Rückgaben und vergleicht sie mit einer unabhängig berechneten Tabelle.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Instrumentierung beeinflusst Laufzeit und Timing. Zugriff auf ein Programm bedeutet nicht, dass alle Plattform- oder Schutzgrenzen entfallen. Unbeobachtete Pfade bleiben offen.",
    "sources": [
      "https://frida.re/docs/home/",
      "https://frida.re/docs/javascript-api/",
      "https://github.com/frida/frida"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X04",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "DynamoRIO / WinAFL",
    "area": "Dynamische Instrumentierung und Binärfuzzing",
    "mechanism": null,
    "experiment": "Eine eigene Windows-DLL mit einem kleinen Dateiformatparser als Harness aufrufen. Erst stabilen Reset pro Test zeigen, dann mit einem winzigen eigenen gültigen Korpus prüfen, ob neue Parserzweige erreicht werden.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein falscher Funktionsstart oder unvollständiger Zustandsreset erzeugt irreführende Ergebnisse. Binärinstrumentierung ist kein universeller Ersatz für einen zielgerechten Harness.",
    "sources": [
      "https://github.com/DynamoRIO/dynamorio",
      "https://github.com/googleprojectzero/winafl",
      "https://github.com/googleprojectzero/winafl/blob/master/readme_dr.md"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X05",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Capstone",
    "area": "Disassemblierung",
    "mechanism": null,
    "experiment": "Eine eigene einfache Rechenfunktion für zwei Compileroptimierungen bauen. Den klar abgegrenzten Codeabschnitt dekodieren und das Ergebnis mit dem Compilerlisting vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Falscher Architekturmodus oder Startoffset liefert irreführende Dekodierung. Ein gültiger Befehl beweist weder Erreichbarkeit noch einen Fehler; Code und Daten können verwechselt werden.",
    "sources": [
      "https://github.com/capstone-engine/capstone"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X06",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Unicorn",
    "area": "CPU-Emulation",
    "mechanism": null,
    "experiment": "Die eigene reine Rechenfunktion aus X05 mit explizitem Anfangszustand und begrenzter Schrittzahl emulieren. Ergebnisse gegen die mathematische Referenz und einen nativen Lauf vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "CPU-Emulation bildet Betriebssystem, Loader, Geräte und Systemaufrufe nicht automatisch vollständig ab. Fehler im Umgebungsmodell können echte Abweichungen vortäuschen oder verbergen.",
    "sources": [
      "https://github.com/unicorn-engine/unicorn"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X07",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "LIEF",
    "area": "Binärformate und Metadaten",
    "mechanism": null,
    "experiment": "Drei selbst gebaute Minimalprogramme in verfügbaren Zielformaten vergleichen. Header und Sektionen nur lesen, Größen-/Offsetbeziehungen prüfen und mit den jeweiligen nativen Formatwerkzeugen abgleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Dateimetadaten erklären nicht das gesamte Laufzeitverhalten. LIEF Extended ist gesondert ausgewiesen; dessen Features sind nicht pauschal Teil des freien Projektkerns. Parser können ebenfalls Fehler enthalten.",
    "sources": [
      "https://lief.re/doc/latest/intro.html",
      "https://github.com/lief-project/LIEF"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X08",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "LibAFL",
    "area": "Individuelle Fuzzing-Harnesses",
    "mechanism": null,
    "experiment": "Für einen eigenen Mini-Parser dieselben Seeds und dasselbe Zeitbudget einmal mit Byte-Mutation und einmal mit strukturierter Eingabe verwenden. Erreichte sinnvolle Zustände und reproduzierbare Fehler vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "LibAFL ist eine Bibliothek, kein fertiger Alles-Scanner. Harness, Orakel und Reset bestimmen die Aussagekraft. Backend- und Toolchain-Anforderungen unterscheiden sich.",
    "sources": [
      "https://github.com/AFLplusplus/LibAFL"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X09",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "syzkaller",
    "area": "Kernel- und Systemaufruftests",
    "mechanism": null,
    "experiment": "In einer eigenen wegwerfbaren lokalen Linux-VM einen eng begrenzten Satz einfacher Schnittstellen untersuchen. Zuerst bekannte Testfälle und Reset prüfen; danach einen kurzen Lauf und einen separat gestarteten Replay vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Setup- und Laufzeitaufwand sind erheblich. Kernelberichte können durch Konfiguration oder Harness beeinflusst sein; fehlende Reproduktion bleibt unbestätigt. Das ist keine Aufgabe für den normalen Arbeitskernel.",
    "sources": [
      "https://github.com/google/syzkaller",
      "https://github.com/google/syzkaller/blob/master/docs/linux/setup.md"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X10",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Linux KASAN / KCSAN",
    "area": "Kernel-Speicher- und Nebenläufigkeitsbeobachtung",
    "mechanism": null,
    "experiment": "In einer eigenen VM die mit der gewählten Kernelrevision gelieferten Selbsttests nutzen. Einen bekannten positiven Test und einen passenden unauffälligen Kontrolllauf unter derselben Konfiguration protokollieren.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Dynamische Beobachtung umfasst nur ausgeführte Pfade. KCSAN sampelt und kann Rennen verpassen. Modus, Architektur und ausgeschlossene Instrumentierung beeinflussen die Abdeckung.",
    "sources": [
      "https://docs.kernel.org/dev-tools/kasan.html",
      "https://docs.kernel.org/dev-tools/kcsan.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X11",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "QEMU: virtuelle Geräte fuzz testen",
    "area": "Emulation und Gerätezustände",
    "mechanism": null,
    "experiment": "Ein dokumentiertes kleines Geräte-Testziel lokal mit wenigen eigenen oder projektseitigen Seeds ausführen. Identische Eingabe zweimal nach vollständigem Reset vergleichen und Zustandsreste sichtbar machen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "In-Process-Fuzzing erfordert zuverlässigen Reset. Ein Neustart des emulierten Gasts setzt laut Doku nicht bei jedem Gerät automatisch allen Zustand zurück. Gerätemodell-Abdeckung begrenzt die Aussage.",
    "sources": [
      "https://www.qemu.org/docs/master/devel/testing/fuzzing.html"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X12",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Jazzer",
    "area": "JVM-Fuzzing",
    "mechanism": null,
    "experiment": "Einen eigenen Encoder/Decoder mit einer Roundtrip-Eigenschaft testen; zusätzlich eine unabhängige Referenz für Randfälle einsetzen. Erwartete Ablehnungen ungültiger Daten ausdrücklich von unerwarteten Ausnahmen trennen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "JVM-Speichersicherheit verhindert nicht alle Logik-, Ressourcen- oder JNI-Fehler. Ein ungefangener Fehler kann auch ein schlechtes Testorakel sein. Native Komponenten benötigen passende zusätzliche Beobachtung.",
    "sources": [
      "https://github.com/CodeIntelligenceTesting/jazzer"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X13",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "SharpFuzz",
    "area": "Fuzzing für .NET",
    "mechanism": null,
    "experiment": "Einen eigenen C#-Parser für ein winziges Textformat instrumentieren. Gültige Seeds, erwartete Formatfehler und eine absichtlich verletzte Längeninvariante getrennt testen und den reduzierten Fall nativ wiederholen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Erwartete Formatfehler sind keine automatisch relevanten Funde. Ein unterschiedliches Backend kann andere Eigenschaften beobachten; native Bibliotheken und Zustandsreset bleiben zusätzliche Aufgaben.",
    "sources": [
      "https://github.com/Metalnem/sharpfuzz"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X14",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Hypothesis",
    "area": "Eigenschafts- und Zustandsmodelle",
    "mechanism": null,
    "experiment": "Eine eigene kleine Warteschlange mit einem einfachen Listenmodell vergleichen. Aktionen wie Einfügen, Entnehmen und Zurücksetzen erzeugen lassen; eine bewusst fehlerhafte und eine reparierte Variante dienen als positive und negative Kontrolle.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Das Referenzmodell kann denselben Denkfehler enthalten wie das Ziel. Tests decken nicht alle möglichen Eingaben ab. Ein kleineres Beispiel ist nicht zwangsläufig das global kleinste.",
    "sources": [
      "https://hypothesis.readthedocs.io/en/latest/stateful.html",
      "https://github.com/HypothesisWorks/hypothesis",
      "https://hypothesis.readthedocs.io/en/latest/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X15",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Tree-sitter",
    "area": "Syntaxbäume und Code-Navigation",
    "mechanism": null,
    "experiment": "Ein eigenes kleines Mehrsprachenprojekt strukturieren: Funktionsdefinitionen, Aufrufe und Fehlerknoten abfragen. Die Treffer gegen manuell markierte Beispiele einschließlich gleichnamiger Funktionen und Syntaxfehler prüfen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Syntax ist noch keine vollständige Typauflösung, Datenflussanalyse oder Erreichbarkeitsaussage. Bindings und Grammatiken unterscheiden sich im Reifegrad und in der Lizenz.",
    "sources": [
      "https://tree-sitter.github.io/tree-sitter/",
      "https://github.com/tree-sitter/tree-sitter"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X16",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Joern",
    "area": "Codegraphen und Datenfluss",
    "mechanism": null,
    "experiment": "In eigenem Beispielcode eine Eingabe durch mehrere Funktionen zu einer Längenentscheidung verfolgen. Eine tatsächlich erreichbare und eine durch eine Bedingung ausgeschlossene Variante mit derselben Query vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Statische Pfade können überapproximieren. Unvollständige Bibliothekssemantik, dynamische Aufrufe und fehlende Typinformation begrenzen Aussagen. Ein Flusspfad ist ein Kandidat, kein bestätigter Fehler.",
    "sources": [
      "https://docs.joern.io/",
      "https://docs.joern.io/installation/",
      "https://github.com/joernio/joern"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X17",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "CBMC",
    "area": "Begrenzte Modellprüfung",
    "mechanism": null,
    "experiment": "Eine eigene kleine Ringpufferfunktion mit symbolischen Längen modellieren. Die Invariante für einen expliziten Eingabebereich und Schleifenbound prüfen; fehlerhafte und korrigierte Variante vergleichen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Ein Bound ist eine Modellgrenze. Ohne ausreichendes Entfalten beziehungsweise passende Unwinding-Prüfung ist eine Aussage nicht auf beliebige Ausführungen übertragbar. Umgebungsstubs sind Teil der Annahmen.",
    "sources": [
      "https://github.com/diffblue/cbmc"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X18",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "KLEE",
    "area": "Symbolische Ausführung",
    "mechanism": null,
    "experiment": "Eine eigene kleine Entscheidungsfunktion mit wenigen symbolischen Eingabebytes untersuchen. Die erzeugten Fälle anschließend gegen das normale native Programm und eine Referenztabelle laufen lassen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Pfadexplosion, Solvergrenzen und unvollständige externe Modelle begrenzen die Suche. Nicht explorierte oder abgebrochene Pfade sind keine Beweise für Fehlerfreiheit.",
    "sources": [
      "https://klee-se.org/docs/",
      "https://github.com/klee/klee",
      "https://klee-se.org/tutorials/testing-function/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X19",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Alive2",
    "area": "Compiler-Transformationsprüfung",
    "mechanism": null,
    "experiment": "Zwei eigene kleine LLVM-IR-Funktionen mit einer angeblichen Rechenvereinfachung vergleichen. Eine korrekte und eine bei einem Randfall falsche Transformation liefern positive/negative Kontrollen.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Das Projekt warnt ausdrücklich vor nicht unterstützten interprozeduralen Transformationen und möglichen falschen Gegenbeispielen dabei. Unterstützter IR-Umfang, Schleifen und Solverbudgets begrenzen die Aussage.",
    "sources": [
      "https://github.com/AliveToolkit/alive2"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  },
  {
    "id": "X20",
    "kind": "X_GENERAL_ANALYSIS",
    "title": "Lean 4",
    "area": "Formale Spezifikation und Beweise",
    "mechanism": null,
    "experiment": "Ein kleines eigenes Zustandsmodell mit begrenztem Zähler formulieren. Beweisen, dass jede zulässige Transition die Bereichsinvariante erhält; danach eine falsche Transition einführen und das verbleibende Beweisziel dokumentieren.",
    "oracle": null,
    "oracle_status": "UNSPECIFIED",
    "limitations": "Der Beweis gilt für die formulierte Aussage und ihre Annahmen. Die Verbindung zu einer konkreten C-/Rust-/JVM-Implementierung muss separat hergestellt werden; zugelassene Beweislücken dürfen nicht als Beweis gelten.",
    "sources": [
      "https://github.com/leanprover/lean4",
      "https://lean-lang.org/doc/reference/latest/",
      "https://lean-lang.org/install/"
    ],
    "manifest_status": "RESEARCHED_NOT_MIRRORED",
    "manifest_checked_on": "2026-12-19",
    "installed_in_manifest": "UNKNOWN"
  }
].map(Object.freeze));
