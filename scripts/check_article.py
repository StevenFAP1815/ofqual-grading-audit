"""Comprueba que docs/article.md cumple las reglas de formato del artículo de revista.

Reglas comprobadas:
  - Título en español de 12 palabras como máximo.
  - Resumen, Abstract y Resumo de 200 palabras como máximo cada uno.
  - De 3 a 5 palabras clave por idioma, en minúsculas, presentes en el título y en el resumen.
  - De 10 a 50 referencias, en orden alfabético y con enlace en al menos el 90 %.
  - Cada referencia está citada en el texto y cada cita del texto tiene su referencia.
  - Sin citas en la Metodología y sin listas con viñetas.
  - Tablas y figuras numeradas en orden y mencionadas en el texto.

Uso (desde la raíz del proyecto):
    python scripts/check_article.py

Devuelve 0 si todo se cumple y 1 si algo falla, para que la integración continua lo marque.
"""

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTICLE = ROOT / "docs" / "article.md"

# Cómo se cita en el texto cada referencia cuyo autor no es una persona.
CITATION_ALIASES = {
    "Office of Qualifications and Examinations Regulation": "Ofqual",
    "Reglamento (UE)": "Reglamento [UE]",
}
ABSTRACTS = {"es": "Resumen", "en": "Abstract", "pt": "Resumo"}
MAX_TITLE_WORDS = 12
MAX_ABSTRACT_WORDS = 200
CITATION = re.compile(
    r"([A-ZÁÉÍÓÚ][\w\-]+(?: \[UE\] \d{4}/\d+)?)(?: et al\.| y [A-ZÁÉÍÓÚ][\w\-]+)?"
    r"(?:, | \()(\d{4}[a-z]?)")


def read_article(path: Path) -> tuple[dict, dict[str, str]]:
    """Devuelve la portada (clave: valor) y el texto de cada sección de nivel 1."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise ValueError(f"{path} debe empezar con una portada entre líneas ---")
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    body = re.sub(r"<!--.*?-->", "", text[match.end():], flags=re.S)
    sections, current = {}, None
    for line in body.split("\n"):
        if line.startswith("# "):
            current = line[2:].strip()
            sections[current] = ""
        elif current:
            sections[current] += line + "\n"
    return meta, sections


def words(text: str) -> list[str]:
    return re.findall(r"[^\s]+", re.sub(r"[*_]", "", text))


def normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text).lower()


def strip_markup(text: str) -> str:
    return re.sub(r"\*+|~", "", text)


def main() -> int:
    meta, sections = read_article(ARTICLE)
    errors: list[str] = []

    def check(condition: bool, ok: str, error: str) -> None:
        if condition:
            print(f"OK    {ok}")
        else:
            print(f"ERROR {error}")
            errors.append(error)

    # Título
    n_title = len(words(meta["title_es"]))
    check(n_title <= MAX_TITLE_WORDS, f"título en español: {n_title} palabras",
          f"el título en español tiene {n_title} palabras (máximo {MAX_TITLE_WORDS})")

    # Resúmenes y palabras clave
    for lang, heading in ABSTRACTS.items():
        paragraphs = [p.strip() for p in sections.get(heading, "").split("\n\n") if p.strip()]
        abstract = next((p for p in paragraphs if not p.startswith("*")), "")
        n_words = len(words(abstract))
        check(0 < n_words <= MAX_ABSTRACT_WORDS, f"{heading}: {n_words} palabras",
              f"{heading} tiene {n_words} palabras (máximo {MAX_ABSTRACT_WORDS})")
        check(not re.search(r"\(\D*\d{4}[a-z]?\)", abstract), f"{heading}: sin citas",
              f"{heading} contiene citas")
        keywords = [k.strip() for k in meta[f"keywords_{lang}"].split(",") if k.strip()]
        check(3 <= len(keywords) <= 5, f"{heading}: {len(keywords)} palabras clave",
              f"{heading}: {len(keywords)} palabras clave (deben ser de 3 a 5)")
        title = normalize(meta[f"title_{lang}"])
        for keyword in keywords:
            check(keyword == keyword.lower(), f"'{keyword}' en minúsculas",
                  f"la palabra clave '{keyword}' debe ir en minúsculas")
            check(normalize(keyword) in title and normalize(keyword) in normalize(abstract),
                  f"'{keyword}' aparece en el título y en el {heading}",
                  f"la palabra clave '{keyword}' debe aparecer en el título y en el {heading}")

    # Referencias
    references = [p.strip() for p in sections.get("Referencias", "").split("\n\n") if p.strip()]
    n_refs = len(references)
    check(10 <= n_refs <= 50, f"{n_refs} referencias",
          f"hay {n_refs} referencias (deben ser de 10 a 50)")
    with_link = sum(1 for r in references if re.search(r"https?://", r))
    share = with_link / n_refs if n_refs else 0
    check(share >= 0.9, f"{with_link} de {n_refs} referencias con enlace ({share:.0%})",
          f"solo {with_link} de {n_refs} referencias tienen enlace (mínimo 90 %)")
    keys = [normalize(strip_markup(r)) for r in references]
    check(keys == sorted(keys), "referencias en orden alfabético",
          "las referencias no están en orden alfabético")

    # Correspondencia entre citas y referencias
    main_text = "\n".join(text for name, text in sections.items()
                          if name not in ("Referencias", *ABSTRACTS.values()))
    main_text = strip_markup(main_text)
    cited = set()
    for author, year in CITATION.findall(main_text):
        cited.add((author, year))
    reference_keys = set()
    for reference in references:
        plain = strip_markup(reference)
        year = re.search(r"\((\d{4}[a-z]?)", plain).group(1)
        author = next((alias for name, alias in CITATION_ALIASES.items()
                       if plain.startswith(name)), None)
        if author == "Reglamento [UE]":
            author = "Reglamento [UE] " + re.match(r"Reglamento \(UE\) (\S+)\.", plain).group(1)
        author = author or re.match(r"([^,.(]+)", plain).group(1).strip()
        reference_keys.add((author, year))
        # Se busca "Autor, año", "Autor (año" o "Autor et al., año" en el texto.
        found = re.search(rf"{re.escape(author)}(?: et al\.| y [A-ZÁÉÍÓÚ][\w\-]+)?(?:, | \(){year}",
                          main_text)
        check(found is not None, f"referencia citada: {author} ({year})",
              f"la referencia {author} ({year}) no está citada en el texto")
    # Autores de varias palabras ("Department for Education"): el patrón de citas solo
    # captura la última palabra, que se da por válida si termina el nombre de una referencia.
    for author, year in sorted(cited):
        if any(ref_author.endswith(author) and ref_year == year
               for ref_author, ref_year in reference_keys):
            continue
        errors.append(f"la cita {author} ({year}) no tiene referencia")
        print(f"ERROR la cita {author} ({year}) no tiene referencia")

    # Metodología sin citas
    methods = strip_markup(sections.get("Metodología", ""))
    check(not CITATION.search(methods), "Metodología sin citas", "la Metodología contiene citas")

    # Sin listas con viñetas
    bullets = [line for line in main_text.split("\n") if re.match(r"^\s*(- |\d+\. )", line)]
    check(not bullets, "sin listas con viñetas", f"hay {len(bullets)} líneas con viñetas")

    # Tablas y figuras: numeración consecutiva y mención en el texto
    full_text = "\n".join(sections.values())
    for kind in ("Tabla", "Figura"):
        numbers = [int(n) for n in re.findall(rf"^\*\*{kind} (\d+)\*\*$", full_text, re.M)]
        check(numbers == list(range(1, len(numbers) + 1)), f"{kind}s numeradas del 1 al {len(numbers)}",
              f"las {kind.lower()}s no están numeradas en orden: {numbers}")
        prose = re.sub(rf"^\*\*{kind} \d+\*\*$", "", full_text, flags=re.M)
        for n in numbers:
            check(re.search(rf"\b{kind} {n}\b", prose) is not None, f"{kind} {n} mencionada en el texto",
                  f"la {kind} {n} no se menciona en el texto")

    total = len(words("\n".join(text for name, text in sections.items() if name != "Referencias")))
    print(f"\nExtensión aproximada sin referencias: {total} palabras")
    if errors:
        print(f"\n{len(errors)} problema(s) en docs/article.md")
        return 1
    print("\nEl artículo cumple todas las reglas comprobadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
