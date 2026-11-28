import pandas as pd
from data_manager import normalize_courses
from graph_builder import build_graph, ordered_vertices
from color_schedule import color_schedule, exact_chromatic_number
from metrics import violation_table


def frame(rows):
    return normalize_courses(pd.DataFrame(rows, columns=["id", "nombre", "secciones", "alumnos"]))


def test_weight_matrix_and_empty_conflict():
    df = frame([["A", "A", 1, "s1;s2"], ["B", "B", 2, "s2;s3"], ["C", "C", 1, "s4"]])
    g, w = build_graph(df)
    assert w.loc["A", "B"] == w.loc["B", "A"] == 1
    assert w.loc["A", "C"] == 0 and w.loc["A", "A"] == 0
    assert g.nodes["B"]["secciones"] == 2


def test_order_and_shared_student_no_same_slot():
    df = frame([["A", "A", 1, "s"], ["B", "B", 1, "s"], ["C", "C", 1, "x"]])
    g, _ = build_graph(df)
    assert ordered_vertices(g)[0] == "A"
    c = {r.id: {"secciones":r.secciones,"alumnos":set(r.alumnos)} for r in df.itertuples(index=False)}
    result = color_schedule(g, c, slots_per_day=2, capacity=3, max_daily=2)
    assert result["valid"]
    assert result["schedule"]["A"] != result["schedule"]["B"]
    assert violation_table(result["schedule"], c, 3, 2) == []


def test_capacity_and_clique_chromatic():
    df = frame([["A", "A", 2, "a"], ["B", "B", 1, "b"]])
    g, _ = build_graph(df)
    c = {r.id: {"secciones":r.secciones,"alumnos":set(r.alumnos)} for r in df.itertuples(index=False)}
    result = color_schedule(g, c, slots_per_day=1, capacity=2, max_days=1)
    assert not result["valid"]
    assert exact_chromatic_number(g) == 1


def test_complete_graph_chromatic_number():
    import networkx as nx
    assert exact_chromatic_number(nx.complete_graph(4)) == 4


def test_empty_graph_and_independent_courses():
    import networkx as nx
    assert exact_chromatic_number(nx.Graph()) == 0
    df = frame([["A", "A", 1, "x"], ["B", "B", 1, "y"]])
    g, _ = build_graph(df)
    c = {r.id: {"secciones":r.secciones,"alumnos":set(r.alumnos)} for r in df.itertuples(index=False)}
    result = color_schedule(g, c, slots_per_day=2, capacity=2)
    assert result["valid"] and result["schedule"]["A"] == result["schedule"]["B"]
