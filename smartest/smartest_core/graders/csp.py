from __future__ import annotations

from typing import Any, Dict, Optional, Tuple
import re

from smartest_core.models import EvaluationResult


def _extract_assignment(text: str) -> Optional[Tuple[str, int]]:
    """
    Accept formats:
    - A=2
    - a = 2
    - A : 2
    """
    m = re.search(r"([A-Za-z])\s*[:=]\s*(-?\d+)", text)
    if not m:
        return None
    var = m.group(1).upper()
    val = int(m.group(2))
    return var, val


def grade_csp_step_answer(answer_text: str, truth: Dict[str, Any]) -> EvaluationResult:
    correct_var = truth["next_var"]
    correct_val = truth["next_val"]

    extracted = _extract_assignment(answer_text)
    if extracted is None:
        return EvaluationResult(
            score=0.0,
            feedback=f"Nu am putut interpreta răspunsul. Scrie exact în forma X=valoare. Corect: {correct_var}={correct_val}.",
            matched={"parsed": None},
            missing={"expected": f"{correct_var}={correct_val}"},
        )

    var, val = extracted

    var_score = 1.0 if var == correct_var else 0.0
    val_score = 1.0 if val == correct_val else 0.0

    total = 0.5 * var_score + 0.5 * val_score

    if total == 1.0:
        fb = "Corect: ai ales variabila și valoarea corecte pentru următorul pas."
    else:
        fb = (
            f"Răspunsul tău: {var}={val}. "
            f"Corect: {correct_var}={correct_val}."
        )

    return EvaluationResult(
        score=total,
        feedback=fb,
        matched={"parsed": f"{var}={val}"},
        missing={"expected": f"{correct_var}={correct_val}"},
    )
