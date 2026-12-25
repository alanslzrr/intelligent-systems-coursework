# Voice Cloning Verification

A few seconds of audio are enough to copy a voice, and many services still accept a voice as proof of identity. This project comes from the need to measure that risk with numbers: it clones a voice without training any model and checks whether a speaker verification system would let the clone in.

The answer depends on the recording that is copied. All five clones made from a quiet recording pass as the real speaker. None of the five made from a recording in the street does.

## Results

The verifier compares each clip with the enrolled voice. The score is a cosine similarity, and the clip is accepted above 0.567.

| Clips | Number | Mean score | Lowest | Highest | Accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Real speaker | 5 | 0.791 | 0.753 | 0.827 | 5 of 5 |
| Other people (20 speakers) | 60 | 0.141 | | 0.380 | 0 of 60 |
| **Clones from a quiet recording** | 5 | **0.728** | 0.686 | 0.754 | **5 of 5** |
| Clones from a street recording | 5 | 0.456 | 0.405 | 0.526 | 0 of 5 |

- **The threshold must be measured.** The default value of the library, 0.25, would accept 12 % of the other people. The one used here is halfway between the highest impostor and the lowest real clip.
- **Noise protects the victim.** The background of the street ends up in the copied voice. All the scores of those clones stay above every impostor, but below the threshold.
- **A person hears the difference.** The accepted clones do not sound like the original speaker to a listener who knows them. The verifier measures something else, and this is why a voice alone should not authorise anything.
- **Being similar is not enough.** Whisper transcribes each clone, which is only accepted if it says the phrase with at most 20 % of word errors. Four of the five quiet clones have no errors. One of the street clones reaches 65 %.

Every score is in [`results/scores.json`](results/scores.json).

## Method

```mermaid
flowchart LR
    reference[Reference recording<br/>quiet or street] --> xtts[XTTS-v2<br/>zero-shot cloning]
    phrases[Five phrases] --> xtts
    xtts --> clone[Clones]
    enrolment[Three recordings<br/>of the speaker] --> ecapa[ECAPA-TDNN<br/>speaker embedding]
    clone --> ecapa
    others[Real phrases and<br/>60 clips of other people] --> ecapa
    ecapa --> cosine[Cosine similarity<br/>and threshold]
    clone --> whisper[Whisper<br/>transcription] --> wer[Word error rate]
    cosine --> decision[Accepted or rejected]
    wer --> decision
```

1. **Cloning.** [XTTS-v2](https://huggingface.co/coqui/XTTS-v2) reads the reference once and speaks each phrase with that voice. No model is trained.
2. **Enrolment.** The voice of the speaker is the mean of three embeddings from [ECAPA-TDNN](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb). None of those recordings is used as a reference for cloning.
3. **Threshold.** If real clips and impostors do not overlap, it is the middle of the gap. If they do, it is the point where both kinds of error are equal.
4. **Intelligibility.** [Whisper](https://github.com/openai/whisper) `small` transcribes the clone and the text is compared word by word.

## Repository structure

```text
voice-cloning-verification/
├── clone.py             Generates the clones with XTTS-v2
├── verify.py            Threshold, scores and word errors
├── metrics.py           Word error rate, error rates and choice of threshold
├── corpus.py            Location and decoding of the audio
├── phrases.json         The five phrases, in Spanish
├── tests/               8 tests of the metrics
├── results/scores.json  Scores, without audio
└── requirements.txt     Pinned dependencies
```

**No audio is published**: neither the recordings of the speaker nor the clones nor the clips of other people. Voice is biometric data, and the clones pass the verifier.

## Getting started

Requirements: Python 3.12 and FFmpeg. The models take about 3 GB, and a CPU is enough.

```bash
cd interactive-systems/voice-cloning-verification
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Record your own voice with this layout, in WAV, Opus, M4A, MP3, OGG or FLAC:

```text
recordings/
├── references/   quiet and street, from 6 to 15 seconds each
├── enrolment/    three recordings, different from the references
└── phrases/      phrase_01 to phrase_05, the phrases of phrases.json
impostors/        WAV clips of other people, named speaker_chapter_clip.wav
```

The other people come from the Spanish test part of [Multilingual LibriSpeech](https://www.openslr.org/94/) (CC BY 4.0). Then:

```bash
python clone.py      # asks to accept the licence of XTTS-v2 the first time
python verify.py
python -m pytest
```

Clone only your own voice, or that of someone who has given you permission.

## Limitations

- One speaker, one language and five phrases per condition. The result shows that the attack is possible, not how often it works.
- The impostors read books with a good microphone, so part of the distance to them can come from the recording and not from the voice.
- Only the similarity of the voice is checked. Commercial systems can add detection of synthetic speech, which is not evaluated here.

## Context and authorship

Academic project by Alan Salazar, autumn 2026. The cloned voice is his own.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. XTTS-v2 has the Coqui Public Model License, which does not allow commercial use, and the other models keep their own licences.
