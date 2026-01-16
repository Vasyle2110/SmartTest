from __future__ import annotations

from typing import Any, Dict, Optional, Tuple, List
import random
import uuid

from smartest_core.models import Difficulty, Question

# Tree representation:
# Internal node: {"left": <node>, "right": <node>}
# Leaf: int


def _generate_full_binary_tree(rng: random.Random, depth: int, leaf_min: int, leaf_max: int):
    if depth == 0:
        return rng.randint(leaf_min, leaf_max)
    return {
        "left": _generate_full_binary_tree(rng, depth - 1, leaf_min, leaf_max),
        "right": _generate_full_binary_tree(rng, depth - 1, leaf_min, leaf_max),
    }


def _is_leaf(node) -> bool:
    return isinstance(node, int)


def alphabeta(node, depth: int, alpha: int, beta: int, maximizing: bool) -> Tuple[int, int]:
    """
    Returns (value, visited_leaves_count).
    Left-to-right expansion: always evaluate left child first, then right child.
    """
    if depth == 0 or _is_leaf(node):
        # Leaf evaluation
        return int(node), 1

    if maximizing:
        value = -10**9
        visited = 0

        # left
        v, c = alphabeta(node["left"], depth - 1, alpha, beta, False)
        visited += c
        value = max(value, v)
        alpha = max(alpha, value)
        if alpha >= beta:
            return value, visited  # prune right

        # right
        v, c = alphabeta(node["right"], depth - 1, alpha, beta, False)
        visited += c
        value = max(value, v)
        alpha = max(alpha, value)
        return value, visited

    else:
        value = 10**9
        visited = 0

        # left
        v, c = alphabeta(node["left"], depth - 1, alpha, beta, True)
        visited += c
        value = min(value, v)
        beta = min(beta, value)
        if alpha >= beta:
            return value, visited  # prune right

        # right
        v, c = alphabeta(node["right"], depth - 1, alpha, beta, True)
        visited += c
        value = min(value, v)
        beta = min(beta, value)
        return value, visited


def _tree_to_ascii(node, prefix="", is_left=True) -> str:
    """
    Pretty-print binary tree (rotated, right side on top).
    Useful for showing in UI.
    """
    if _is_leaf(node):
        return prefix + ("└── " if is_left else "┌── ") + str(node) + "\n"

    s = ""
    # right first for rotated display
    s += _tree_to_ascii(node["right"], prefix + ("    " if is_left else "│   "), False)
    s += prefix + ("└── " if is_left else "┌── ") + ("MAX/MIN") + "\n"
    s += _tree_to_ascii(node["left"], prefix + ("    " if is_left else "│   "), True)
    return s
def _tree_to_dot_with_levels(node) -> str:
    lines = [
        "digraph G {",
        "rankdir=TB;",
        'graph [splines=line, nodesep=0.45, ranksep=0.75];',
        'node [shape=circle, fontname="Arial", fontsize=12, fixedsize=true, width=0.55];',
        'edge [arrowhead=none];'
    ]

    counter = {"id": 0}

    def new_id() -> str:
        counter["id"] += 1
        return f"n{counter['id']}"

    level_nodes = {}  # level -> [node_id, ...]

    def walk(n, level: int, is_max: bool) -> str:
        nid = new_id()
        level_nodes.setdefault(level, []).append(nid)

        if _is_leaf(n):
            # leaf as box, always
            lines.append(f'{nid} [label="{n}", shape=box, fixedsize=false, width=0.9];')
            return nid

        # internal node label MAX/MIN
        label = "MAX" if is_max else "MIN"
        lines.append(f'{nid} [label="{label}"];')

        left_id = walk(n["left"], level + 1, not is_max)
        right_id = walk(n["right"], level + 1, not is_max)

        # left then right => stânga→dreapta păstrată
        lines.append(f"{nid} -> {left_id};")
        lines.append(f"{nid} -> {right_id};")
        return nid

    walk(node, 0, True)

    # Force same rank for nodes on same level (prevents weird crossings)
    for lvl, ids in level_nodes.items():
        lines.append("{rank=same; " + " ".join(ids) + " }")

    lines.append("}")
    return "\n".join(lines)



def generate_alphabeta_question(
    ab_config: Dict[str, Any],
    difficulty: Difficulty,
    seed: Optional[int] = None,
) -> Question:
    rng = random.Random(seed) if seed is not None else random.Random()

    params = ab_config["difficulty_params"][difficulty.value]
    depth = int(params["depth"])
    leaf_min = int(params["leaf_min"])
    leaf_max = int(params["leaf_max"])

    tree = _generate_full_binary_tree(rng, depth, leaf_min, leaf_max)

    # Root is MAX, alternating levels, left-to-right
    root_value, visited_leaves = alphabeta(
        tree, depth=depth, alpha=-10**9, beta=10**9, maximizing=True
    )

    prompt = (
        "Pentru arborele dat, care va fi valoarea din rădăcină și câte noduri frunze "
        "vor fi vizitate în cazul aplicării strategiei MinMax cu optimizarea Alpha-Beta?\n\n"
        "Precizări:\n"
        "- Rădăcina este nod MAX.\n"
        "- Se explorează stânga → dreapta.\n"
        "- Se aplică pruning Alpha-Beta.\n\n"
        "Cerință: scrie două valori: valoarea din rădăcină și numărul de frunze vizitate."
    )

    solution = (
        f"Valoarea din rădăcină este {root_value}. "
        f"Numărul de frunze vizitate (evaluări de frunze) este {visited_leaves}."
    )

    truth = {
        "root_value": root_value,
        "visited_leaves": visited_leaves,
        "depth": depth,
    }

    meta = {
        "tree": tree,
        "tree_ascii": _tree_to_ascii(tree),
        "tree_dot": _tree_to_dot_with_levels(tree),
    }

    qid = f"ab_{uuid.uuid4().hex[:10]}"
    return Question(
        id=qid,
        qtype="alphabeta",
        difficulty=difficulty,
        prompt=prompt,
        truth=truth,
        solution=solution,
        meta=meta,
    )
