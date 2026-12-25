"""Say the test phrases with a voice copied from a few seconds of reference audio.

XTTS-v2 clones without training: it reads the reference once and uses it to condition the speech.

    python clone.py                          # both references, every phrase
    python clone.py --reference quiet --phrase phrase_01
"""

from __future__ import annotations

import argparse

import numpy as np
import soundfile
import torch
from TTS.api import TTS

from corpus import CLONES, CONDITIONS, phrases, recording

MODEL = "tts_models/multilingual/multi-dataset/xtts_v2"
RATE = 24_000
MAX_SECONDS = 15


class Cloner:
    def __init__(self) -> None:
        self.model = TTS(model_name=MODEL, gpu=False).synthesizer.tts_model
        # The model sometimes misses the end of the sentence and speaks until its own limit.
        limit = int(MAX_SECONDS * RATE / self.model.gpt.code_stride_len)
        self.model.gpt.max_mel_tokens = self.model.args.gpt_max_audio_tokens = limit

    def speak(self, voice: tuple, text: str, language: str, seed: int) -> np.ndarray:
        torch.manual_seed(seed)
        audio = self.model.inference(text, language, *voice, enable_text_splitting=False)["wav"]
        return np.clip(np.asarray(audio, dtype=np.float32), -1, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reference", choices=CONDITIONS)
    parser.add_argument("--phrase", choices=list(phrases()))
    parser.add_argument("--language", default="es")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    cloner = Cloner()
    for condition in [args.reference] if args.reference else CONDITIONS:
        voice = cloner.model.get_conditioning_latents(audio_path=str(recording("references", condition)))
        for name, text in phrases().items():
            if args.phrase in (None, name):
                path = CLONES / condition / f"{name}.wav"
                path.parent.mkdir(parents=True, exist_ok=True)
                soundfile.write(path, cloner.speak(voice, text, args.language, args.seed), RATE)
                print(path)


if __name__ == "__main__":
    main()
