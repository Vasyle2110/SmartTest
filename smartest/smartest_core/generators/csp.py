from __future__ import annotations

from typing import Any, Dict, List, Tuple, Optional
import random
import uuid

from smartest_core.models import Difficulty, Question

Var = str
Domain = List[int]
Constraint = Tuple[Var, Var, str]  # (X, Y, "!=")


def _letters(n: int) -> List[str]:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if n > len(alphabet):
        raise ValueError("Too many variables for simple letter naming.")
    return list(alphabet[:n])


def _build_neq_constraints(rng: random.Random, vars_: List[str], edges_count: int) -> List[Constraint]:
    # Build random undirected edges then store as constraints X != Y
    all_pairs = [(vars_[i], vars_[j]) for i in range(len(vars_)) for j in range(i + 1, len(vars_))]
    rng.shuffle(all_pairs)
    chosen = all_pairs[: min(edges_count, len(all_pairs))]
    return [(a, b, "!=") for (a, b) in chosen]


def _neighbors(constraints: List[Constraint]) -> Dict[str, List[str]]:
    neigh: Dict[str, List[str]] = {}
    for a, b, rel in constraints:
        neigh.setdefault(a, []).append(b)
        neigh.setdefault(b, []).append(a)
    return neigh


def _is_consistent(var: str, val: int, assignment: Dict[str, int], constraints: List[Constraint]) -> bool:
    for a, b, rel in constraints:
        if rel != "!=":
            continue
        if a == var and b in assignment and assignment[b] == val:
            return False
        if b == var and a in assignment and assignment[a] == val:
            return False
    return True


def _ac3(domains: Dict[str, List[int]], constraints: List[Constraint]) -> bool:
    """
    AC-3 for != constraints.
    If Y domain is singleton {v}, remove v from X domain for X != Y.
    Returns False if any domain becomes empty.
    """
    # Build directed arcs
    queue: List[Tuple[str, str]] = []
    for a, b, rel in constraints:
        if rel == "!=":
            queue.append((a, b))
            queue.append((b, a))

    def revise(x: str, y: str) -> bool:
        revised = False
        dy = domains[y]
        if len(dy) == 1:
            v = dy[0]
            if v in domains[x]:
                domains[x] = [t for t in domains[x] if t != v]
                revised = True
        return revised

    # neighbors map for re-adding arcs
    neigh = _neighbors(constraints)

    while queue:
        x, y = queue.pop(0)
        if revise(x, y):
            if len(domains[x]) == 0:
                return False
            for z in neigh.get(x, []):
                if z != y:
                    queue.append((z, x))
    return True


def _choose_next_var(
    vars_: List[str],
    domains: Dict[str, List[int]],
    assignment: Dict[str, int],
    optimization: str,
) -> str:
    unassigned = [v for v in vars_ if v not in assignment]

    if optimization == "MRV":
        # Choose variable with smallest domain; tie-break alphabetic
        unassigned.sort(key=lambda v: (len(domains[v]), v))
        return unassigned[0]

    # FC and AC-3: default variable order alphabetic (tie-break = alphabetic)
    return sorted(unassigned)[0]


def _choose_value(var: str, domains: Dict[str, List[int]], assignment: Dict[str, int], constraints: List[Constraint]) -> Optional[int]:
    # value order: smallest first
    for val in sorted(domains[var]):
        if _is_consistent(var, val, assignment, constraints):
            return val
    return None


def _format_csp_prompt(
    vars_: List[str],
    domains: Dict[str, List[int]],
    constraints: List[Constraint],
    assignment: Dict[str, int],
    optimization: str,
) -> str:
    # Render in RO, very explicit and deterministic
    vars_str = ", ".join(vars_)
    dom_str = "; ".join([f"{v}: {sorted(domains[v])}" for v in vars_])
    cons_str = ", ".join([f"{a} != {b}" for (a, b, rel) in constraints])
    asg_str = ", ".join([f"{v}={assignment[v]}" for v in sorted(assignment)]) if assignment else "(niciuna)"

    return (
        "Care va fi asignarea variabilelor rămase date fiind variabilele, domeniile, "
        f"constrângerile și asignarea parțială, dacă am utiliza algoritmul Backtracking "
        f"cu optimizarea ({optimization}) pentru continuarea rezolvării?\n\n"
        f"Variabile: {vars_str}\n"
        f"Domenii: {dom_str}\n"
        f"Constrângeri: {cons_str}\n"
        f"Asignantare parțială: {asg_str}\n\n"
        "Reguli pentru a evita ambiguitatea:\n"
        "- Dacă trebuie ales o variabilă: tie-break = ordine alfabetică.\n"
        "- Dacă trebuie aleasă o valoare: se încearcă valorile în ordine crescătoare.\n\n"
        "Cerință: scrie DOAR următorul pas sub forma: X=valoare"
    )


def generate_csp_step_question(
    csp_config: Dict[str, Any],
    difficulty: Difficulty,
    optimization: str,  # "MRV" | "FC" | "AC-3"
    seed: Optional[int] = None,
) -> Question:
    rng = random.Random(seed) if seed is not None else random.Random()

    params = csp_config["difficulty_params"][difficulty.value]
    n_vars = rng.randint(int(params["n_vars_min"]), int(params["n_vars_max"]))
    vars_ = _letters(n_vars)

    dom_min = int(params["domain_min"])
    dom_max = int(params["domain_max"])
    base_domain = list(range(dom_min, dom_max + 1))

    # initial domains
    domains: Dict[str, List[int]] = {v: base_domain[:] for v in vars_}

    edges = rng.randint(int(params["edges_min"]), int(params["edges_max"]))
    constraints = _build_neq_constraints(rng, vars_, edges)

    # preassign 1-2 variables
    preassign_count = rng.randint(int(params["preassign_min"]), int(params["preassign_max"]))
    rng.shuffle(vars_)
    preassign_vars = vars_[:preassign_count]
    vars_ = sorted(vars_)  # keep a stable order for display/logic

    assignment: Dict[str, int] = {}
    # pick consistent preassignments
    for v in preassign_vars:
        rng.shuffle(base_domain)
        chosen = None
        for val in base_domain:
            if _is_consistent(v, val, assignment, constraints):
                chosen = val
                break
        if chosen is None:
            # fallback: restart generation if impossible
            return generate_csp_step_question(csp_config, difficulty, optimization, seed=rng.randint(0, 10**9))
        assignment[v] = chosen

    # For AC-3, compress assigned var domains to singleton then run AC-3
    working_domains = {v: domains[v][:] for v in vars_}
    for v, val in assignment.items():
        working_domains[v] = [val]

    if optimization == "AC-3":
        ok = _ac3(working_domains, constraints)
        if not ok:
            return generate_csp_step_question(csp_config, difficulty, optimization, seed=rng.randint(0, 10**9))

    # Choose next step according to optimization
    next_var = _choose_next_var(vars_, working_domains, assignment, optimization)

    next_val = _choose_value(next_var, working_domains, assignment, constraints)
    if next_val is None:
        # no valid next move; regenerate
        return generate_csp_step_question(csp_config, difficulty, optimization, seed=rng.randint(0, 10**9))

    prompt = _format_csp_prompt(vars_, working_domains, constraints, assignment, optimization)

    solution = (
        f"Următorul pas (conform regulilor date) este: {next_var}={next_val}."
    )

    truth = {
        "optimization": optimization,
        "next_var": next_var,
        "next_val": next_val,
        "vars": vars_,
        "constraints": constraints,
        "assignment": assignment,
    }

    meta = {
        "domains": working_domains,
    }

    qid = f"csp_{uuid.uuid4().hex[:10]}"
    return Question(
        id=qid,
        qtype="csp_step",
        difficulty=difficulty,
        prompt=prompt,
        truth=truth,
        solution=solution,
        meta=meta,
    )
