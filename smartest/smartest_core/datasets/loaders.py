from __future__ import annotations
from typing import Any, Dict
import yaml


def load_strategy_choice_dataset(path: str) -> Dict[str, Any]:
    """
    Load YAML dataset for strategy_choice question type.

    Returns the parsed dict and performs minimal validation.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("Dataset YAML must be a mapping (dict).")

    if data.get("question_type") != "strategy_choice":
        raise ValueError("Expected question_type: strategy_choice")

    problems = data.get("problems")
    if not isinstance(problems, list) or not problems:
        raise ValueError("Dataset must contain non-empty 'problems' list.")

    # Normalize keywords + aliases to lowercase
    for p in problems:
        if "id" not in p or "name" not in p:
            raise ValueError("Each problem must have 'id' and 'name'.")
        p["keywords"] = [str(k).strip().lower() for k in p.get("keywords", [])]

        aliases = p.get("keyword_aliases", {})
        if not isinstance(aliases, dict):
            aliases = {}
        norm_aliases: Dict[str, list] = {}
        for canonical, alist in aliases.items():
            canonical_l = str(canonical).strip().lower()
            if not isinstance(alist, list):
                continue
            norm_aliases[canonical_l] = [str(x).strip().lower() for x in alist]
        p["keyword_aliases"] = norm_aliases

    return data
def load_nash_dataset(path: str) -> Dict[str, Any]:
    """
    Load YAML config for nash_pure question type.
    Contains difficulty_params.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("Nash YAML must be a mapping (dict).")

    if data.get("question_type") != "nash_pure":
        raise ValueError("Expected question_type: nash_pure")

    dp = data.get("difficulty_params")
    if not isinstance(dp, dict):
        raise ValueError("Missing difficulty_params in nash dataset.")

    return data
def load_csp_dataset(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("CSP YAML must be a mapping (dict).")
    if data.get("question_type") != "csp_step":
        raise ValueError("Expected question_type: csp_step")
    dp = data.get("difficulty_params")
    if not isinstance(dp, dict):
        raise ValueError("Missing difficulty_params in csp dataset.")
    return data
def load_alphabeta_dataset(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("AlphaBeta YAML must be a mapping (dict).")
    if data.get("question_type") != "alphabeta":
        raise ValueError("Expected question_type: alphabeta")
    dp = data.get("difficulty_params")
    if not isinstance(dp, dict):
        raise ValueError("Missing difficulty_params in alphabeta dataset.")
    return data


