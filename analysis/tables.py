"""Shared plumbing for the analysis scripts: TSV files in results/ and the AUTO tables in
docs/results.md. A table sits between ``<!-- AUTO:<name> -->`` and ``<!-- /AUTO:<name> -->``; a
rerun replaces exactly that block and leaves the hand-written text around it.
"""
from __future__ import annotations

import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DOCS = [os.path.join(ROOT, "docs", "results.md")]


def write_tsv(name, header, rows, res=None):
    res = res or RES
    os.makedirs(res, exist_ok=True)
    path = os.path.join(res, f"{name}.tsv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(["" if v is None else v for v in r] for r in rows)
    return path


def md_table(header, rows):
    def cell(v):
        if v is None:
            return ""
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return f"{v:,}"  # thousands with commas, ints and floats alike
        return " ".join(str(v).split()).replace("|", "\\|")  # one line, no stray column breaks
    num = [bool(rows) and all(isinstance(r[i], (int, float)) or r[i] is None for r in rows) for i in range(len(header))]
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---:" if n else "---" for n in num) + "|"]  # fmt: skip
    out += ["| " + " | ".join(cell(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def refresh_docs(tables, docs=None):
    """Replace each AUTO block found in the docs files; returns the names refreshed."""
    done = []
    for doc in docs or DOCS:
        if not os.path.exists(doc):
            continue
        text = open(doc).read()
        for name, (header, rows) in tables.items():
            pat = re.compile(rf"(<!-- AUTO:{re.escape(name)} -->).*?(<!-- /AUTO:{re.escape(name)} -->)", re.S)
            if pat.search(text):
                table = md_table(header, rows) if rows else "(no rows)"
                text = pat.sub(lambda m: f"{m.group(1)}\n{table}\n{m.group(2)}", text)
                done.append(name)
        open(doc, "w").write(text)
    return done
