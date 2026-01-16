from __future__ import annotations

from typing import Any, Dict, List, Tuple, Optional
import random
import uuid

from smartest_core.models import Difficulty, Question


Payoff = Tuple[int, int]
Matrix = List[List[Payoff]]


def _compute_pure_nash_equilibria(matrix: Matrix) -> List[Tuple[int, int]]:
    """
    Returns list of (row_idx, col_idx) equilibria in 0-based indices.
    Pure Nash equilibrium: row action is best response to column action
    AND column action is best response to row action.
    """
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0

    # Best responses for Player 1 (row player): for each column, rows maximizing u1
    best_rows_by_col = []
    for j in range(cols):
        col_payoffs = [matrix[i][j][0] for i in range(rows)]
        max_u1 = max(col_payoffs)
        best_rows = {i for i in range(rows) if matrix[i][j][0] == max_u1}
        best_rows_by_col.append(best_rows)

    # Best responses for Player 2 (col player): for each row, cols maximizing u2
    best_cols_by_row = []
    for i in range(rows):
        row_payoffs = [matrix[i][j][1] for j in range(cols)]
        max_u2 = max(row_payoffs)
        best_cols = {j for j in range(cols) if matrix[i][j][1] == max_u2}
        best_cols_by_row.append(best_cols)

    equilibria = []
    for i in range(rows):
        for j in range(cols):
            if i in best_rows_by_col[j] and j in best_cols_by_row[i]:
                equilibria.append((i, j))
    return equilibria


def _random_matrix(rng: random.Random, rows: int, cols: int, a: int, b: int) -> Matrix:
    return [[(rng.randint(a, b), rng.randint(a, b)) for _ in range(cols)] for _ in range(rows)]


def _force_one_equilibrium(rng: random.Random, matrix: Matrix, payoff_min: int, payoff_max: int) -> Tuple[int, int]:
    """
    Modifies the matrix so that a randomly chosen cell becomes a pure Nash equilibrium.
    Keeps changes simple: raise u1 in that cell above others in same column,
    raise u2 in that cell above others in same row.
    Returns the equilibrium cell (i,j) in 0-based indices.
    """
    rows = len(matrix)
    cols = len(matrix[0])
    i = rng.randrange(rows)
    j = rng.randrange(cols)

    # Make (i,j) best for Player 1 in column j
    # Set u1(i,j) to something strictly bigger than max u1 in column j
    current_max_u1 = max(matrix[r][j][0] for r in range(rows))
    target_u1 = min(payoff_max, current_max_u1 + 1)
    # If already at payoff_max, decrease others in column if needed
    if target_u1 == payoff_max and any(matrix[r][j][0] == payoff_max and r != i for r in range(rows)):
        # push others down a bit
        for r in range(rows):
            if r != i and matrix[r][j][0] >= payoff_max:
                matrix[r][j] = (payoff_max - 1, matrix[r][j][1])
    matrix[i][j] = (target_u1, matrix[i][j][1])

    # Make (i,j) best for Player 2 in row i
    current_max_u2 = max(matrix[i][c][1] for c in range(cols))
    target_u2 = min(payoff_max, current_max_u2 + 1)
    if target_u2 == payoff_max and any(matrix[i][c][1] == payoff_max and c != j for c in range(cols)):
        for c in range(cols):
            if c != j and matrix[i][c][1] >= payoff_max:
                matrix[i][c] = (matrix[i][c][0], payoff_max - 1)
    matrix[i][j] = (matrix[i][j][0], target_u2)

    return (i, j)


def generate_nash_question(
    nash_config: Dict[str, Any],
    difficulty: Difficulty,
    seed: Optional[int] = None,
) -> Question:
    """
    Template 2:
    'Pentru jocul dat în forma normală (în matricea atașată), există echilibru Nash pur?
     Care este acesta?'
    """
    rng = random.Random(seed) if seed is not None else random.Random()

    params = nash_config["difficulty_params"][difficulty.value]
    rows = int(params["rows"])
    cols = int(params["cols"])
    payoff_min = int(params["payoff_min"])
    payoff_max = int(params["payoff_max"])
    ensure_eq = bool(params.get("ensure_equilibrium", False))

    matrix = _random_matrix(rng, rows, cols, payoff_min, payoff_max)

    forced_cell = None
    if ensure_eq:
        forced_cell = _force_one_equilibrium(rng, matrix, payoff_min, payoff_max)

    equilibria = _compute_pure_nash_equilibria(matrix)

    # Format solution text in RO
    if equilibria:
        eq_1based = [(i + 1, j + 1) for (i, j) in equilibria]
        sol = (
            "Da, există cel puțin un echilibru Nash pur. "
            f"Echilibre Nash pure (rând, coloană) sunt: {eq_1based}."
        )
    else:
        sol = "Nu, nu există echilibru Nash pur pentru această matrice."

    prompt = (
        "Pentru jocul dat în forma normală (în matricea atașată), există echilibru Nash pur? "
        "Care este acesta?"
    )

    qid = f"nash_{uuid.uuid4().hex[:10]}"

    truth = {
        "rows": rows,
        "cols": cols,
        "equilibria_0based": equilibria,  # for exact grading
    }

    meta = {
        "matrix": matrix,
        "forced_equilibrium_cell_0based": forced_cell,
    }

    return Question(
        id=qid,
        qtype="nash_pure",
        difficulty=difficulty,
        prompt=prompt,
        truth=truth,
        solution=sol,
        meta=meta,
    )
