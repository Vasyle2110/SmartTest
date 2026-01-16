from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class Question:
    id: str
    qtype: str
    difficulty: Difficulty
    prompt: str

    # Truth data for grading (structured)
    truth: Dict[str, Any]

    # Official solution text (NOT shown during test)
    solution: str

    # Extra metadata (problem id, instance, tags, etc.)
    meta: Dict[str, Any]


@dataclass
class EvaluationResult:
    score: float  # 0..1
    feedback: str
    matched: Optional[Dict[str, Any]] = None
    missing: Optional[Dict[str, Any]] = None
