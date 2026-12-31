# Can the final report establish who ran a test?

[Research question #63](https://github.com/Juri-Halveth/halveth-forschungslabor/issues/63) · What evidence outside the report would distinguish a single run from a mix of runs? Public or synthetic examples are welcome.

Two Python processes run the same 17 public construction fixtures. Each checks and records the same computed object. The Node runner keeps X in memory, mixes records from X and Y, and compares each candidate with X by revision, file and case ID. The first six names common to both files are separate cases. Run identifiers are local labels. Session UUIDs are observations, not signatures.

## Reproduce from repository root

Use Node 24.22.1 or later in the 24 series and Python 3.11+. No npm install, wallet, network or chain download. Python defaults to python on Windows and python3 elsewhere. Set PYTHON to override. Leave HALVETH_CAPTURE_DIR unset for a fresh results directory.

    node catalog/bitcoin/provenance/run.mjs
    node --test scripts/bitcoin-report.test.mjs

Open the printed results directory under catalog/bitcoin/provenance. The original captured records in capture-X.json and capture-Y.json include measured outputs. Compare relabeled.json and rewritten.json with capture-X.json. report.json contains all verdicts. The CI test uses an empty temporary folder. Outputs are local and excluded from Git.

## Reading report.json

Each check builds on the previous one. `inventory` requires each planned identity exactly once. `match` also requires the expected outcome categories. `fixedX` additionally requires every run label to be X. `equalsCaptureX` compares all fields by identity, independent of order. A skipped case retains its identity and fails at `match`. A missing case already fails at `inventory`. Older reports used `inventory` for the combined check. Regenerate those reports before comparing the fields.

## Expected results and limits

* Each process returns 14 constructions and 3 expected input rejections. Both share one implementation and input set. They do not independently validate Bitcoin Core.
* Of 131,072 binary assignments, 131,070 mix sources. Inventory accepts every mixture. Uniform labels admit only two assignments. Fixed X admits one. Only the label combinations are exhaustively enumerated.
* Eleven scenarios also compare every field against the retained X records. Relabeling the run leaves a session mismatch. After replacing both labels on identical deterministic values, the serialized report equals X byte for byte. Equality cannot distinguish these two histories. Independent capture records would be required to support a stronger claim.
* A mixed report can be legitimate. This experiment evaluates a specific claim that all records belong to one selected run. No signature, transaction spending, consensus, wallet or mainnet behavior is tested.

## Deutsch

Bei einem übersprungenen Fall bleibt der Bestand vollständig (`inventory`). Die Ergebniskategorie weicht ab (`match`). Fehlt die Zeile ganz, scheitert bereits die Bestandsprüfung. Ältere Berichte fassen beide Prüfungen unter `inventory` zusammen. Für Vergleiche bitte neu erzeugen.

Zwei Prozesse führen denselben Prüfer aus. Der Vergleich mit X erkennt einen veränderten Messwert und eine fremde Sitzungskennung. Bei gleichen Messwerten und vollständig angeglichenen Kennungen bleibt kein Unterschied im Bericht. Die grüne letzte Zeile zeigt die Grenze der Aussagekraft. Die 131.072 Kombinationen entstehen aus zwei Aufnahmen. Sie messen keine reale Fehlerhäufigkeit.

## Sources and review

[Public input files](https://github.com/bitcoin/bips/tree/79c931ea252c154f3afee2e2ca2c174f329e97cc/bip-0360/ref-impl/common/tests/data) · [BIP 360 attribution](NOTICE.txt) · [Bitcoin Core test address codec](https://github.com/bitcoin/bitcoin/blob/f0de87f040621468b956f01f526a43a010310501/test/functional/test_framework/segwit_addr.py) · [Codec license](COPYING-Core.txt). Preserve original bytes for the pinned fixtures and codec. Original research code under the repository MIT license. AI-assisted implementation.

**Review question** — What independently retained evidence would let your team distinguish the two histories? State which recorder you trust and which observation would disprove your claim.
