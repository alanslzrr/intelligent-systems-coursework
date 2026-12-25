"""Word error rate and the decision threshold of the speaker verifier."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


def words(text: str) -> list[str]:
    """Lower case, without accents or punctuation. In Spanish, ñ and ü are kept as letters."""
    kept = text.lower().replace("ñ", "\ue000").replace("ü", "\ue001")
    plain = "".join(c for c in unicodedata.normalize("NFD", kept) if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9ñü]+", plain.replace("\ue000", "ñ").replace("\ue001", "ü"))


def word_error_rate(reference: str, transcript: str) -> float:
    """Insertions, deletions and substitutions per reference word."""
    expected, heard = words(reference), words(transcript)
    if not expected:
        raise ValueError("the reference text has no words")
    row = list(range(len(heard) + 1))
    for i, word in enumerate(expected, 1):
        previous, row[0] = row[0], i
        for j, other in enumerate(heard, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (word != other))
    return row[-1] / len(expected)


@dataclass(frozen=True)
class Threshold:
    value: float
    false_rejection: float
    false_acceptance: float
    separable: bool


def error_rates(genuine: list[float], impostors: list[float], threshold: float) -> tuple[float, float]:
    """Share of genuine clips rejected and of impostor clips accepted."""
    return (
        sum(score <= threshold for score in genuine) / len(genuine),
        sum(score > threshold for score in impostors) / len(impostors),
    )


def choose_threshold(genuine: list[float], impostors: list[float]) -> Threshold:
    """Middle of the gap when the groups do not overlap, and equal error rate when they do."""
    if not genuine or not impostors:
        raise ValueError("both genuine and impostor scores are needed")
    if max(impostors) < min(genuine):
        value = (max(impostors) + min(genuine)) / 2
        return Threshold(value, *error_rates(genuine, impostors, value), separable=True)

    # Only the scores themselves can change the rates. In a tie, fewer impostors win.
    def cost(value: float) -> tuple[float, float, float]:
        rejected, accepted = error_rates(genuine, impostors, value)
        return abs(rejected - accepted), accepted, -value

    value = min({*genuine, *impostors}, key=cost)
    return Threshold(value, *error_rates(genuine, impostors, value), separable=False)
