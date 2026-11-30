"""Simulación de la cohorte 2020: historial de cada colegio, nota del profesor y clases.

Ver docs/design.md (sección 2) para la correspondencia con el sistema real de Ofqual.
Toda la aleatoriedad sale de un único generador creado con la semilla de la
configuración, así que la misma configuración produce siempre el mismo resultado.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

SMALL_CLASS_MAX = 15  # Clases de hasta 15 alumnos se consideran "pequeñas" (regla de Ofqual).
MIN_GRADE, MAX_GRADE = 0, 20


@dataclass(frozen=True)
class SimulationConfig:
    """Parámetros de la simulación. `frozen=True` impide modificarlos por accidente."""

    seed: int = 2020
    historical_fraction: float = 0.5  # Parte de cada colegio que hace de "años anteriores".
    teacher_optimism: float = 1.0  # Puntos que el profesor sobreestima de media.
    # Si se indica, sustituye a `teacher_optimism` para estudiantes cuyos padres no tienen
    # secundaria. Ofqual (2020, Annex Q) cita investigación según la cual los profesores
    # sobreestiman más a los estudiantes socioeconómicamente desfavorecidos.
    teacher_optimism_low_parent_education: float | None = None
    teacher_noise_sd: float = 1.0  # Desviación típica del error del profesor.
    class_sizes: tuple[int, ...] = (5, 10, 15, 20, 30)
    exclude_zero_g3: bool = True  # G3 = 0 indica abandono, no una nota real.


def round_half_up(values) -> np.ndarray:
    """Redondea al entero más cercano; los .5 hacia arriba (como en un colegio).

    Se evita `np.round` porque redondea los .5 al par más cercano (12.5 -> 12).
    """
    return np.floor(np.asarray(values, dtype=float) + 0.5).astype(int)


def add_parent_education(students: pd.DataFrame) -> pd.DataFrame:
    """Añade `parent_education`: "high" si algún padre tiene secundaria o más (nivel >= 3)."""
    students = students.copy()
    highest = students[["Medu", "Fedu"]].max(axis=1)
    students["parent_education"] = np.where(highest >= 3, "high", "low")
    return students


def split_historical(
    students: pd.DataFrame, fraction: float, rng: np.random.Generator
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide a los estudiantes de cada colegio en "historial" y "cohorte 2020"."""
    historical_parts, cohort_parts = [], []
    for _, school_students in students.groupby("school", sort=True):
        order = rng.permutation(len(school_students))
        n_historical = int(round(fraction * len(school_students)))
        historical_parts.append(school_students.iloc[order[:n_historical]])
        cohort_parts.append(school_students.iloc[order[n_historical:]])
    return pd.concat(historical_parts), pd.concat(cohort_parts)


def simulate_teacher_grades(
    g2: np.ndarray, optimism, noise_sd: float, rng: np.random.Generator
) -> np.ndarray:
    """Nota propuesta por el profesor = G2 + optimismo + error aleatorio, entre 0 y 20.

    `optimism` puede ser un número (igual para todos) o un array (uno por estudiante).
    """
    noise = rng.normal(0.0, noise_sd, size=len(g2))
    return np.clip(round_half_up(g2 + optimism + noise), MIN_GRADE, MAX_GRADE)


def assign_classes(
    cohort: pd.DataFrame, class_sizes: tuple[int, ...], rng: np.random.Generator
) -> pd.DataFrame:
    """Reparte a la cohorte de cada colegio en clases de tamaños aleatorios.

    La última clase de cada colegio recibe a los alumnos que sobran, así que puede
    ser más pequeña que el tamaño sorteado.
    """
    cohort = cohort.copy()
    class_ids = pd.Series("", index=cohort.index, dtype=object)
    for school, school_students in cohort.groupby("school", sort=True):
        order = rng.permutation(school_students.index.to_numpy())
        start, number = 0, 0
        while start < len(order):
            size = int(rng.choice(class_sizes))
            class_ids.loc[order[start : start + size]] = f"{school}-{number:02d}"
            start += size
            number += 1
    cohort["class_id"] = class_ids
    cohort["class_size"] = cohort.groupby("class_id")["class_id"].transform("size")
    cohort["class_size_group"] = np.where(cohort["class_size"] <= SMALL_CLASS_MAX, "small", "large")
    return cohort


def build_cohort(
    students: pd.DataFrame, config: SimulationConfig
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prepara todo lo necesario para aplicar las políticas.

    Returns:
        (historical, cohort): el historial de notas de cada colegio y la cohorte 2020
        con las columnas `teacher_grade`, `class_id`, `class_size` y `class_size_group`.
    """
    rng = np.random.default_rng(config.seed)
    students = add_parent_education(students)
    if config.exclude_zero_g3:
        students = students[students["G3"] > 0]

    historical, cohort = split_historical(students, config.historical_fraction, rng)
    cohort = cohort.copy()
    optimism = np.full(len(cohort), config.teacher_optimism)
    if config.teacher_optimism_low_parent_education is not None:
        is_low = (cohort["parent_education"] == "low").to_numpy()
        optimism[is_low] = config.teacher_optimism_low_parent_education
    cohort["teacher_grade"] = simulate_teacher_grades(
        cohort["G2"].to_numpy(), optimism, config.teacher_noise_sd, rng
    )
    cohort = assign_classes(cohort, config.class_sizes, rng)
    return historical, cohort
