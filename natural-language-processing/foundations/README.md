# Python Foundations for Text Processing

Exercise set on the Python operations that text pipelines rely on: string algorithms, dictionaries and sets, text file processing, and tabular processing with pandas. The notebook contains solutions for 60 of its 80 proposed exercises.

## Content

| Topic | Solved | Exercises solved |
|---|---|---|
| Strings | 20 of 20 | Anagrams, palindromes, run-length encoding and decoding, longest substring without repetition, longest common prefix, rotations, recursive permutations, substring search |
| Dictionaries and data structures | 10 of 20 | Construction, merging, inversion, sorting by value, word counts, duplicate removal, sets |
| Text files | 10 of 20 | Line, word and character counts, longest word, replacement, appending, reversal, word frequency, line filtering |
| pandas | 20 of 20 | Derived columns, filtering, sorting, missing values, grouping, joins, concatenation, correlation, duplicates, CSV input and output |

The string exercises avoid the built-in shortcut where the statement requires it, for example reversal without slicing and splitting without `str.split`.

## Files

| File | Content |
|---|---|
| [`S01_exercises.ipynb`](S01_exercises.ipynb) | Statements, solutions and saved outputs |
| `input.txt` | Source text of the file exercises: a paraphrased summary of a podcast episode |
| `output.txt`, `reversed.txt` | Files written by the replacement and reversal exercises |
| `data.csv` | Table written and read by the last two pandas exercises |

## Getting started

```bash
cd natural-language-processing/foundations
pip install jupyter pandas
jupyter notebook S01_exercises.ipynb
```

The first two exercises call `input()`, so the notebook has to be run interactively. Each run appends one line to `input.txt`.

## Limitations

- Exercises 11 to 20 of the data structures and text file topics are not solved.
- Words are obtained by splitting on whitespace, so punctuation remains attached to them. The [tokenization](../tokenization/) lab addresses this.

## Context and authorship

Completed by Alan Salazar as the initial exercise of the *Speech and Language Processing* course at UIE. The statements belong to the course. Part of [Natural Language and Speech Processing](../README.md).
