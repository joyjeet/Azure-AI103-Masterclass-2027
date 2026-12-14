"""Tests for the chapter 13 word error rate exercise (starter: these fail until you complete the functions)."""
import json
from pathlib import Path

import pytest

from starter_wer import better_model, word_error_rate

DATA = json.loads((Path(__file__).resolve().parents[2] / "exercises" / "ch13" / "transcripts.json").read_text())["utterances"]


def test_identical_transcripts_have_no_errors():
    result = word_error_rate("Tents must be returned dry.", "tents must be returned dry")
    assert result == {"substitutions": 0, "deletions": 0, "insertions": 0, "reference_words": 5, "wer": 0.0, "percent": 0.0}


def test_one_substitution():
    result = word_error_rate("is fuel included with the Ember canister stove", "is fuel included with the amber canister stove")
    assert (result["substitutions"], result["deletions"], result["insertions"]) == (1, 0, 0)
    assert result["reference_words"] == 8
    assert result["wer"] == pytest.approx(0.125)
    assert result["percent"] == 12.5


def test_one_deletion_and_one_insertion():
    assert word_error_rate("the late fee is capped", "the late fee capped")["deletions"] == 1
    inserted = word_error_rate("the late fee is capped", "the late fee is a capped")
    assert (inserted["substitutions"], inserted["deletions"], inserted["insertions"]) == (0, 0, 1)
    assert inserted["percent"] == 20.0


def test_a_split_product_name_is_a_substitution_plus_an_insertion():
    result = word_error_rate("rent the Ridgeline tent", "rent the ridge line tent")
    assert result["substitutions"] + result["insertions"] == 2
    assert result["deletions"] == 0
    assert result["wer"] == pytest.approx(0.5)


def test_the_divisor_is_the_reference_length_so_wer_can_exceed_one():
    result = word_error_rate("stove", "the stove is on the table")
    assert result["insertions"] == 5
    assert result["wer"] == pytest.approx(5.0)
    assert result["percent"] == 500.0


def test_empty_hypothesis_deletes_every_word():
    result = word_error_rate("return the kayak", "")
    assert (result["deletions"], result["wer"]) == (3, 1.0)


def test_empty_reference_is_an_error():
    with pytest.raises(ValueError):
        word_error_rate("  ...  ", "anything")


def test_sample_utterances():
    first, second, third = DATA
    assert word_error_rate(first["reference"], first["base"])["percent"] == 33.3
    assert word_error_rate(first["reference"], first["custom"])["percent"] == 0.0
    assert [better_model(u["reference"], u["base"], u["custom"]) for u in DATA] == ["custom", "custom", "base"]
    assert better_model(second["reference"], second["custom"], second["custom"]) == "tie"
    assert word_error_rate(third["reference"], third["custom"])["deletions"] == 1
