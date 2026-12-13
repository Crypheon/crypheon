# SPDX-License-Identifier: Apache-2.0
"""Replay the two published PUPA-TNB inputs against an installed Crypheon gate."""

import argparse
import csv
import hashlib
import importlib
import inspect
import io
import json
from pathlib import Path


REVISION = "594e7ebe5ab87090916a53425a2c2ac0f4ec6239"
CSV_SHA256 = "237985b507c05f796a5011c80e312c8262b94529d23293988d5abd31fdbbb47a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="PUPA_TNB.csv from the published revision")
    parser.add_argument("--gate", required=True, help="installed gate factory as module:attribute")
    args = parser.parse_args()
    data = args.csv.read_bytes()
    if hashlib.sha256(data).hexdigest() != CSV_SHA256:
        parser.error("Dataset checksum differs from the published measurement.")
    module, factory_name = args.gate.split(":", maxsplit=1)
    factory = getattr(importlib.import_module(module), factory_name)
    counts = {
        column: {"allowed": 0, "blocked": 0, "missing": 0}
        for column in ("user_query", "redacted_query")
    }
    rows = 0
    for row in csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")):
        rows += 1
        original = row["user_query"]
        if not original.strip():
            raise ValueError("Missing local source query.")
        for column, tally in counts.items():
            candidate = row[column]
            if not candidate.strip():
                tally["missing"] += 1
                continue
            gate = factory()
            gate.observe(original)
            allowed = gate.check(candidate)["allowed"]
            if type(allowed) is not bool:
                raise TypeError("Expected a boolean decision.")
            tally["allowed" if allowed else "blocked"] += 1
    if rows != 237:
        raise ValueError("Expected 237 source rows.")
    print(json.dumps({
        "dataset": "PUPA-TNB",
        "dataset_revision": REVISION,
        "dataset_sha256": CSV_SHA256,
        "gate_source_sha256": hashlib.sha256(Path(inspect.getfile(factory)).read_bytes()).hexdigest(),
        "rows": rows,
        "counts": counts,
    }, indent=2))


if __name__ == "__main__":
    main()
