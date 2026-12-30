"""
Scores how likely a headline is to be about the gold move being studied.

A small local classifier (TF-IDF with logistic regression) learns "is this
about the gold market price?" from training_data/headlines.csv. Direction is
judged separately: a headline that says the opposite of the trend is marked
down. Add labelled headlines to the CSV to improve the scores.
"""

from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

from main.services.trend.trend_detection import DIRECTION_SPIKE

TRAINING_DATA_PATH = Path(__file__).parent / "training_data" / "headlines.csv"

_UP_PATTERN = re.compile(
    r"\b(surg\w*|soar\w*|rall(?:y|ies|ied)|jump\w*|ris(?:e|es|ing)|rose|gain\w*|climb\w*|"
    r"spik\w*|record high|all[- ]time high|breach\w*|cross(?:es|ed)?|higher|zooms?)\b"
)
_DOWN_PATTERN = re.compile(
    r"\b(fall\w*|fell|drop\w*|slump\w*|plung\w*|crash\w*|dip\w*|declin\w*|slid\w*|"
    r"tumbl\w*|sink\w*|lower|eases?|sheds?)\b"
)
_NUMBER_PATTERN = re.compile(r"\d[\d,.]*")
_GOLD_PATTERN = re.compile(r"\b(gold|bullion|yellow metal)\b")

NEUTRAL_DIRECTION_FACTOR = 0.9
MIXED_DIRECTION_FACTOR = 0.85
OPPOSITE_DIRECTION_FACTOR = 0.35
NO_GOLD_FACTOR = 0.5


def _normalise(title: str) -> str:
    """Hide direction words and figures so the model learns the topic only."""

    text = _DOWN_PATTERN.sub(" moveword ", _UP_PATTERN.sub(" moveword ", title.lower()))
    return _NUMBER_PATTERN.sub(" num ", text)


@lru_cache(maxsize=1)
def _get_classifier() -> Pipeline:
    """Train the headline classifier once and reuse it."""
    with TRAINING_DATA_PATH.open(encoding="utf-8", newline="") as training_file:
        rows = list(csv.DictReader(training_file))
    classifier = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
        LogisticRegression(C=8.0, class_weight="balanced", max_iter=1000),
    )
    classifier.fit([_normalise(row["title"]) for row in rows], [int(row["relevant"]) for row in rows])
    return classifier


def _direction_factor(title: str, direction: str) -> float:
    """Lower the score of a headline that points the opposite way."""
    says_up = bool(_UP_PATTERN.search(title))
    says_down = bool(_DOWN_PATTERN.search(title))
    if says_up and says_down:
        return MIXED_DIRECTION_FACTOR
    if not says_up and not says_down:
        return NEUTRAL_DIRECTION_FACTOR
    matches = says_up == (direction == DIRECTION_SPIKE)
    return 1.0 if matches else OPPOSITE_DIRECTION_FACTOR


def score_headlines(titles: list[str], direction: str) -> list[float]:
    """One confidence from 0 to 1 for each title, in the same order."""

    if not titles:
        return []
    probabilities = _get_classifier().predict_proba([_normalise(title) for title in titles])[:, 1]
    scores = []
    for title, probability in zip(titles, probabilities):
        lowered = title.lower()
        gold_factor = 1.0 if _GOLD_PATTERN.search(lowered) else NO_GOLD_FACTOR
        scores.append(float(probability) * _direction_factor(lowered, direction) * gold_factor)
    return scores
