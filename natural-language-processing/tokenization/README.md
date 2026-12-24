# Tokenization, Regular Expressions and Byte-Pair Encoding

Exercises on dividing text into sentences, words and subwords. They cover rule-based processing with regular expressions, sentence segmentation and tokenization with spaCy, type and token statistics, affix stripping, and a byte-pair encoding (BPE) learner written in plain Python.

## Results

| Exercise | Data | Result | Notebook |
|---|---|---|---|
| Sentence splitting, regular expression with protected abbreviations | Synthetic text of 3 sentences | 2 sentences found: the boundary after "Corp." is missed | `S03_1` |
| Sentence splitting, spaCy `en_core_web_sm` | Same text | 3 sentences found | `S03_1` |
| Word tokenization | Same text | 40 tokens by whitespace, 49 with spaCy | `S03_1` |
| Word frequency | Complete works of Shakespeare | *the* 27,843, *and* 26,845, *i* 20,717, *to* 19,773, *of* 18,299 | `S03_1` |
| Type-token ratio | 10-word sentence | 7 types, ratio 0.7 | `S03_4` |
| BPE, 5 merges | `low lower newest widest` | `lo`, `low`, `es`, `est`, `lowe` | `S03_4` |

## Method

**Sentence splitting.** The regular-expression version replaces known abbreviations with a marked form, splits on terminal punctuation followed by whitespace, and restores the final period. The internal periods of acronyms are lost, so "Ph.D." becomes "PhD." and "U.S.A." becomes "USA.". Because "Corp." is in the list of abbreviations, the sentence that ends with it is not separated from the next one. spaCy determines the boundaries with its dependency parser and separates all three sentences.

**Byte-pair encoding.** The learner starts from characters, counts adjacent symbol pairs, merges the most frequent pair and repeats:

```mermaid
flowchart LR
    A[Words as character lists] --> B[Count adjacent pairs]
    B --> C[Select the most frequent pair]
    C --> D[Merge it in every word]
    D --> E{Merges left?}
    E -- yes --> B
    E -- no --> F[Segmented words]
```

After five merges the corpus is segmented as `low`, `lowe r`, `n e w est`, `w i d est`.

**Regular expressions.** Further exercises cover lookahead, non-capturing groups, and a simplified GPT-2 pre-tokenization pattern that separates contractions, words and punctuation. The pattern omits the Unicode classes and the leading-space handling of the original.

**Rule-based word processing.** Other exercises build English plurals with suffix rules and a table of irregular nouns, extract e-mail addresses and hashtags, and strip common prefixes and suffixes.

## Files

| File | Content |
|---|---|
| [`S02_1_exercises_before.ipynb`](S02_1_exercises_before.ipynb) | Plural formation, e-mail and hashtag extraction |
| [`S02_4_exercises.ipynb`](S02_4_exercises.ipynb) | Exercise statements on counting, regular expressions, Unicode and Unix tools. Only Exercise 2.4 (dates, e-mail addresses, contractions) has code; the notebook has no saved outputs |
| [`S03_1_exercises_before.ipynb`](S03_1_exercises_before.ipynb) | Sentence and word tokenization, word frequencies in Shakespeare |
| [`S03_4_exercises.ipynb`](S03_4_exercises.ipynb) | Types and tokens, BPE, advanced regular expressions, morphology |
| `books/` | Project Gutenberg texts: Shakespeare, Marcus Aurelius, Rosalía de Castro |
| `sample.txt` | The synthetic text used in `S03_1` |

## Getting started

```bash
cd natural-language-processing/tokenization
pip install jupyter nltk spacy
jupyter notebook S03_4_exercises.ipynb
```

`S03_1_exercises_before.ipynb` downloads the spaCy model `en_core_web_sm` and the NLTK tokenizers on the first run.

## Limitations

- The vocabulary growth exercise samples words from a fixed list of 29, so the vocabulary saturates at 29 types from 200 tokens onwards. It does not reproduce the growth described by Heaps' law.
- The Shakespeare counts are computed on the complete file, including the Project Gutenberg header and licence text.
- Affix stripping only removes characters; "glasses" is reduced to "glasse".
- Only the Shakespeare text is read by a notebook. The other two books are included but not used.

## Context and authorship

Completed by Alan Salazar for the *Speech and Language Processing* course at UIE. The statements belong to the course. Part of [Natural Language and Speech Processing](../README.md).

## Data and licence

The books come from [Project Gutenberg](https://www.gutenberg.org/) and keep its licence terms. The Shakespeare edition (eBook 100) is copyright 1990-1993 World Library, Inc. and may be distributed only for personal, non-commercial use, as stated in the file header. The MIT License of the repository does not apply to these texts.
