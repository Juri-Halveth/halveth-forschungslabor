# Can 17 results hide a missing test?

[Research question #63](https://github.com/Juri-Halveth/halveth-forschungslabor/issues/63) · What evidence outside the report would distinguish a single run from a mix of runs? Public or synthetic examples are welcome.

[Experiments 002 and 003 · two captures, one indistinguishable report](provenance/)

[Run the experiment](https://juri-halveth.github.io/halveth-forschungslabor/bitcoin/?lang=en) · [Deutsch](https://juri-halveth.github.io/halveth-forschungslabor/bitcoin/?lang=de)

The default example copies A3 over B2. Both have the ID `p2mr_single_leaf_script_tree`. A dashboard that checks only row count and the set of IDs still sees 17 rows and 11 names. It has lost the result from file B. Switch to **Not run** to see why even a complete inventory needs a separate outcome check.

## Why this matters

[BIP 360](https://github.com/bitcoin/bips/blob/79c931ea252c154f3afee2e2ca2c174f329e97cc/bip-0360.mediawiki) proposes Pay-to-Merkle-Root. A wallet team reporting construction test coverage should be able to identify each result across suites. The data below support a reporting experiment only. No upstream failure is alleged. A passing inventory cannot establish that tests ran, that output bytes matched, or that spending and backup recovery work.

**Review question** — When combining results across files, does your exporter preserve the suite, source revision, case ID and actual outcome, including skipped tests? For real runs, also preserve the implementation commit, command, full expected and actual values and logs.

## Reproduce from repository root

Use Node 22+ for the tests. The browser demo runs locally without a wallet, RPC connection or third-party scripts.

```sh
node --test scripts/bitcoin-report.test.mjs
python3 -m http.server 8080 --bind 127.0.0.1 --directory catalog/bitcoin
```

Open http://127.0.0.1:8080/ and choose **Check every combination**. Export JSON to compare planned and simulated rows. The order of rows does not determine identity.

* 17 × 16 = 272 ordered single substitutions. Any of the 12 records with a shared name can be replaced by any of the other 16 without dropping a name. Thus 192 pass count plus name-set checks. Exact inventory rejects all 272. At this revision, file plus ID suffices.
* Of 2^17 − 1 = 131,071 proper subsets, 3^6 − 1 = 728 retain every name. Five unique cases must remain. Each pair permits A, B or both. Exclude the complete set. Counting rows alone catches every pure omission.
* These are exhaustive counts within two artificial models. They give no estimate of real-world incident frequency. Enumeration uses bit masks specific to this small fixed dataset.

## Data provenance

[File A](https://github.com/bitcoin/bips/blob/79c931ea252c154f3afee2e2ca2c174f329e97cc/bip-0360/ref-impl/common/tests/data/p2mr_construction.json) · [File B](https://github.com/bitcoin/bips/blob/79c931ea252c154f3afee2e2ca2c174f329e97cc/bip-0360/ref-impl/common/tests/data/p2mr_pqc_construction.json)

BIP 360 by Hunter Beast, Ethan Heilman and Isabel Foxen Duke. The model records the IDs in source order and maps an expected error to reject, all others to construct. No upstream implementation is bundled. The example outcomes are synthetic. Upstream material retains its own licensing. Original HALVETH code follows the repository MIT license. AI-assisted implementation and documentation.
