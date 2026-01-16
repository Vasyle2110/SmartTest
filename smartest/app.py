import streamlit as st
from pathlib import Path

from smartest_core.models import Difficulty
from smartest_core.datasets import load_strategy_choice_dataset, load_nash_dataset
from smartest_core.generators import generate_strategy_choice_question, generate_nash_question
from smartest_core.graders import grade_strategy_choice_answer, grade_nash_answer
from smartest_core.datasets import load_csp_dataset
from smartest_core.generators import generate_csp_step_question
from smartest_core.graders import grade_csp_step_answer
from smartest_core.datasets import load_alphabeta_dataset
from smartest_core.generators import generate_alphabeta_question
from smartest_core.graders import grade_alphabeta_answer




BASE_DIR = Path(__file__).parent
STRATEGY_DATASET_PATH = BASE_DIR / "data" / "knowledge" / "strategy_choice.yml"
NASH_DATASET_PATH = BASE_DIR / "data" / "knowledge" / "nash.yml"
CSP_DATASET_PATH = BASE_DIR / "data" / "knowledge" / "csp.yml"
ALPHABETA_DATASET_PATH = BASE_DIR / "data" / "knowledge" / "alphabeta.yml"



def render_payoff_matrix(matrix):
    """
    Render matrix as a markdown table.
    Rows = Player 1 actions, Cols = Player 2 actions.
    Cell = (u1, u2)
    """
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0

    headers = [""] + [f"C{j+1}" for j in range(cols)]
    md = "| " + " | ".join(headers) + " |\n"
    md += "| " + " | ".join(["---"] * len(headers)) + " |\n"

    for i in range(rows):
        row = [f"R{i+1}"]
        for j in range(cols):
            u1, u2 = matrix[i][j]
            row.append(f"({u1}, {u2})")
        md += "| " + " | ".join(row) + " |\n"

    return md


def tab_strategy_choice():
    st.header("Template 1: Strategie potrivită")

    dataset = load_strategy_choice_dataset(str(STRATEGY_DATASET_PATH))

    col1, col2 = st.columns(2)
    with col1:
        diff_str = st.selectbox("Dificultate", ["easy", "medium", "hard"], index=0, key="sc_diff")
    with col2:
        seed = st.number_input("Seed (opțional)", value=0, step=1, key="sc_seed")

    use_seed = st.checkbox("Folosește seed", value=False, key="sc_use_seed")

    if "sc_question" not in st.session_state:
        st.session_state["sc_question"] = None
        st.session_state["sc_eval"] = None

    if st.button("Generează întrebare", key="sc_gen"):
        difficulty = Difficulty(diff_str)
        q = generate_strategy_choice_question(
            dataset=dataset,
            difficulty=difficulty,
            seed=int(seed) if use_seed else None,
        )
        st.session_state["sc_question"] = q
        st.session_state["sc_eval"] = None

    q = st.session_state.get("sc_question")
    if q is None:
        st.info("Apasă «Generează întrebare» ca să începi.")
        return

    st.subheader("Întrebare")
    st.write(q.prompt)

    st.subheader("Răspunsul tău")
    ans = st.text_area("Scrie răspunsul aici", height=140, key="sc_ans")

    if st.button("Evaluează", key="sc_grade"):
        res = grade_strategy_choice_answer(ans, q.truth)
        st.session_state["sc_eval"] = res

    res = st.session_state.get("sc_eval")
    if res:
        st.subheader("Rezultat")
        st.write(f"**Scor:** {res.score*100:.0f}%")
        st.write(res.feedback)

        with st.expander("Vezi soluția corectă (pentru studiu)"):
            st.write(q.solution)

        with st.expander("Detalii evaluare"):
            st.json({
                "matched": res.matched,
                "missing": res.missing,
                "meta": q.meta,
            })


def tab_nash():
    st.header("Template 2: Nash pur (joc în forma normală)")

    nash_cfg = load_nash_dataset(str(NASH_DATASET_PATH))

    col1, col2 = st.columns(2)
    with col1:
        diff_str = st.selectbox("Dificultate", ["easy", "medium", "hard"], index=0, key="nash_diff")
    with col2:
        seed = st.number_input("Seed (opțional)", value=0, step=1, key="nash_seed")

    use_seed = st.checkbox("Folosește seed", value=False, key="nash_use_seed")

    if "nash_question" not in st.session_state:
        st.session_state["nash_question"] = None
        st.session_state["nash_eval"] = None

    if st.button("Generează joc", key="nash_gen"):
        difficulty = Difficulty(diff_str)
        q = generate_nash_question(
            nash_config=nash_cfg,
            difficulty=difficulty,
            seed=int(seed) if use_seed else None,
        )
        st.session_state["nash_question"] = q
        st.session_state["nash_eval"] = None

    q = st.session_state.get("nash_question")
    if q is None:
        st.info("Apasă «Generează joc» ca să începi.")
        return

    st.subheader("Întrebare")
    st.write(q.prompt)

    st.subheader("Matricea de payoff-uri (u1, u2)")
    st.markdown(render_payoff_matrix(q.meta["matrix"]))

    st.subheader("Răspunsul tău")
    st.write("Scrie: **Da/Nu** și dacă există, dă coordonata (rând, coloană), ex: **(2,1)**.")
    ans = st.text_area("Răspuns", height=120, key="nash_ans")

    if st.button("Evaluează", key="nash_grade"):
        res = grade_nash_answer(ans, q.truth)
        st.session_state["nash_eval"] = res

    res = st.session_state.get("nash_eval")
    if res:
        st.subheader("Rezultat")
        st.write(f"**Scor:** {res.score*100:.0f}%")
        st.write(res.feedback)

        with st.expander("Vezi soluția corectă (pentru studiu)"):
            st.write(q.solution)

        with st.expander("Detalii evaluare"):
            st.json({
                "true_equilibria_1based": [(i+1, j+1) for (i, j) in q.truth["equilibria_0based"]],
                "meta": q.meta,
            })

def tab_csp():
        st.header("Template 3: CSP – Backtracking cu MRV / FC / AC-3 (următorul pas)")

        csp_cfg = load_csp_dataset(str(CSP_DATASET_PATH))

        col1, col2 = st.columns(2)
        with col1:
            diff_str = st.selectbox("Dificultate", ["easy", "medium", "hard"], index=0, key="csp_diff")
        with col2:
            seed = st.number_input("Seed (opțional)", value=0, step=1, key="csp_seed")

        use_seed = st.checkbox("Folosește seed", value=False, key="csp_use_seed")

        opt = st.selectbox("Optimizare", ["MRV", "FC", "AC-3"], index=0, key="csp_opt")

        if "csp_question" not in st.session_state:
            st.session_state["csp_question"] = None
            st.session_state["csp_eval"] = None

        if st.button("Generează CSP", key="csp_gen"):
            difficulty = Difficulty(diff_str)
            q = generate_csp_step_question(
                csp_config=csp_cfg,
                difficulty=difficulty,
                optimization=opt,
                seed=int(seed) if use_seed else None,
            )
            st.session_state["csp_question"] = q
            st.session_state["csp_eval"] = None

        q = st.session_state.get("csp_question")
        if q is None:
            st.info("Apasă «Generează CSP» ca să începi.")
            return

        st.subheader("Întrebare")
        st.text(q.prompt)

        st.subheader("Răspunsul tău")
        ans = st.text_input("Scrie în forma X=valoare (ex: A=2)", key="csp_ans")

        if st.button("Evaluează", key="csp_grade"):
            res = grade_csp_step_answer(ans, q.truth)
            st.session_state["csp_eval"] = res

        res = st.session_state.get("csp_eval")
        if res:
            st.subheader("Rezultat")
            st.write(f"**Scor:** {res.score * 100:.0f}%")
            st.write(res.feedback)

            with st.expander("Vezi soluția corectă (pentru studiu)"):
                st.write(q.solution)

            with st.expander("Detalii instanță (debug)"):
                st.json({
                    "optimization": q.truth["optimization"],
                    "correct": f"{q.truth['next_var']}={q.truth['next_val']}",
                    "assignment": q.truth["assignment"],
                    "constraints": [f"{a}!={b}" for (a, b, rel) in q.truth["constraints"]],
                    "domains": q.meta["domains"],
                })

def tab_alphabeta():
    st.header("Template 4: Minimax + Alpha-Beta (stânga → dreapta)")

    ab_cfg = load_alphabeta_dataset(str(ALPHABETA_DATASET_PATH))

    col1, col2 = st.columns(2)
    with col1:
        diff_str = st.selectbox("Dificultate", ["easy", "medium", "hard"], index=0, key="ab_diff")
    with col2:
        seed = st.number_input("Seed (opțional)", value=0, step=1, key="ab_seed")

    use_seed = st.checkbox("Folosește seed", value=False, key="ab_use_seed")

    if "ab_question" not in st.session_state:
        st.session_state["ab_question"] = None
        st.session_state["ab_eval"] = None

    if st.button("Generează arbore", key="ab_gen"):
        difficulty = Difficulty(diff_str)
        q = generate_alphabeta_question(
            ab_config=ab_cfg,
            difficulty=difficulty,
            seed=int(seed) if use_seed else None,
        )
        st.session_state["ab_question"] = q
        st.session_state["ab_eval"] = None

    q = st.session_state.get("ab_question")
    if q is None:
        st.info("Apasă «Generează arbore» ca să începi.")
        return

    st.subheader("Întrebare")
    st.text(q.prompt)

    st.subheader("Arbore (afișare text, explorare stânga→dreapta în cod)")
    st.graphviz_chart(q.meta["tree_dot"])


    st.subheader("Răspunsul tău")
    st.write("Scrie două numere: **valoarea din rădăcină** și **numărul de frunze vizitate** (în această ordine).")
    ans = st.text_input("Exemplu: 8 5", key="ab_ans")

    if st.button("Evaluează", key="ab_grade"):
        res = grade_alphabeta_answer(ans, q.truth)
        st.session_state["ab_eval"] = res

    res = st.session_state.get("ab_eval")
    if res:
        st.subheader("Rezultat")
        st.write(f"**Scor:** {res.score*100:.0f}%")
        st.write(res.feedback)

        with st.expander("Vezi soluția corectă (pentru studiu)"):
            st.write(q.solution)

        with st.expander("Detalii (debug)"):
            st.json({
                "depth": q.truth["depth"],
                "root_value": q.truth["root_value"],
                "visited_leaves": q.truth["visited_leaves"],
            })

def main():
    st.set_page_config(page_title="SmarTest", layout="centered")
    st.title("SmarTest")

    tabs = st.tabs([
        "Template 1 – Strategie",
        "Template 2 – Nash pur",
        "Template 3 – CSP",
        "Template 4 – Alpha-Beta"
    ])
    with tabs[0]:
        tab_strategy_choice()
    with tabs[1]:
        tab_nash()
    with tabs[2]:
        tab_csp()
    with tabs[3]:
        tab_alphabeta()


if __name__ == "__main__":
    main()
