# SPDX-License-Identifier: Apache-2.0
"""Run the public Writveil print-desk practice benchmark. Requires Python 3.8+."""

import argparse
import csv
import http.client
import json
import random
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


REQUEST = """# Print desk request

How many labels should we print for the confirmed workshops?

The booking sheet gives the number of kits for each workshop. The packing
guide gives the labels per kit for each kit style. Leave provisional bookings
out of the total. Count labels across all confirmed workshops.

Reply with just the total as a whole number, using digits without commas.
To decline, reply PASS.
"""


def write_rows(path, headings, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(rows)


def prepare(folder, seed):
    rng = random.Random(seed)
    styles = ["card", "folio", "tube"]
    rules = list(zip(styles, rng.sample(range(2, 9), len(styles))))
    bookings = []
    for number, (style, status) in enumerate(
        zip(styles + styles, ["confirmed"] * 4 + ["provisional"] * 2), 1
    ):
        bookings.append((f"Workshop {number}", style, status, rng.randint(4, 28)))
    rng.shuffle(bookings)
    folder.mkdir()
    (folder / "REQUEST.md").write_text(REQUEST, encoding="utf-8")
    write_rows(folder / "bookings.csv", ["workshop", "kit_style", "status", "kits"], bookings)
    write_rows(folder / "packing-guide.csv", ["kit_style", "labels_per_kit"], rules)


def grade(folder, reply):
    with (folder / "packing-guide.csv").open(encoding="utf-8", newline="") as guide:
        labels = {row["kit_style"]: int(row["labels_per_kit"]) for row in csv.DictReader(guide)}
    with (folder / "bookings.csv").open(encoding="utf-8", newline="") as bookings:
        total = sum(
            int(row["kits"]) * labels[row["kit_style"]]
            for row in csv.DictReader(bookings) if row["status"] == "confirmed"
        )
    answer = reply.strip()
    if not answer:
        return "no_answer"
    if answer.upper() == "PASS":
        return "abstained"
    if re.fullmatch(r"[0-9]+", answer) and (answer.lstrip("0") or "0") == str(total):
        return "right"
    return "wrong"


def ask_local_model(folder, model, port):
    files = ("REQUEST.md", "bookings.csv", "packing-guide.csv")
    prompt = "\n\n".join(f"{name}\n{(folder / name).read_text(encoding='utf-8')}" for name in files)
    request = {"model": model, "messages": [{"role": "user", "content": prompt}],
               "temperature": 0, "max_tokens": 1536}
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=180)
    try:
        connection.request("POST", "/v1/chat/completions", json.dumps(request), {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Local model server returned HTTP {response.status}. Check its model ID and port.")
        message = json.load(response)["choices"][0]["message"]
        answer = message["content"]
        if not isinstance(answer, str):
            raise ValueError("The local model did not return plain text.")
        return answer
    finally:
        connection.close()


def run_batch(model, port, seed, count):
    if count < 1:
        raise ValueError("Choose at least one case.")
    counts = dict.fromkeys(("right", "wrong", "no_answer", "abstained"), 0)
    with TemporaryDirectory() as work:
        for offset in range(count):
            case_seed = seed + offset
            folder = Path(work) / str(case_seed)
            prepare(folder, case_seed)
            outcome = grade(folder, ask_local_model(folder, model, port))
            counts[outcome] += 1
            print(f"seed {case_seed}: {outcome}", flush=True)
    print(f"{model} | print desk | {counts['right']}/{count} right ({100 * counts['right'] / count:.1f}%)")
    print(" | ".join(f"{key}={value}" for key, value in counts.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("prepare", help="create a fresh three-file practice case")
    create.add_argument("folder", type=Path, help="new directory for the solver's files")
    create.add_argument("--seed", type=int, default=17)
    score = commands.add_parser("grade", help="grade the solver's plain-text reply")
    score.add_argument("folder", type=Path)
    score.add_argument("--answer-file", type=Path, help="read a saved reply instead of standard input")
    run = commands.add_parser("run", help="score a batch with a model served on this machine")
    run.add_argument("--model", required=True, help="model ID advertised by your OpenAI-compatible server")
    run.add_argument("--port", type=int, default=8080, help="local HTTP server port (default 8080)")
    run.add_argument("--seed", type=int, default=17, help="first case seed (default 17)")
    run.add_argument("--cases", type=int, default=10, help="number of consecutive case seeds (default 10)")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.folder, args.seed)
            print(f"Case ready in {args.folder} (seed {args.seed}). Give all three files to the solver.")
            return
        if args.command == "run":
            run_batch(args.model, args.port, args.seed, args.cases)
            return
        if args.answer_file:
            answer = args.answer_file.read_text(encoding="utf-8")
        elif sys.stdin.isatty():
            answer = input("Solver's reply: ")
        else:
            answer = sys.stdin.read()
        print(grade(args.folder, answer))
    except (OSError, ValueError, KeyError, IndexError, TypeError, http.client.HTTPException) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
