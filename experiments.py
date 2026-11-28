import random
from color_schedule import color_schedule


def synthetic_courses(n=15, students=35, enrollment_rate=.16, seed=7):
    rng=random.Random(seed); people=[f"E{i:03}" for i in range(students)]
    return [{"id":f"A{i+1:03}","nombre":f"Asignatura {i+1}","secciones":rng.randint(1,2),
             "alumnos":set(rng.sample(people, max(1,int(students*enrollment_rate))))} for i in range(n)]


def run_sweep(graph, courses, slot_values, capacity_values, max_daily, gamma):
    rows=[]
    for slots in slot_values:
        for cap in capacity_values:
            r=color_schedule(graph,courses,slots_per_day=slots,capacity=cap,max_daily=max_daily,gamma=gamma)
            rows.append({"franjas/día":slots,"capacidad":cap,"válida":r["valid"],"días":max((d for d,_ in r["schedule"].values()),default=None),"tiempo (s)":r["seconds"]})
    return rows
