"""Comprueba que los datos de identificación del proyecto son coherentes en todos los archivos.

La fuente única de verdad es la portada (front matter) de docs/report.md: autor, docente,
materia, afiliación y fecha. Este script verifica que los demás archivos que muestran esos
datos (README, licencia, portada del sitio, informe en Word y presentación) dicen lo mismo.

Uso (desde la raíz del proyecto):
    python scripts/check_metadata.py

Devuelve código de salida 0 si todo coincide y 1 si encuentra alguna diferencia, para que la
integración continua marque el commit en rojo.
"""

import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs" / "report.md"
UNIVERSITY = 'Universidad Católica Boliviana "San Pablo"'


def read_front_matter(path: Path) -> dict[str, str]:
    """Lee los pares 'clave: valor' entre las dos primeras líneas '---' del Markdown."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path} no empieza con una portada '---'")
    metadata = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return metadata
        key, _, value = line.partition(":")
        metadata[key.strip()] = value.strip()
    raise ValueError(f"{path}: la portada no tiene línea de cierre '---'")


def read_docx_text(path: Path) -> str:
    """Devuelve el XML del cuerpo de un .docx (un .docx es un archivo ZIP)."""
    with zipfile.ZipFile(path) as docx:
        return docx.read("word/document.xml").decode("utf-8")


def main() -> int:
    meta = read_front_matter(REPORT)
    author, instructor = meta["author"], meta["instructor"]
    course, date = meta["course"], meta["date"]

    # Qué dato debe aparecer en qué archivo. La presentación es local (no se sube a Git),
    # así que solo se comprueba si existe.
    checks = {
        "README.md": [author, instructor, course, UNIVERSITY],
        "LICENSE": [author],
        "site/index.html": [author],
        "docs/ofqual_audit_report.docx": [author, instructor, course, date],
        "presentation/auditoria_etica_ofqual.html": [author, instructor, course, date],
    }

    if UNIVERSITY not in meta["affiliation"]:
        print(f"ERROR docs/report.md: la afiliación no contiene {UNIVERSITY}")
        return 1

    errors = 0
    for relative_path, expected_values in checks.items():
        path = ROOT / relative_path
        if not path.exists():
            print(f"OMITIDO {relative_path}: no existe en esta copia del proyecto")
            continue
        if path.suffix == ".docx":
            text = read_docx_text(path)
        else:
            text = path.read_text(encoding="utf-8")
        missing = [value for value in expected_values if value not in text]
        if missing:
            errors += 1
            print(f"ERROR {relative_path}: falta {missing}")
        else:
            print(f"OK {relative_path}")

    if errors:
        print(f"\n{errors} archivo(s) no coinciden con la portada de docs/report.md")
        return 1
    print("\nTodos los datos de identificación coinciden con docs/report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
