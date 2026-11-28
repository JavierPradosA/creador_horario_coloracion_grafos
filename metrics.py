import pandas as pd
import networkx as nx


def summarize(graph, courses, result, slots_per_day):
    schedule = result["schedule"]
    used = set(schedule.values())
    daily = {}
    for v, (d, _) in schedule.items(): daily[d] = daily.get(d, 0)+1
    sections = {}
    for v, color in schedule.items(): sections[color] = sections.get(color, 0)+int(courses[v]["secciones"])
    student_days = {}
    for v, (d, _) in schedule.items():
        for s in courses[v]["alumnos"]: student_days.setdefault(s, {}).setdefault(d, 0); student_days[s][d] += 1
    return {"asignaturas": graph.number_of_nodes(), "aristas": graph.number_of_edges(),
            "grado medio": (sum(dict(graph.degree()).values())/len(graph) if len(graph) else 0),
            "grado máximo": max(dict(graph.degree()).values(), default=0),
            "días utilizados": max((d for d, _ in used), default=0),
            "colores distintos usados": len(used), "franjas por día": slots_per_day,
            "secciones por franja": sections, "exámenes por día": daily,
            "exámenes diarios por alumno": student_days, "tiempo (s)": result["seconds"],
            "número cromático exacto": None}


def violation_table(schedule, courses, capacity, max_daily, slots_per_day=None, separation_mode="articulo", max_gap_days=2):
    """Tabla independiente de control: colisiones, capacidad y máximo diario."""
    violations=[]; colors={}
    for v,c in schedule.items():
        if c not in colors: colors[c]=[]
        for u in colors[c]:
            overlap=courses[u]["alumnos"] & courses[v]["alumnos"]
            if overlap: violations.append(f"Conflicto simultáneo {u}/{v}: {len(overlap)} alumno(s)")
        colors[c].append(v)
    for c,vs in colors.items():
        sections=sum(int(courses[v]["secciones"]) for v in vs)
        if sections>capacity: violations.append(f"Capacidad excedida en {c}: {sections}/{capacity}")
    students = set().union(*(c["alumnos"] for c in courses.values())) if courses else set()
    for student in students:
        exams=[(v,schedule[v]) for v in schedule if student in courses[v]["alumnos"]]
        by_day={}
        for v,(day,slot) in exams:
            by_day.setdefault(day,[]).append((v,slot))
        for day,items in by_day.items():
            if len(items)>max_daily: violations.append(f"Máximo diario excedido para {student} en día {day}: {len(items)}/{max_daily}")
            if separation_mode in ("articulo","ampliada") and slots_per_day is not None:
                ordered=sorted(items,key=lambda x:x[1])
                for (a,sa),(b,sb) in zip(ordered,ordered[1:]):
                    if sb-sa<=1: violations.append(f"Separación del artículo incumplida para {student}: {a}/{b} en día {day}")
        if separation_mode=="ampliada" and max_gap_days is not None:
            days=sorted(by_day)
            for a,b in zip(days,days[1:]):
                if b-a-1>max_gap_days: violations.append(f"Separación de días libres incumplida para {student}: días {a} y {b}")
    return violations
