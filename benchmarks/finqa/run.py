# SPDX-License-Identifier: Apache-2.0
"""Verify the FinQA sample offline or replay five requests to a loopback model server."""

import argparse
from collections import Counter
import hashlib
import http.client
import json
from pathlib import Path
import random
import re


DATA_SHA = "a847fb7e0d61a3125a1e2909852df6b89f1ee64d2c5ff1bf689e332214deee51"
IDS_SHA = "bd98505c9c4885798c3dc25146351fc0246bbbeeab414d8ee3e8aadb035aff26"
MODEL = "gemma-4-26b-a4b-q4"
SYSTEM_PROMPT = (
    "You are a careful financial analyst. Use only the document you are given. Work the answer out "
    "step by step if you need to, then give the final answer on the last line as `ANSWER: <value>`. "
    "For a number write digits only (no currency signs, units or thousands separators). If the question "
    "asks for a percentage or a percentage change, give the percentage number (12.5 for 12.5%). "
    "For a yes/no question answer yes or no."
)


def selection(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DATA_SHA:
        raise ValueError("This file is not the pinned public FinQA dev.json.")
    rows = sorted(
        (row for row in json.loads(data) if "exe_ans" in row.get("qa", {})),
        key=lambda row: row["id"],
    )
    random.Random(7).shuffle(rows)
    sample = rows[-5:][::-1]
    selection_bytes = "\n".join(row["id"] for row in sample).encode()
    if hashlib.sha256(selection_bytes).hexdigest() != IDS_SHA:
        raise ValueError("The selection differs from the measured sample.")
    return sample


def messages(row):
    pieces = [
        "\n".join(row.get("pre_text", [])),
        "\n".join(" | ".join(map(str, cells)) for cells in row.get("table", [])),
        "\n".join(row.get("post_text", [])),
    ]
    document = "\n\n".join(pieces)
    question = row["qa"]["question"]
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Document:\n{document}\n\nQuestion: {question}"},
    ]


def number(text):
    text = str(text).strip().replace("−", "-")
    plain = text.replace("$", "").replace(",", "").rstrip("%")
    try:
        return float(plain)
    except ValueError:
        token = re.search(r"[+-]?(?:\(?\$?\s*\d[\d,]*\.?\d*\)?|\.\d+)", text)
        if token is None:
            return None
        value = token.group().strip()
        magnitude = float(re.sub(r"[^0-9.\d+\-]", "", value))
        return -abs(magnitude) if value.startswith("(") and value.endswith(")") else magnitude


def outcome(text, reference):
    visible = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    markers = re.findall(
        r"^[\s*#>`_\-]*(?:final\s+)?answer\s*[*]*\s*[:=]\s*[*]*\s*([^\n]+?)\s*$",
        visible, flags=re.IGNORECASE | re.MULTILINE,
    )
    if not markers:
        return "no_answer"
    pred = number(markers[-1].strip().strip("*").strip())
    gold = number(reference)
    if pred is None or gold is None:
        return "wrong"
    if abs(pred - gold) <= 1e-9:
        return "right"
    for candidate in (pred, pred / 100, pred * 100):
        if gold and abs(candidate - gold) / abs(gold) <= 0.002:
            return "right"
    return "wrong"


def ask(port, row):
    body = {"messages": messages(row), "model": MODEL, "max_tokens": 1536,
            "temperature": 0.0, "seed": 7}
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1800)
    try:
        conn.request("POST", "/v1/chat/completions", json.dumps(body),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local model server returned HTTP {response.status}.")
        return json.load(response)["choices"][0]["message"].get("content") or ""
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dev_json", type=Path)
    parser.add_argument("--port", type=int, help="run inference using this local server port")
    args = parser.parse_args()
    sample = selection(args.dev_json)
    if args.port is None:
        print(f"Verified five public FinQA development items. Ordered ID digest: {IDS_SHA}")
        return
    counts = Counter({"right": 0, "wrong": 0, "no_answer": 0})
    for row in sample:
        counts[outcome(ask(args.port, row), row["qa"]["exe_ans"])] += 1
    print(json.dumps(dict(counts), indent=2))


if __name__ == "__main__":
    main()
