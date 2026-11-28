"""Color Schedule inspirado en Malkawi et al. (2008), sección 3.1."""
from collections import defaultdict
from time import perf_counter
from graph_builder import ordered_vertices
from constraints import candidate_reasons


def color_schedule(graph, courses, slots_per_day=3, capacity=4, max_daily=2, gamma=3,
                   max_days=None, separation_mode="articulo", max_gap_days=2):
    start = perf_counter()
    order = ordered_vertices(graph)
    schedule, log = {}, []
    # CL(color) is residual concurrent sessions; each assignment consumes sections.
    max_days = max_days or max(1, len(graph))
    capacity_left = defaultdict(lambda: int(capacity), {
        (day, slot): int(capacity)
        for day in range(1, max_days + 1)
        for slot in range(1, slots_per_day + 1)
    })
    for pos, course in enumerate(order):
        assigned = None
        # Literal first-node routine: first color with enough residual concurrency.
        candidate_colors = [(d, s) for d in range(1, max_days+1) for s in range(1, slots_per_day+1)]
        for day, slot in candidate_colors:
            reasons = candidate_reasons(course, day, slot, schedule, courses, capacity_left, max_daily, separation_mode, max_gap_days)
            # All adjacent vertices must have a distinct color; student overlap is the defining conflict.
            if any(other in schedule and schedule[other] == (day, slot) for other in graph.neighbors(course)):
                reasons.append("vecino del grafo ya usa este color")
            log.append({"paso": len(log)+1, "asignatura": course, "día evaluado": day, "franja evaluada": slot,
                        "rechazo": "; ".join(dict.fromkeys(reasons)), "capacidad antes": capacity_left[(day, slot)],
                        "resultado": "descartado" if reasons else "seleccionado"})
            if not reasons:
                assigned = (day, slot)
                break
        if assigned is None:
            return {"valid": False, "schedule": schedule, "order": order, "log": log,
                    "failure": f"Sin color factible para {course}; prueba más días/capacidad o revisa las restricciones.",
                    "seconds": perf_counter()-start}
        schedule[course] = assigned
        capacity_left[assigned] -= int(courses[course]["secciones"])
        log[-1]["asignación"] = f"Día {assigned[0]}, franja {assigned[1]}"
    return {"valid": True, "schedule": schedule, "order": order, "log": log, "failure": None,
            "capacity_left": dict(capacity_left), "seconds": perf_counter()-start, "gamma": gamma}


def exact_chromatic_number(graph):
    """Backtracking exacto para grafos pequeños; devuelve None para n>22."""
    nodes = sorted(graph, key=lambda v: -graph.degree(v))
    if not nodes: return 0
    if len(nodes) > 22:
        return None
    colors = {}
    def search(i, k):
        if i == len(nodes): return True
        v = nodes[i]
        used = {colors[u] for u in graph.neighbors(v) if u in colors}
        for c in range(min(k, len(used)+1)):
            if c not in used:
                colors[v] = c
                if search(i+1, k): return True
                del colors[v]
        return False
    for k in range(1, max(2, len(nodes)+1)):
        colors.clear()
        if search(0, k): return k
    return 0
