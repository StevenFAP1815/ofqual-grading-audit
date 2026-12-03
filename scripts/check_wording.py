"""Comprueba que los documentos del proyecto mantienen una redacción profesional.

Falla si algún documento menciona la evaluación del curso (rúbricas, puntajes, lo que "pide"
la materia o el docente), documentos guía o trabajos de otros grupos. El trabajo debe
justificar sus decisiones por motivos propios, no por una obligación externa.

No se prohíbe la palabra "puntos" sola, porque el proyecto la usa con sentido técnico
(por ejemplo, "2 puntos o más" o "MAE ≈ 1,15 puntos").

Uso (desde la raíz del proyecto):
    python scripts/check_wording.py
"""

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Documentos que leen otras personas. Los scripts no se revisan: este mismo contiene la lista.
DOCUMENTS = ["README.md", "docs/*.md", "docs/*.docx", "site/*.html", "dashboard/*.html"]

FORBIDDEN = {
    r"r[uú]brica": "rúbrica",
    r"\bpuntajes?\b": "puntaje",
    r"\|\s*puntos\s*\|": "columna de puntos en una tabla",
    r"criterios?\s+de\s+(la\s+)?evaluaci[oó]n": "criterios de evaluación",
    r"evaluaci[oó]n\s+del\s+curso": "evaluación del curso",
    r"(la\s+materia|el\s+curso|el\s+docente|el\s+profesor|la\s+profesora)\s+(pide|exige|solicita)": "lo que pide la materia o el docente",
    r"seg[uú]n\s+(el|la)\s+(docente|profesor|profesora)": "según el docente",
    r"se\s+nos\s+pidi[oó]|nos\s+piden": "lo que se nos pidió",
    r"documento\s+gu[ií]a": "documento guía",
    r"otros?\s+grupos?": "otro grupo",
    r"side_b|glucoreadmit": "repositorio de otro grupo",
}


def read_text(path: Path) -> str:
    """Devuelve el texto de un documento; en un .docx, solo el texto visible."""
    if path.suffix == ".docx":
        with zipfile.ZipFile(path) as docx:
            xml = docx.read("word/document.xml").decode("utf-8")
        return re.sub(r"<[^>]+>", " ", xml.replace("</w:p>", "\n"))
    return path.read_text(encoding="utf-8")


def main() -> int:
    problems = []
    files = sorted({f for pattern in DOCUMENTS for f in ROOT.glob(pattern)})
    for path in files:
        for number, line in enumerate(read_text(path).splitlines(), start=1):
            for pattern, label in FORBIDDEN.items():
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    where = path.relative_to(ROOT).as_posix()
                    problems.append(f"{where}:{number}: «{match.group(0)}» ({label})")
    if problems:
        print("Redacción no profesional encontrada:")
        print("\n".join(f"  {p}" for p in problems))
        return 1
    print(f"Redacción profesional en {len(files)} documentos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
