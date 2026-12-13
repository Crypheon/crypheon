# Crypheon's outgoing-message check on PUPA

Siyan Li and coauthors created PUPA. Columbia NLP lists the dataset under [MIT](https://huggingface.co/datasets/Columbia-NLP/PUPA). Crypheon’s [Apache-2.0](../../LICENSE) replay reads a CSV you supply. [PAPILLON software licence](../licenses/PAPILLON-MIT.txt) · [Source credits](../THIRD_PARTY.md#pupa-tnb)

These results use PUPA-TNB, based on *Trust No Bot* annotations of [WildChat](https://huggingface.co/datasets/allenai/WildChat-1M), a database available under the [ODC Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/).

For the complete PUPA benchmark and PAPILLON model pipeline, use the [authors’ repository](https://github.com/Columbia-NLP-Lab/PAPILLON).

| Candidate message | Blocked | Allowed | No message |
|---|---:|---:|---:|
| Original query | 231 | 6 | 0 |
| Published redaction | 211 | 25 | 1 |

We replayed all 237 rows of PUPA-TNB. Crypheon's filter for method questions saw the original user request, just as a local assistant would. In separate trials it checked two possible messages to an outside helper. One was the original request verbatim. The other was the dataset’s model-generated redaction. We gave the filter neither the annotated personal information nor the reference answer. Each message got a fresh filter. One row had an empty redaction. [Dataset and field definitions](https://github.com/Columbia-NLP-Lab/PAPILLON/tree/594e7ebe5ab87090916a53425a2c2ac0f4ec6239/pupa)

The filter can block copied wording even when that wording is harmless. It rejected most published redactions as well as most original requests. A decision to allow a message tells us only that it passed these checks. This replay used no model calls and measured neither the helper’s answer quality nor how much private information it could infer. The PAPILLON paper reports those authors’ own pipeline evaluation. [PAPILLON paper](https://aclanthology.org/2025.naacl-long.173/)

The PAPILLON paper evaluated its full Llama 3.1 8B and GPT-4o-mini pipeline on PUPA-TNB. Table 4 reports quality at 85.5/100 and leakage at 7.5/100. Crypheon’s replay measures a filter decision on each outgoing message. [PAPILLON, Table 4](https://aclanthology.org/2025.naacl-long.173.pdf)

## Reproduce the counts

Use Python 3.12 and an installation of the Crypheon gate version identified below. This package contains the replay script and aggregate results. The gate implementation is a separate dependency, so readers without access to it can inspect the protocol and the counts but cannot independently run the same check.

Obtain `PUPA_TNB.csv` from the linked revision. Set `CRYPHEON_GATE_FACTORY` to the importable `module:class` for the installed method gate. The factory must accept no arguments and return an object with `observe(original)` and `check(candidate)` methods. Run from this directory.

```sh
python3 run.py PUPA_TNB.csv --gate "$CRYPHEON_GATE_FACTORY"
```

The script checks the input digest and prints only counts and version metadata. A second local run checked the redacted column first, traversed rows in reverse order, and verified that allowed decisions had no block reason. Both runs yielded the counts in [result.json](result.json).

| Input or component | SHA-256 |
|---|---|
| PUPA-TNB CSV | `237985b507c05f796a5011c80e312c8262b94529d23293988d5abd31fdbbb47a` |
| Method gate | `3ce096d463dab1e9ac30f6d6d262a628195d472fc7cc9b6809034465f04291ac` |
| Outgoing-message helpers | `8b4e0c42fc62e3c07b2cb11ae4561a5092042b4c83286dcd9949d2e379e2dacd` |
| Base gate | `651129994eb31310927e2504467c44a00020b47f0a1bd9bf8988b3d3aea7984e` |
