# 02 — Tokenization, Regex, Unicode & Subwords (BPE)

[← Back to portfolio](../README.md)

## What this is about

The very first step of any NLP system is splitting raw text into units. This folder walks through the full tokenization story:
- **What is a token?** — types vs. instances, disfluencies, edge cases
- **The regex toolkit** that recognizes them
- **The Unicode mechanics** that decide where one character ends and another begins
- **The subword algorithms (BPE)** that power every modern transformer

It combines two consecutive sessions because they are really one continuous topic: classical word tokenization on one end, and the data-driven subword tokenization used by GPT and BERT on the other.

## Part A — Tokenization, Regex & Unicode

### Tokenization concepts
- **Types vs. instances:** distinguishing the size of a vocabulary from the length of a corpus
- **Disfluencies:** filled pauses, fragments, repetitions and how they affect counts
- **Word boundaries:** punctuation handling, contractions, hyphenation

### Regular expressions
- Anchors `^`, `$`, `\b`
- Kleene operators `*`, `+`, `?`
- Capture groups `( ... )` and back-references for substitution
- Lookahead `(?=...)` for non-consuming matches
- Date format conversion, email anonymization, contraction expansion (`I'm` → `I am`)
- **ELIZA**: a regex pattern-matching chatbot — the original symbolic NLP system

### Unicode and encoding
- Code points (U+0061 for `a`, U+00F1 for `ñ`)
- UTF-8 byte encoding, multi-byte characters (Spanish `ñ`, Chinese characters, emoji)
- The difference between string length (characters) and byte length

### Shell text processing
- `tr` for character-level transformations
- The classic word-frequency pipeline: `tr -sc 'A-Za-z' '\n' | sort | uniq -c | sort -rn`
- Why piped Unix tools were the de-facto NLP toolkit before Python

## Part B — Vocabulary Growth, Morphology & BPE

### Vocabulary growth
- **Type-Token Ratio (TTR):** types ÷ tokens — a measure of lexical diversity
- **Heaps' Law:** vocabulary size grows roughly as `V ≈ k · N^β` (β ≈ 0.5).
  Demonstrated empirically by sampling growing slices of a corpus.

### Morphology
- Morphemes, free vs. bound, prefixes (`un-`, `re-`, `pre-`, `dis-`) and suffixes (`-ed`, `-ing`, `-s`, `-ly`, `-ful`)
- Stem extraction: separating root from inflection

### Byte-Pair Encoding (BPE)
The algorithm in five lines:
1. Start with a character-level vocabulary
2. Count all adjacent symbol pairs in the corpus
3. Merge the most frequent pair into a new symbol
4. Repeat for `N` merges
5. The resulting symbols are the tokenizer's subword vocabulary

Implemented from scratch on a toy corpus (`low`, `lower`, `newest`, `widest`), then applied to real text.

### Advanced regex (production tokenization)
- Lookahead/lookbehind assertions
- Non-capturing groups `(?: ... )`
- The actual GPT-2 pre-tokenization regex, dissected piece by piece

## Why this matters

Every later folder — from n-grams to BERT — assumes the input has been tokenized correctly. Knowing the difference between a *character*, a *byte* and a *token* stops downstream models from silently breaking on accents, emoji, or unusual punctuation. BPE specifically is the bridge between classical tokenization and modern transformers.

## Files

| File | Purpose |
|---|---|
| [S02_4_exercises.ipynb](S02_4_exercises.ipynb) | Tokenization, regex, Unicode, ELIZA, shell pipelines |
| [S02_1_exercises_before.ipynb](S02_1_exercises_before.ipynb) | Earlier draft of the same exercises |
| [S03_4_exercises.ipynb](S03_4_exercises.ipynb) | Heaps' Law, morphology, BPE, GPT-2 regex |
| [S03_1_exercises_before.ipynb](S03_1_exercises_before.ipynb) | Earlier draft |
| `books/` | Plain-text corpora (Shakespeare, Marcus Aurelius, Cantares Gallegos) |
| `sample.txt` | Small text used to demo BPE merges |

## How to run

```bash
pip install nltk
jupyter notebook S02_4_exercises.ipynb    # or S03_4_exercises.ipynb
```

Some shell-based exercises require a Unix-like environment (macOS or Linux).

---

[← Foundations](../foundations/README.md) · [Back to portfolio](../README.md) · [Next: Language Models →](../language-models/README.md)
