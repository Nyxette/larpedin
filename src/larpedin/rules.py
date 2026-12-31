import re
from pathlib import Path

import yaml
from sqlalchemy import select

from larpedin.db import Session
from larpedin.models import Posting


def load_preferences(path="preferences.yaml"):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def has_word(text, word):
    return re.search(rf"\b{re.escape(word)}\b", text.lower()) is not None


def score_posting(posting, preferences):
    for word in preferences["title_exclude"]:
        if has_word(posting.title, word):
            return 0, {"rejected": word}
    city_ok = False
    for place in preferences["cities"]:
        if has_word(posting.location, place):
            city_ok = True
            break
    if not city_ok:
        return 0, {"rejected": "city"}

    score = 0
    matched = []
    for word in preferences["title_include"]:
        if has_word(posting.title, word):
            score += preferences["points_per_word"]
            matched.append(word)

    if len(matched) == 0:
        return 0, {"rejected": "no wanted word"}

    for mode, points in preferences["work_mode_points"].items():
        if has_word(posting.location, mode):
            score += points

    return min(score, 100), {"matched": matched}


if __name__ == "__main__":
    preferences = load_preferences()
    with Session() as session:
        for job in session.scalars(select(Posting)):
            score, reasons = score_posting(job, preferences)
            print(score, job.title, reasons)
