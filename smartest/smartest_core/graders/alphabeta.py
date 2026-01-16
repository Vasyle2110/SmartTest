from __future__ import annotations

from typing import Any, Dict, Optional, Tuple, List
import re

from smartest_core.models import EvaluationResult


def _extract_two_ints(text: str) -> Optional[Tuple[int, int]]:
    """
    Extract two integers from the answer:
    - Example: "8 si 5"
    - Example: "valoare=8 frunze=5"
    """
    nums = [int(x) for x in re.findall(r"-?\d+", text)]
    if len(nums) < 2:
        return None
    return nums[0], nums[1]


def grade_alphabeta_answer(answer_text: str, truth: Dict[str, Any]) -> EvaluationResult:
    correct_root = int(truth["root_value"])
    correct_leaves = int(truth["visited_leaves"])

    parsed = _extract_two_ints(answer_text)
    if parsed is None:
        return EvaluationResult(
            score=0.0,
            feedback=f"Nu am putut interpreta răspunsul. Scrie două numere: valoarea din rădăcină și frunze vizitate. Corect: {correct_root}, {correct_leaves}.",
            matched={"parsed": None},
            missing={"expected": [correct_root, correct_leaves]},
        )

    user_root, user_leaves = parsed

    root_score = 1.0 if user_root == correct_root else 0.0
    leaves_score = 1.0 if user_leaves == correct_leaves else 0.0
    total = 0.5 * root_score + 0.5 * leaves_score

    if total == 1.0:
        fb = "Corect: valoarea din rădăcină și numărul de frunze vizitate sunt corecte."
    else:
        fb = (
            f"Răspunsul tău: rădăcină={user_root}, frunze={user_leaves}. "
            f"Corect: rădăcină={correct_root}, frunze={correct_leaves}."
        )

    return EvaluationResult(
        score=total,
        feedback=fb,
        matched={"parsed": {"root": user_root, "leaves": user_leaves}},
        missing={"expected": {"root": correct_root, "leaves": correct_leaves}},
    )
