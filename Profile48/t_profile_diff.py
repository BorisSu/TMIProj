#!/usr/bin/env python3
"""
t_profile_diff.py
Deterministic comment-stripped AST/token diff utility for Language T behavioral profiles.
Implements Rule 4 Stage 2 (Python Deterministic Diff) and Rule 7 (Comment-Strip Standard).
"""

import re
import sys
import json
from pathlib import Path

BLOCK_COMMENT_RE = re.compile(r"/\*[\s\S]*?\*/")
LINE_COMMENT_RE = re.compile(r"//[^\n]*")
CAUSAL_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.:]*)\s*(?:\([^)]*\))?\s*=>\s*([A-Za-z_][A-Za-z0-9_.:]*)\s*(?:\([^)]*\))?")
ASSOC_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\s*@\[([^\]]+)\]")
PRED_RE = re.compile(r"^\s*([a-z_][a-z0-9_]*)\s*\(([^;]+)\)\s*;", re.MULTILINE)


def strip_comments(source: str) -> str:
    no_block = BLOCK_COMMENT_RE.sub("", source)
    no_line = LINE_COMMENT_RE.sub("", no_block)
    return "\n".join(line.rstrip() for line in no_line.splitlines() if line.strip())


def extract_features(clean_code: str) -> dict:
    causal_edges = sorted({f"{m.group(1)}() => {m.group(2)}()" for m in CAUSAL_RE.finditer(clean_code)})
    associations = {}
    for m in ASSOC_RE.finditer(clean_code):
        subj = m.group(1)
        mods = sorted({x.strip() for x in m.group(2).split(";") if x.strip()})
        associations.setdefault(subj, []).extend(mods)
    associations = {k: sorted(set(v)) for k, v in sorted(associations.items())}

    predicates = sorted({f"{m.group(1)}({m.group(2).strip()})" for m in PRED_RE.finditer(clean_code)})
    return {
        "causal_edges": causal_edges,
        "associations": associations,
        "predicates": predicates,
    }


def diff_t_files(file_a: Path, file_b: Path) -> dict:
    clean_a = strip_comments(file_a.read_text(encoding="utf-8"))
    clean_b = strip_comments(file_b.read_text(encoding="utf-8"))

    feat_a = extract_features(clean_a)
    feat_b = extract_features(clean_b)

    edges_a, edges_b = set(feat_a["causal_edges"]), set(feat_b["causal_edges"])
    preds_a, preds_b = set(feat_a["predicates"]), set(feat_b["predicates"])

    return {
        "file_a": str(file_a),
        "file_b": str(file_b),
        "added_causal_edges": sorted(edges_b - edges_a),
        "removed_causal_edges": sorted(edges_a - edges_b),
        "shared_causal_edges": sorted(edges_a & edges_b),
        "added_predicates": sorted(preds_b - preds_a),
        "removed_predicates": sorted(preds_a - preds_b),
        "associations_a": feat_a["associations"],
        "associations_b": feat_b["associations"],
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python t_profile_diff.py <profile_a.t> <profile_b.t>")
        sys.exit(1)
    report = diff_t_files(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(report, indent=2))
