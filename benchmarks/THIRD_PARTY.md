# Benchmark credits and licences

Crypheon’s Writveil starter, replay scripts and run records use [Apache-2.0](../LICENSE). The external datasets, upstream evaluation programs and model weights are separate downloads. Each original publisher sets the terms for its own material.

The directory links to [PrivacyLens by SALT Lab](https://salt-nlp.github.io/PrivacyLens/), [DocFinQA by Kensho](https://huggingface.co/datasets/kensho/DocFinQA) and [GDPval by OpenAI](https://openai.com/index/gdpval/). No data or code from those projects is included here.

## FinQA

Zhiyu Chen and coauthors, *FinQA: A Dataset of Numerical Reasoning over Financial Data*, EMNLP 2021. Crypheon selected five questions from the public development split and reported aggregate outcomes. Users supply the original `dev.json` file. [Paper](https://aclanthology.org/2021.emnlp-main.300/) · [Data revision](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/dataset/dev.json)

- The authors license the FinQA dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reports came from FinTabNet, as described in section 8 of the paper. [Authors’ licence statement](https://finqasite.github.io/about.html) · [Report provenance](https://aclanthology.org/2021.emnlp-main.300.pdf#page=9)
- The authors’ software uses MIT, copyright © 2021 Zhiyu Chen. [Original licence](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/LICENSE) · [Local copy](licenses/FinQA-software-MIT.txt)

## PUPA-TNB

Siyan Li and coauthors introduced PUPA in *PAPILLON: Privacy Preservation from Internet-based and Local Language Model Ensembles*, NAACL 2025. Crypheon checked the original requests and published rewrites in the TNB split and reported aggregate filter decisions. Users supply the original `PUPA_TNB.csv` file. [Paper](https://aclanthology.org/2025.naacl-long.173/) · [Data revision](https://github.com/Columbia-NLP-Lab/PAPILLON/tree/594e7ebe5ab87090916a53425a2c2ac0f4ec6239/pupa)

- Columbia NLP lists PUPA under MIT on its [dataset card](https://huggingface.co/datasets/Columbia-NLP/PUPA). The PAPILLON software uses MIT, copyright © 2024 Siyan Li (Sylvia). [Original licence](https://github.com/Columbia-NLP-Lab/PAPILLON/blob/594e7ebe5ab87090916a53425a2c2ac0f4ec6239/LICENSE) · [Local copy](licenses/PAPILLON-MIT.txt)
- The TNB split uses annotations from Mireshghallah and coauthors’ [Trust No Bot](https://github.com/mireshghallah/ChatGPT-personal-disclosures). The results draw on [WildChat](https://huggingface.co/datasets/allenai/WildChat-1M) by Zhao and coauthors, available under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). That licence covers the database. Individual conversations may carry additional rights.
