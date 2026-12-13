# FinQA finance check

Zhiyu Chen and coauthors created FinQA. They publish its dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and their software under [MIT](../licenses/FinQA-software-MIT.txt). Crypheon’s [Apache-2.0](../../LICENSE) replay reads a copy of the development file you supply. [Dataset terms](https://finqasite.github.io/about.html) · [Source credits](../THIRD_PARTY.md#finqa)

This five-question check uses the public **development** split of FinQA. It asks a single Gemma 4 26B-A4B model to read the financial report and answer directly. Each document is provided in full. There is no outside helper. [FinQA paper](https://aclanthology.org/2021.emnlp-main.300/)

## Measured run

None of the five replies contained a final answer in the requested format. With the 1,536-token cap, the scorer recorded **0 correct, 0 wrong and 5 no answer**. This describes one small direct-answer run on Gemma. [Run record](result.json)

## Run it

Use Python 3.12. Download `dataset/dev.json` from the pinned FinQA release. To repeat inference, serve Google's Q4_0 weights with the native chat template at a local OpenAI-compatible endpoint under the model alias `gemma-4-26b-a4b-q4`. The measured weights file has SHA-256 `3eca3b8f6d7baf218a7dd6bba5fb59a56ee25fe2d567b6f5f589b4f697eca51d`. [Dataset revision](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/dataset/dev.json) · [Model revision](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf/tree/d1c082be9cf3c8a514acf63b8761f4b41935842e)

```sh
python3 run.py dev.json
python3 run.py dev.json --port 8082
```

The first command verifies the data and selection offline. The second runs five requests on loopback and prints aggregate counts. It aborts on a server error. The ordered sample is fixed by sorting all 883 eligible rows by ID, shuffling with Python seed 7, and taking five from the end in reverse order. Every request uses seed 7, temperature 0, and a 1,536-token output cap. The exact system and user message formats are in [run.py](run.py).

## Scoring

All five reference answers are numeric. The scorer uses the value on the last marked answer line and counts a missing line as no answer. It accepts a direct absolute difference up to 10⁻⁹. For nonzero references, it also accepts a relative difference up to 0.2% with the prediction unchanged, multiplied by 100 or divided by 100. That scale allowance applies to every item. The original paper reports 61.24% execution accuracy for FinQANet (RoBERTa-large) across its test set. That score evaluates programs. Our five-question check evaluates final numbers on the development set. [FinQA, Table 2](https://aclanthology.org/2021.emnlp-main.300.pdf)

An offline comparison with the evaluation harness matched all five IDs, both messages for each item, and all 560 parser and grading checks on the selected references.
