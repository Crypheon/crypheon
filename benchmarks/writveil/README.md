# Writveil print desk

Crypheon created this starter. Its generator, grader, instructions and sample run record use [Apache-2.0](../../LICENSE).

How many labels does a print desk need for its confirmed workshops? The model gets a booking sheet and a packing guide. Each seed changes the figures.

This public practice benchmark tests one kind of file-based work. Its score applies to the print-desk cases. The full Writveil build contains 1,086 tasks and has a separate evaluation.

[Download the project ZIP](https://github.com/Crypheon/crypheon/archive/refs/heads/main.zip) and extract it, or clone the repository. The script and these instructions live together in `benchmarks/writveil/`.

## Measured run

Gemma 4 26B-A4B (Q4_0) answered **5 of 5** print orders correctly. The case seeds were 17 through 21, one request per case, temperature 0 and a limit of 1,536 completion tokens. To repeat the run below, set `--cases 5 --seed 17`. [Google weights revision](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf/tree/d1c082be9cf3c8a514acf63b8761f4b41935842e)

## Run ten cases

Use Python 3.8+ and an OpenAI-compatible model server on your machine. From the project root, run:

```sh
cd benchmarks/writveil
python3 writveil.py run --model YOUR_LOCAL_MODEL_ID --port 8080 --cases 10 --seed 17
```

Replace `YOUR_LOCAL_MODEL_ID` and the port with your server’s settings. The runner sends one request per case to `127.0.0.1`, with temperature 0 and a limit of 1,536 completion tokens. It reports the number right out of ten. To compare two models, use the same seeds and case count for both.

## Try one by hand

No model server is needed for this path. From `benchmarks/writveil`, run:

```sh
python3 writveil.py prepare case --seed 17
```

Give your model a copy of the three files in `case/` and ask it to follow `REQUEST.md`. Keep the original folder for grading. Run the following command and paste its reply:

```sh
python3 writveil.py grade case
```

To grade a saved reply, add `--answer-file reply.txt`. The grader recalculates the total from the public files. It prints `right` or `wrong`, `abstained` for `PASS`, or `no_answer` for a blank reply.
