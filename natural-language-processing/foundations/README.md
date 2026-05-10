# 01 — Python Foundations for NLP

[← Back to portfolio](../README.md)

## What this is about

Before any language model, tokenizer, or embedding can be built, the toolbox has to be in place: working with strings, collections, files, and tabular data in Python. This is a deep practice of those primitives, chosen specifically for the operations that recur in NLP pipelines (counting, normalizing, deduplicating, transforming).

## Concepts covered

| Block | Concepts |
|---|---|
| **Strings** | reversal, palindromes, character/word counts, run-length encoding, rotations, permutations, substring analysis |
| **Data structures** | dicts (merge, invert, sort by value), sets (intersection/union/subset), stacks and queues, deduplication |
| **File I/O** | reading/writing files, line/word/character counts, word-frequency analysis, normalization, duplicate removal |
| **Pandas** | DataFrame creation, filtering, sorting, grouping, joins, missing values, lambda transforms, CSV I/O |

## Why this matters for NLP

Word frequencies, vocabulary sets, normalization passes and CSV-loading appear in every later folder. The 80 small exercises here are the muscle that makes those steps trivial later: a tokenizer is just a smarter version of the string-and-set work done in this notebook.

## Files

| File | Purpose |
|---|---|
| [S01_exercises.ipynb](S01_exercises.ipynb) | 80 exercises across 4 blocks |
| `data.csv` | Sample dataset for the Pandas exercises |
| `input.txt`, `output.txt`, `reversed.txt` | I/O fixtures used by the file-handling exercises |

## How to run

```bash
jupyter notebook S01_exercises.ipynb
```

No external dependencies beyond Python standard library and Pandas.

---

[← Back to portfolio](../README.md) · [Next: Tokenization →](../tokenization/README.md)
