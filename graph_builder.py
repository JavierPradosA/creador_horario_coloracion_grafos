"""Grafo ponderado: una arista pesa el número de alumnos compartidos."""
import pandas as pd
import networkx as nx


def build_graph(courses: pd.DataFrame):
    graph = nx.Graph()
    for row in courses.itertuples(index=False):
        graph.add_node(row.id, nombre=row.nombre, secciones=int(row.secciones), alumnos=set(row.alumnos))
    ids = list(graph.nodes)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            weight = len(graph.nodes[a]["alumnos"] & graph.nodes[b]["alumnos"])
            if weight:
                graph.add_edge(a, b, weight=weight)
    matrix = pd.DataFrame(0, index=ids, columns=ids, dtype=int)
    for a, b, data in graph.edges(data=True):
        matrix.loc[a, b] = matrix.loc[b, a] = data["weight"]
    return graph, matrix


def ordered_vertices(graph):
    return sorted(graph.nodes, key=lambda v: (-graph.degree(v), -max((d["weight"] for _, _, d in graph.edges(v, data=True)), default=0), str(v)))
