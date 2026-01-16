from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Tuple, Optional
import random
import uuid

from smartest_core.models import Difficulty, Question


def _rand_int(rng: random.Random, a: int, b: int) -> int:
    return rng.randint(a, b)


def _gen_n_queens_instance(rng: random.Random, params: Dict[str, Any]) -> str:
    n = _rand_int(rng, params["n_min"], params["n_max"])
    return f"N={n}"


def _gen_hanoi_instance(rng: random.Random, params: Dict[str, Any]) -> str:
    discs = _rand_int(rng, params["discs_min"], params["discs_max"])
    pegs = _rand_int(rng, params["pegs_min"], params["pegs_max"])
    return f"{discs} discs and {pegs} pegs"


def _gen_graph_coloring_instance(rng: random.Random, params: Dict[str, Any]) -> str:
    vertices = _rand_int(rng, params["vertices_min"], params["vertices_max"])
    colors = _rand_int(rng, params["colors_min"], params["colors_max"])
    return f"{vertices} vertices, {colors} colors"


def _gen_knights_tour_instance(rng: random.Random, params: Dict[str, Any]) -> str:
    size = _rand_int(rng, params["size_min"], params["size_max"])
    start_row = _rand_int(rng, 1, size)
    start_col = _rand_int(rng, 1, size)
    return f"{size}×{size} board starting at ({start_row}, {start_col})"


_INSTANCE_GENERATORS = {
    "n_queens": _gen_n_queens_instance,
    "generalized_hanoi": _gen_hanoi_instance,
    "graph_coloring": _gen_graph_coloring_instance,
    "knights_tour": _gen_knights_tour_instance,
}


def generate_strategy_choice_question(
    dataset: Dict[str, Any],
    difficulty: Difficulty,
    seed: Optional[int] = None,
) -> Question:
    """
    Generates a 'strategy choice' question (Template 1).

    Template:
    "Pentru problema <name> și instanța <instance>, care este cea mai potrivită strategie
     de rezolvare, dintre cele menţionate la curs?"
    """
    rng = random.Random(seed) if seed is not None else random.Random()

    problems = dataset["problems"]
    problem = rng.choice(problems)

    pid = problem["id"]
    name = problem["name"]

    diff_params = problem.get("difficulty_params", {})
    params = diff_params.get(difficulty.value)
    if not isinstance(params, dict):
        raise ValueError(f"Missing difficulty_params for {pid} / {difficulty.value}")

    gen_fn = _INSTANCE_GENERATORS.get(pid)
    if gen_fn is None:
        raise ValueError(f"No instance generator registered for problem id: {pid}")

    instance = gen_fn(rng, params)

    prompt = (
        f"Pentru problema {name} și instanța {instance}, care este cea mai potrivită "
        f"strategie de rezolvare, dintre cele menţionate la curs?"
    )

    truth = {
        "problem_id": pid,
        "keywords": problem.get("keywords", []),
        "keyword_aliases": problem.get("keyword_aliases", {}),
    }

    solution = str(problem.get("recommended_strategy", "")).strip()

    qid = f"sc_{uuid.uuid4().hex[:10]}"

    return Question(
        id=qid,
        qtype="strategy_choice",
        difficulty=difficulty,
        prompt=prompt,
        truth=truth,
        solution=solution,
        meta={"problem_id": pid, "problem_name": name, "instance": instance},
    )
