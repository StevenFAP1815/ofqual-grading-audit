"""Las 4 políticas de asignación de notas definidas en docs/design.md (sección 3).

A: Ofqual 2020   B: mezcla 50/50   C: solo profesor   D: Ofqual + apelación
"""

import numpy as np
import pandas as pd

from ofqual_audit.simulation import round_half_up

APPEAL_THRESHOLD = 2  # Puntos de rebaja a partir de los cuales se puede apelar.

# Probabilidad de apelar según la educación de los padres (escenario D-desigual).
# Son SUPUESTOS declarados en docs/design.md, no datos medidos.
UNEQUAL_APPEAL_PROBABILITY = {"high": 0.8, "low": 0.4}


def teacher_weight(class_size: int) -> float:
    """Peso de la nota del profesor según el tamaño de la clase (regla de Ofqual).

    <= 5 alumnos: solo profesor (1.0) · 6-15: transición lineal · > 15: solo algoritmo (0.0).
    """
    if class_size <= 5:
        return 1.0
    if class_size <= 15:
        return (15 - class_size) / 10
    return 0.0


def statistical_grades(
    cohort: pd.DataFrame, historical: pd.DataFrame, rng: np.random.Generator
) -> pd.Series:
    """Encaja el ranking del profesor en la distribución histórica del colegio.

    Para cada clase: se ordena a los alumnos por la nota del profesor (empates al azar),
    se calcula su percentil dentro de la clase y se le asigna la nota histórica de su
    colegio en ese mismo percentil.
    """
    grades = pd.Series(0, index=cohort.index, dtype=int)
    for _, members in cohort.groupby("class_id", sort=True):
        school = members["school"].iloc[0]
        history = historical.loc[historical["school"] == school, "G3"].to_numpy()

        tiebreak = rng.permutation(len(members))
        # np.lexsort ordena por la ÚLTIMA clave primero: nota del profesor y luego desempate.
        order_low_to_high = np.lexsort((tiebreak, members["teacher_grade"].to_numpy()))
        percentiles = np.empty(len(members))
        percentiles[order_low_to_high] = (np.arange(len(members)) + 0.5) / len(members)

        # "inverted_cdf" devuelve siempre una nota que existe en el historial.
        class_grades = np.quantile(history, percentiles, method="inverted_cdf")
        grades.loc[members.index] = class_grades.astype(int)
    return grades


def policy_a_ofqual(
    cohort: pd.DataFrame, historical: pd.DataFrame, rng: np.random.Generator
) -> pd.Series:
    """Política A: algoritmo estadístico con la excepción de las clases pequeñas."""
    statistical = statistical_grades(cohort, historical, rng)
    weights = cohort["class_size"].map(teacher_weight)
    blended = weights * cohort["teacher_grade"] + (1 - weights) * statistical
    return pd.Series(round_half_up(blended), index=cohort.index)


def policy_b_blend(cohort: pd.DataFrame, grades_a: pd.Series) -> pd.Series:
    """Política B: mitad resultado de la política A, mitad nota del profesor."""
    blended = 0.5 * grades_a + 0.5 * cohort["teacher_grade"]
    return pd.Series(round_half_up(blended), index=cohort.index)


def policy_c_teacher(cohort: pd.DataFrame) -> pd.Series:
    """Política C: la nota propuesta por el profesor, sin algoritmo."""
    return cohort["teacher_grade"].astype(int).copy()


def appeal_probabilities(
    cohort: pd.DataFrame, scenario: str, unequal: dict[str, float] | None = None
) -> pd.Series:
    """Probabilidad de que cada estudiante apele si tiene derecho a hacerlo.

    Args:
        scenario: "equal" (todos apelan) o "unequal" (depende de la educación de los padres).
        unequal: probabilidades del escenario desigual; por defecto UNEQUAL_APPEAL_PROBABILITY.
    """
    if scenario == "equal":
        return pd.Series(1.0, index=cohort.index)
    if scenario == "unequal":
        mapping = unequal if unequal is not None else UNEQUAL_APPEAL_PROBABILITY
        return cohort["parent_education"].map(mapping).astype(float)
    raise ValueError(f"Escenario desconocido: {scenario!r}. Opciones: equal, unequal")


def policy_d_appeals(
    cohort: pd.DataFrame,
    grades_a: pd.Series,
    probabilities: pd.Series,
    rng: np.random.Generator,
) -> tuple[pd.Series, pd.Series]:
    """Política D: la política A más un proceso de apelación con revisión humana.

    Puede apelar quien haya recibido APPEAL_THRESHOLD o más puntos menos que la nota
    del profesor. Si apela, la revisión humana le asigna la nota del profesor.

    Returns:
        (grades, appealed): las notas finales y quién apeló.
    """
    eligible = (cohort["teacher_grade"] - grades_a) >= APPEAL_THRESHOLD
    draws = rng.random(len(cohort))
    appealed = eligible & (draws < probabilities.to_numpy())
    grades = grades_a.where(~appealed, cohort["teacher_grade"]).astype(int)
    return grades, appealed


def run_policies(
    cohort: pd.DataFrame,
    historical: pd.DataFrame,
    seed: int,
    unequal_appeal_probability: dict[str, float] | None = None,
) -> pd.DataFrame:
    """Aplica todas las políticas y devuelve una columna de notas por política.

    Se usan generadores separados para el desempate (A) y las apelaciones (D), así
    cambiar una parte del experimento no altera los sorteos de la otra.
    """
    ranking_rng = np.random.default_rng([seed, 1])
    appeals_rng = np.random.default_rng([seed, 2])

    grades_a = policy_a_ofqual(cohort, historical, ranking_rng)
    grades_d_equal, _ = policy_d_appeals(
        cohort, grades_a, appeal_probabilities(cohort, "equal"), appeals_rng
    )
    grades_d_unequal, _ = policy_d_appeals(
        cohort,
        grades_a,
        appeal_probabilities(cohort, "unequal", unequal_appeal_probability),
        appeals_rng,
    )
    return pd.DataFrame(
        {
            "A_ofqual": grades_a,
            "B_blend": policy_b_blend(cohort, grades_a),
            "C_teacher": policy_c_teacher(cohort),
            "D_appeal_equal": grades_d_equal,
            "D_appeal_unequal": grades_d_unequal,
        },
        index=cohort.index,
    )
