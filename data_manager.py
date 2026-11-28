"""Entrada y validación de instancias de planificación."""
from __future__ import annotations
import io
import pandas as pd


def sample_data():
    # Ejemplo didáctico pequeño con conflictos y secciones distintas.
    courses = pd.DataFrame([
        {"id": "MAT101", "nombre": "Álgebra", "secciones": 2, "alumnos": "A01 A02 A03 A04"},
        {"id": "FIS101", "nombre": "Física", "secciones": 1, "alumnos": "A02 A03 A05"},
        {"id": "PROG", "nombre": "Programación", "secciones": 2, "alumnos": "A01 A05 A06"},
        {"id": "EST", "nombre": "Estadística", "secciones": 1, "alumnos": "A03 A04 A06"},
        {"id": "HIS", "nombre": "Historia", "secciones": 1, "alumnos": "A07 A08"},
    ])
    return courses


def normalize_courses(frame: pd.DataFrame) -> pd.DataFrame:
    required = {"id", "nombre", "secciones", "alumnos"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
    out = frame[list(required)].copy()
    out["id"] = out["id"].astype(str).str.strip()
    out["nombre"] = out["nombre"].astype(str).str.strip()
    out["secciones"] = pd.to_numeric(out["secciones"], errors="raise").astype(int)
    out["alumnos"] = out["alumnos"].fillna("").astype(str).map(
        lambda s: sorted(set(x.strip() for x in s.replace(",", " ").replace(";", " ").split() if x.strip()))
    )
    if out.id.eq("").any() or out.id.duplicated().any():
        raise ValueError("Cada asignatura necesita un identificador único y no vacío.")
    if (out.secciones < 1).any():
        raise ValueError("Cada asignatura debe tener al menos una sección.")
    return out.sort_values("id", kind="stable").reset_index(drop=True)


def read_csv(upload) -> pd.DataFrame:
    return normalize_courses(pd.read_csv(upload))


def export_csv(frame: pd.DataFrame) -> bytes:
    out = frame.copy()
    out["alumnos"] = out.alumnos.map(lambda xs: ";".join(xs) if isinstance(xs, list) else str(xs))
    return out.to_csv(index=False).encode("utf-8-sig")
