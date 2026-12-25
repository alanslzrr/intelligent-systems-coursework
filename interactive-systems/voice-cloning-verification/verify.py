"""Would the clones pass as the real speaker?

ECAPA-TDNN turns each clip into a vector, and the score is the cosine with the enrolled voice.
Whisper checks that the clone says the phrase, because a similar voice that says something else
is not a useful clone. Only aggregated numbers and scores are written, never audio.

    python verify.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean

import torch
import torch.nn.functional as F
from faster_whisper import WhisperModel
from speechbrain.inference.speaker import EncoderClassifier

from corpus import CLONES, CONDITIONS, HERE, IMPOSTORS, load_audio, phrases, recording, recordings
from metrics import choose_threshold, error_rates, word_error_rate

SPEAKER_MODEL = "speechbrain/spkrec-ecapa-voxceleb"
LIBRARY_THRESHOLD = 0.25  # default of SpeechBrain, tuned on another corpus
MAX_WORD_ERRORS = 0.20


class Verifier:
    def __init__(self, enrolment: list[Path]) -> None:
        self.model = EncoderClassifier.from_hparams(SPEAKER_MODEL)
        self.speaker = torch.stack([self.embed(path) for path in enrolment]).mean(dim=0)

    def embed(self, path: Path) -> torch.Tensor:
        audio = torch.from_numpy(load_audio(path).copy())[None]
        return self.model.encode_batch(audio).flatten()

    def score(self, path: Path) -> float:
        return F.cosine_similarity(self.speaker, self.embed(path), dim=0).item()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--language", default="es")
    args = parser.parse_args()

    texts = phrases()
    verifier = Verifier(recordings("enrolment"))
    genuine = [verifier.score(recording("phrases", name)) for name in texts]
    impostor_clips = sorted(IMPOSTORS.glob("*.wav"))
    impostors = [verifier.score(path) for path in impostor_clips]
    threshold = choose_threshold(genuine, impostors)
    print(f"genuine   mean {mean(genuine):.3f}  lowest {min(genuine):.3f}  highest {max(genuine):.3f}")
    print(f"impostors mean {mean(impostors):.3f}  highest {max(impostors):.3f}  clips {len(impostors)}")
    print(f"threshold {threshold.value:.3f}  separable {threshold.separable}")

    whisper = WhisperModel("small", device="cpu", compute_type="int8")
    clones = []
    for condition in CONDITIONS:
        for name, text in texts.items():
            path = CLONES / condition / f"{name}.wav"
            segments, _ = whisper.transcribe(load_audio(path), language=args.language, vad_filter=True)
            errors = word_error_rate(text, " ".join(segment.text for segment in segments))
            score = verifier.score(path)
            clones.append({
                "reference": condition, "phrase": name, "score": round(score, 3), "word_error_rate": round(errors, 3),
                "intelligible": errors <= MAX_WORD_ERRORS,
                "accepted": errors <= MAX_WORD_ERRORS and score > threshold.value,
            })
            print("  ".join(f"{key} {value}" for key, value in clones[-1].items()))

    summary = {
        "genuine": {"clips": len(genuine), "mean": mean(genuine), "min": min(genuine), "max": max(genuine)},
        "impostors": {
            "clips": len(impostors), "speakers": len({path.stem.split("_")[0] for path in impostor_clips}),
            "mean": mean(impostors), "max": max(impostors),
        },
        "threshold": {"chosen": threshold.value, "library": LIBRARY_THRESHOLD},
        "false_acceptance": {
            "chosen": threshold.false_acceptance,
            "library": error_rates(genuine, impostors, LIBRARY_THRESHOLD)[1],
        },
        "clones": clones,
    }
    results = HERE / "results"
    results.mkdir(exist_ok=True)
    rounded = json.loads(json.dumps(summary), parse_float=lambda value: round(float(value), 3))
    (results / "scores.json").write_text(json.dumps(rounded, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
