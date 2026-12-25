import pytest

from metrics import choose_threshold, word_error_rate, words


def test_words_ignore_accents_and_punctuation_but_keep_spanish_letters():
    assert words("¿Mañana, él irá? Pingüino-rey.") == ["mañana", "el", "ira", "pingüino", "rey"]


@pytest.mark.parametrize("reference, transcript, expected", [
    ("one two three four", "One, two three four!", 0),
    ("one two three four", "one two four", 1 / 4),
    ("one two", "one two and more words", 3 / 2),
    ("one two", "", 1),
])
def test_word_error_rate(reference, transcript, expected):
    assert word_error_rate(reference, transcript) == pytest.approx(expected)


def test_threshold_in_the_middle_of_the_gap():
    result = choose_threshold([0.8, 0.7], [0.1, 0.3])
    assert result.value == pytest.approx(0.5)
    assert (result.separable, result.false_rejection, result.false_acceptance) == (True, 0, 0)


def test_threshold_with_overlap_balances_both_errors():
    result = choose_threshold([0.4, 0.6, 0.7, 0.8], [0.1, 0.2, 0.3, 0.5])
    assert not result.separable
    assert result.false_rejection == result.false_acceptance == 0.25


def test_both_groups_are_needed():
    with pytest.raises(ValueError):
        choose_threshold([0.8], [])
