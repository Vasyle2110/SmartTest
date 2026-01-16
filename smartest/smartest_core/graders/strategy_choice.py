from __future__ import annotations
from typing import Dict, List, Any
import re

from smartest_core.models import EvaluationResult


def _normalize_text(s: str) -> str:
    s = s.lower()
    s = s.replace("-", "-").replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def grade_strategy_choice_answer(answer_text: str, truth: Dict[str, Any]) -> EvaluationResult:
    """
    Rule-based grading by keywords + aliases (no external models).

    Score = matched_keywords / total_keywords (simple, transparent).
    """
    answer = _normalize_text(answer_text)

    keywords: List[str] = [str(k).strip().lower() for k in truth.get("keywords", [])]
    aliases: Dict[str, List[str]] = truth.get("keyword_aliases", {}) or {}

    if not keywords:
        return EvaluationResult(score=1.0, feedback="Nu există keywords definite pentru această întrebare.")

    matched = []
    missing = []

    for kw in keywords:
        kw_norm = _normalize_text(kw)
        # match canonical OR any alias
        candidates = [kw_norm] + [_normalize_text(a) for a in aliases.get(kw_norm, [])]
        if any(c in answer for c in candidates):
            matched.append(kw)
        else:
            missing.append(kw)

    score = len(matched) / len(keywords)

    if score == 1.0:
        feedback = "Răspuns complet – ai menționat toate elementele cheie."
    else:
        feedback = "Lipsesc cuvinte cheie importante: " + ", ".join(missing)

    return EvaluationResult(
        score=score,
        feedback=feedback,
        matched={"keywords": matched},
        missing={"keywords": missing},
    )
