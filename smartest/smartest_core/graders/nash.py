from __future__ import annotations

from typing import Any, Dict, List, Tuple
import re

from smartest_core.models import EvaluationResult


def _extract_pairs_1based(text: str) -> List[Tuple[int, int]]:
    """
    Extract (row,col) pairs from user text. Accepts formats like:
    (2,1), 2,1 ; [2 1] ; r=2 c=1 etc.
    We keep it simple: find all occurrences of two integers near each other.
    """
    nums = [int(x) for x in re.findall(r"\d+", text)]
    pairs = []
    for k in range(0, len(nums) - 1, 2):
        pairs.append((nums[k], nums[k + 1]))
    return pairs


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def grade_nash_answer(answer_text: str, truth: Dict[str, Any]) -> EvaluationResult:
    """
    Rubric:
    - 50% for correct existence (exists / doesn't exist)
    - 50% for equilibria coordinates (partial credit via Jaccard overlap)
    """
    ans = _normalize(answer_text)

    true_eq_0 = truth.get("equilibria_0based", [])
    true_eq_1 = {(i + 1, j + 1) for (i, j) in true_eq_0}
    true_exists = len(true_eq_1) > 0

    # Guess what user claims about existence
    # If contains "nu" + "exista" => claims no
    claims_no = ("nu" in ans and ("exista" in ans or "există" in ans)) or ("nu exista" in ans) or ("nu există" in ans)
    claims_yes = ("da" in ans) or ("exista" in ans) or ("există" in ans)

    # If user provided coordinates, treat as claiming YES
    user_pairs = _extract_pairs_1based(ans)
    if user_pairs:
        claims_yes = True
        claims_no = False

    # Determine existence score
    if true_exists and claims_yes:
        exist_score = 1.0
    elif (not true_exists) and claims_no:
        exist_score = 1.0
    else:
        exist_score = 0.0

    # Equilibria score
    if not true_exists:
        # If no equilibria, coords shouldn't be given
        eq_score = 1.0 if not user_pairs else 0.0
    else:
        user_set = set(user_pairs)
        if not user_set:
            eq_score = 0.0
        else:
            inter = len(user_set.intersection(true_eq_1))
            union = len(user_set.union(true_eq_1))
            eq_score = inter / union if union else 0.0

    total = 0.5 * exist_score + 0.5 * eq_score

    # Feedback
    if total == 1.0:
        fb = "Corect: ai identificat existența și echilibrul(urile) Nash pure."
    else:
        parts = []
        parts.append("Existență: " + ("corect" if exist_score == 1.0 else "greșit"))
        if true_exists:
            parts.append(f"Echilibre corecte (rând, coloană): {sorted(true_eq_1)}")
            if user_pairs:
                parts.append(f"Echilibre date de tine: {user_pairs}")
            else:
                parts.append("Nu ai dat coordonate (rând, coloană).")
        else:
            parts.append("În această matrice nu există echilibru Nash pur.")
        fb = " | ".join(parts)

    return EvaluationResult(
        score=total,
        feedback=fb,
        matched={"user_pairs": user_pairs},
        missing={"true_equilibria": sorted(true_eq_1)},
    )
