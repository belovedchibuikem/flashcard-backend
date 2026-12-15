"""Flexible recall matching — not brittle exact string equality."""

import re
import unicodedata
from typing import Iterable, List


def _normalize(text: str) -> str:
    t = unicodedata.normalize("NFKD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.lower().strip()
    t = re.sub(r"[^\w\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _alternates(card_answer: str) -> List[str]:
    if not card_answer or not card_answer.strip():
        return []
    raw = re.split(r"[|;/\n]+", card_answer)
    alts = [a.strip() for a in raw if a.strip()]
    if card_answer.strip() not in alts:
        alts.insert(0, card_answer.strip())
    return alts


def _tokens(text: str) -> List[str]:
    return [w for w in _normalize(text).split() if len(w) > 2]


def answer_matches(typed: str, card_answer: str) -> bool:
    """
    True when the learner recall is close enough to any acceptable form on the card.

    Cards may list alternates separated by | ; / or newlines.
    """
    typed_n = _normalize(typed)
    if not typed_n:
        return False

    for alt in _alternates(card_answer):
        alt_n = _normalize(alt)
        if not alt_n:
            continue
        if typed_n == alt_n:
            return True
        if len(alt_n) >= 3 and (alt_n in typed_n or typed_n in alt_n):
            return True
        t_tok = _tokens(typed)
        a_tok = _tokens(alt)
        if not a_tok:
            continue
        overlap = len(set(t_tok) & set(a_tok))
        if overlap >= max(1, int(len(a_tok) * 0.75)):
            return True
    return False