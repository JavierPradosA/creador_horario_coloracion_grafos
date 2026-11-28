"""Comprobaciones de restricciones individuales y capacidad."""
from collections import defaultdict


def candidate_reasons(course, day, slot, schedule, courses, capacity_left, max_daily, separation_mode="articulo", max_gap_days=2):
    reasons = []
    sections = int(courses[course]["secciones"])
    if capacity_left.get((day, slot), 0) < sections:
        reasons.append("capacidad insuficiente")
    students = courses[course]["alumnos"]
    per_day = defaultdict(int)
    for other, (od, os) in schedule.items():
        common = students & courses[other]["alumnos"]
        if common and od == day:
            per_day[day] += 1
            if os == slot:
                reasons.append("conflicto simultáneo (alumno compartido)")
            if separation_mode in ("articulo", "ampliada") and os != slot and abs(os-slot) <= 1:
                reasons.append("separación mínima del pseudocódigo: D2=0 y D1≤1")
    # Maximum daily exams is per student, not per course.
    if max_daily is not None:
        for student in students:
            count = sum(1 for other, (od, _) in schedule.items() if od == day and student in courses[other]["alumnos"])
            if count >= max_daily:
                reasons.append(f"un alumno superaría el máximo diario ({max_daily})")
                break
    if separation_mode == "ampliada" and max_gap_days is not None:
        # The article states no more than x days between successive exams: consecutive exam-day gap <= x+1.
        for student in students:
            days = sorted({d for other, (d, _) in schedule.items() if student in courses[other]["alumnos"]} | {day})
            if any(b-a-1 > max_gap_days for a, b in zip(days, days[1:])):
                reasons.append(f"separación superior a {max_gap_days} días libres")
                break
    return list(dict.fromkeys(reasons))
