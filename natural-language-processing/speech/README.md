# 08 — Speech: ASR, TTS & Speech-to-Speech Translation

[← Back to portfolio](../README.md)

## What this is about

The course is *Speech and Language Processing* — and this folder is the speech track. Everything before this was text. Here the audio modality enters: **automatic speech recognition (ASR)**, **text-to-speech (TTS)**, **audio classification**, and a full **speech-to-speech translation pipeline** (English audio in → Spanish audio out) that chains all three with a neural machine-translation model.

The two parts build on each other: Part A introduces each component in isolation, Part B integrates them into one production-style pipeline.

## Part A — ASR, TTS & Audio Classification

### 1. Automatic Speech Recognition with Whisper
- OpenAI's **Whisper** — encoder-decoder transformer trained on 680k hours of multilingual audio
- Available sizes (`tiny`, `base`, `small`, `medium`, `large`) — accuracy vs. speed trade-off
- The pipeline:
  ```
  audio (wav, mp3) ──► resample to 16 kHz ──► log-Mel spectrogram
                                                   │
                                                   ▼
                                        Whisper encoder + decoder
                                                   │
                                                   ▼
                                      transcript + per-segment timestamps
  ```
- **Language detection** is built-in (Whisper auto-detects from the first 30 s)
- Translation mode: `task="translate"` translates *anything* into English without a separate MT model

### 2. Text-to-Speech with gTTS
- Google's free TTS API wrapped in `gtts`
- Multilingual (`en`, `es`, `fr`, ...), with a `slow` flag for slower delivery
- Output: MP3 saved to disk — minimal-friction TTS

### 3. Audio classification
- `MIT/ast-finetuned-audioset-10-10-0.4593` — Audio Spectrogram Transformer fine-tuned on **AudioSet** (527 classes)
- Loads audio at 16 kHz with `librosa`, predicts top-k labels:
  ```
  Speech (0.92) · Narration (0.78) · Inside, small room (0.31) ...
  ```

### 4. Voice-powered Q&A pipeline
End-to-end:
```
spoken question ──► Whisper (ASR) ──► text question
                                          │
                                          ▼
                                   text generation model
                                          │
                                          ▼
                              text answer ──► gTTS ──► spoken answer (mp3)
```

## Part B — Speech-to-Speech Translation

A complete **English-audio → Spanish-audio** pipeline. Both **fully local** and **API-based** versions of every stage are implemented and compared.

```
English audio (Andrew Huberman podcast)
        │
        ▼
┌──────────────────────────────────────┐
│  Stage 1 — ASR                       │
│  Local : Whisper Turbo (1.51 GB)     │
│  API   : SpeechRecognition + Google  │
└──────────────────────────────────────┘
        │
        ▼  English text
┌──────────────────────────────────────┐
│  Stage 2 — Machine Translation       │
│  MarianMT — Helsinki-NLP/opus-mt-en-es│
└──────────────────────────────────────┘
        │
        ▼  Spanish text
┌──────────────────────────────────────┐
│  Stage 3 — TTS                       │
│  Local : Tacotron2 (112 MB)          │
│           + HiFiGAN vocoder (113 MB) │
│  API   : gTTS                        │
└──────────────────────────────────────┘
        │
        ▼
Spanish audio
```

### Whisper Turbo (ASR)
- The latest Whisper variant, ~8× faster than `large-v3` with comparable accuracy
- Workflow:
  1. Load audio, resample to 16 kHz
  2. Compute log-Mel spectrogram (`whisper.log_mel_spectrogram`)
  3. Detect language with `model.detect_language(...)` — confirmed `en` for the podcast
  4. Decode with `DecodingOptions(...)` for fine-grained control over beam search and temperature

### Tacotron2 + HiFiGAN (Local TTS)
A two-stage neural TTS:
- **Tacotron2** (encoder–decoder): text → mel spectrogram
- **HiFiGAN** (GAN-based vocoder): mel spectrogram → waveform
- Decoder steps had to be increased to handle long sentences without truncation

### MarianMT (Machine Translation)
- `Helsinki-NLP/opus-mt-en-es` — a small, focused EN→ES transformer
- Loaded via Hugging Face `transformers` with the standard `tokenize → generate → decode` flow

### Local vs. API trade-offs
| Stage | Local | API |
|---|---|---|
| ASR | Whisper Turbo (offline, 1.5 GB on disk) | Google Speech Recognition (online, free tier) |
| TTS | Tacotron2 + HiFiGAN (offline, ~225 MB) | gTTS (online) |

The local stack runs without internet and keeps audio private; the API stack is faster on cold start but depends on connectivity and quota.

## Why this matters

ASR and TTS are the last bridges between humans and language models. Speech-to-speech translation used to require a research lab — with Whisper + MarianMT + Tacotron2 it is a notebook. The exercise also makes the modular nature of these pipelines concrete: any stage can be swapped (e.g., MarianMT → NLLB, Tacotron2 → VITS) without touching the others.

## Files

| File | Purpose |
|---|---|
| [S13_1_exercises.ipynb](S13_1_exercises.ipynb) | Whisper, gTTS, audio classification, voice Q&A pipeline |
| [lab_14_salazar_alan.ipynb](lab_14_salazar_alan.ipynb) | Speech-to-speech translation pipeline |
| `example/` | Sample audio fixtures (podcasts, generated TTS) |
| `outputs/` | Generated MP3s and WAVs from the exercises |
| `andrew_huberman_podcast.wav` | Source English audio (gitignored — fetch separately) |
| `requirements_s14.txt` | Pinned dependencies for the S2S translation lab |

## How to run

```bash
# Common deps
pip install openai-whisper gtts librosa soundfile transformers torch

# Extra deps for the translation lab
pip install -r requirements_s14.txt

jupyter notebook S13_1_exercises.ipynb        # ASR + TTS + classification
jupyter notebook lab_14_salazar_alan.ipynb    # speech-to-speech translation
```

First runs download Whisper weights, MarianMT (~300 MB), Tacotron2 (~112 MB) and HiFiGAN (~113 MB).

---

[← LLMs & RAG](../llms-and-rag/README.md) · [Back to portfolio](../README.md) · [Next: RAG Financial Chatbot →](../rag-financial-chatbot/README.md)
