"""Convierte docs/article.md en "docs/Ética de la inteligencia artificial.docx" sobre la plantilla de la revista.

Por qué Python y no el paquete npm "docx" (que usa el informe): "docx" solo crea documentos
nuevos y no puede abrir uno existente. Aquí hace falta partir de la plantilla
(docs/template/article_template.docx) para conservar sus estilos, su página y su ícono de
ORCID. Un .docx es un ZIP con archivos XML: este script copia la plantilla, sustituye el
cuerpo de word/document.xml por el artículo y añade las figuras y los enlaces.
Solo usa la biblioteca estándar de Python.

Formato aplicado (el de la plantilla): Arial 12, interlineado 1,5, texto justificado sin
sangría, párrafos separados, títulos de sección centrados en negrita, tablas y figuras con
rótulo APA 7, ecuaciones del editor de Word numeradas entre corchetes y referencias con
sangría francesa.

Uso (desde la raíz del proyecto):
    python scripts/export_article_docx.py            # genera el Word
    python scripts/export_article_docx.py --check    # solo comprueba el Word que ya existe
    python scripts/export_article_docx.py --check otro.docx
"""

import posixpath
import re
import sys
import struct
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "article.md"
TEMPLATE = ROOT / "docs" / "template" / "article_template.docx"
OUTPUT = ROOT / "docs" / "Ética de la inteligencia artificial.docx"

FONT = "Arial"
BODY = 24  # 12 pt (Word mide la letra en medios puntos)
SMALL = 20  # 10 pt para tablas y notas
LINE_15 = 360  # interlineado 1,5 (240 = sencillo)
INDENT = 100  # la plantilla sangra 100 DXA el texto y las tablas (1440 DXA = 1 pulgada)
CONTENT_WIDTH = 9360 - INDENT  # ancho útil de la página carta con márgenes de 1 pulgada
EMU_PER_DXA = 635  # las imágenes se miden en EMU: 914 400 EMU = 1 pulgada = 1440 DXA
ORCID_ICON_REL = "rId8"  # ícono de ORCID que trae la plantilla
FOOTER_REL = "rId24"

# Partes de la plantilla que solo sirven al contenido de ejemplo y se eliminan.
# Se conservan image3.png (ícono de ORCID) e image1.jpeg/image2.png, que usa numbering.xml
# (viñetas con imagen): si se borran, Word encuentra referencias rotas y no abre el archivo.
DROP_PARTS = re.compile(r"^word/(charts/|theme/themeOverride|media/(?!image[123]\.))")
# Relaciones del documento que se conservan: todas menos las del contenido de ejemplo.
DROP_REL_TYPES = ("/hyperlink", "/image", "/chart")

# Ecuaciones en OMML (Office Math Markup Language), el formato del editor de ecuaciones de Word.
# Mini sintaxis: X_{y} = subíndice; \frac{a}{b} = fracción. El resto se escribe tal cual.
EQUATIONS = {
    "1": r"CAG_{i} = mín(20, máx(0, redondeo(G2_{i} + o + ε_{i})))",
    "2": r"p_{k} = \frac{k − 0,5}{n}",
    "3": r"A_{i} = redondeo(w · CAG_{i} + (1 − w) · E_{i})",
}


class Package:
    """Recursos que el cuerpo va necesitando (enlaces e imágenes) y sus relaciones."""

    def __init__(self):
        self.relationships = []  # (id, tipo, destino, ¿externo?)
        self.media = {}  # ruta dentro del ZIP -> bytes
        self.drawing_id = 100

    def add_link(self, url: str) -> str:
        rel_id = f"rIdArt{len(self.relationships) + 1}"
        self.relationships.append((rel_id, "hyperlink", url, True))
        return rel_id

    def add_image(self, data: bytes) -> str:
        name = f"media/article_image{len(self.media) + 1}.png"
        self.media["word/" + name] = data
        rel_id = f"rIdArt{len(self.relationships) + 1}"
        self.relationships.append((rel_id, "image", name, False))
        return rel_id

    def next_drawing_id(self) -> int:
        self.drawing_id += 1
        return self.drawing_id


PKG = Package()

# ---------------------------------------------------------------- texto en línea


def run(text: str, *, bold=False, italic=False, size=BODY, sub=False, style=None) -> str:
    """Un fragmento de texto con formato (en Word, un "run")."""
    props = [f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/>']
    if style:
        props.insert(0, f'<w:rStyle w:val="{style}"/>')
    props.append("<w:b/><w:bCs/>" if bold else "<w:b w:val=\"0\"/><w:bCs w:val=\"0\"/>")
    props.append("<w:i/><w:iCs/>" if italic else "<w:i w:val=\"0\"/><w:iCs w:val=\"0\"/>")
    if not style:
        props.append('<w:color w:val="000000"/>')  # los enlaces toman el color de su estilo
    props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    if sub:  # el esquema de Word exige vertAlign después de sz
        props.append('<w:vertAlign w:val="subscript"/>')
    return (f'<w:r><w:rPr>{"".join(props)}</w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')


URL = re.compile(r"https?://[^\s)]+[^\s).,;]")
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|~[^~\s]+~|https?://[^\s)]+[^\s).,;])")


def inline(text: str, *, bold=False, italic=False, size=BODY) -> str:
    """Convierte **negrita**, *cursiva*, ~subíndice~ y URL (como enlaces) en runs."""
    text = text.replace("\\*", "\u0000")
    # Espacios no separables: "4 151", "11,2 %" y "3,5 pp" no deben partirse entre dos líneas.
    text = re.sub(r"(?<=\d) (?=\d{3}\b)", " ", text)
    text = re.sub(r"(?<=\d) (?=%|pp\b)", " ", text)
    out, last = [], 0

    def plain(value, **kw):
        return run(value.replace("\u0000", "*"), **kw)

    for match in INLINE.finditer(text):
        if match.start() > last:
            out.append(plain(text[last:match.start()], bold=bold, italic=italic, size=size))
        token = match.group(0)
        if token.startswith("**"):
            out.append(inline(token[2:-2], bold=True, italic=italic, size=size))
        elif token.startswith("*"):
            out.append(inline(token[1:-1], bold=bold, italic=not italic, size=size))
        elif token.startswith("~"):
            out.append(plain(token[1:-1], bold=bold, italic=italic, size=size, sub=True))
        else:
            rel_id = PKG.add_link(token)
            out.append(f'<w:hyperlink r:id="{rel_id}" w:history="1">'
                       f'{run(token, size=size, style="Hipervnculo")}</w:hyperlink>')
        last = match.end()
    if last < len(text):
        out.append(plain(text[last:], bold=bold, italic=italic, size=size))
    return "".join(out)


# ---------------------------------------------------------------- párrafos


def paragraph(content: str, *, align="both", before=120, after=120, line=LINE_15, ind=None,
              keep_next=False, style="Textoindependiente", tabs="") -> str:
    """Párrafo con el estilo de la plantilla. align: both (justificado), left, center."""
    ind = ind if ind is not None else f'<w:ind w:left="{INDENT}" w:right="116"/>'
    keep = "<w:keepNext/>" if keep_next else ""
    style_xml = f'<w:pStyle w:val="{style}"/>' if style else ""
    return (f"<w:p><w:pPr>{style_xml}{keep}{tabs}"
            f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
            f'{ind}<w:jc w:val="{align}"/></w:pPr>{content}</w:p>')


def body_paragraph(text: str) -> str:
    return paragraph(inline(text))


def heading1(text: str) -> str:
    """Título de sección: estilo "Título 1" de la plantilla (Arial 12, negrita, centrado)."""
    return (f'<w:p><w:pPr><w:pStyle w:val="Ttulo1"/><w:spacing w:before="360" w:after="120"/>'
            f"</w:pPr>{run(text, bold=True)}</w:p>")


def heading2(text: str) -> str:
    """Subtítulo: nivel 2 de APA (negrita, alineado a la izquierda)."""
    return paragraph(inline(text, bold=True), align="left", before=240, after=80,
                     keep_next=True)


def caption(label: str, title: str) -> str:
    """Rótulo APA: "Tabla N" en negrita y, debajo, el título en cursiva."""
    content = (run(label, bold=True) + '<w:r><w:br/></w:r>'
               + inline(title, italic=False))
    return paragraph(content, align="left", before=240, after=120, keep_next=True,
                     style="Descripcin")


def note(text: str) -> str:
    return paragraph(inline(text, size=SMALL), align="both", before=60, after=200,
                     line=240)


# ---------------------------------------------------------------- tablas


def split_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [cell.strip() for cell in cells]


def table(lines: list[str]) -> str:
    """Tabla APA: solo líneas horizontales (encima y debajo del encabezado y al final)."""
    header, rows = split_row(lines[0]), [split_row(line) for line in lines[2:]]
    columns = len(header)
    visible = lambda s: len(re.sub(r"[*~\\]", "", s))  # noqa: E731
    # La palabra más larga de una columna no debe partirse: fija su ancho mínimo.
    longest_word = lambda s: max((len(w) for w in re.sub(r"[*~\\]", "", s).split()), default=0)  # noqa: E731
    weights = [max(8, 0.55 * visible(header[c]), 1.25 * longest_word(header[c]),
                   *(visible(r[c]) for r in rows)) for c in range(columns)]
    weights = [min(w, 60) for w in weights]
    # Cada columna recibe primero el ancho de su palabra más larga (unos 125 DXA por carácter
    # a 10 pt, más los márgenes de la celda); el resto se reparte según el contenido.
    minimum = [160 + 125 * max(longest_word(header[c]), *(longest_word(r[c]) for r in rows))
               for c in range(columns)]
    spare = CONTENT_WIDTH - sum(minimum)
    widths = [m + int(spare * w / sum(weights)) for m, w in zip(minimum, weights)]
    widths[-1] += CONTENT_WIDTH - sum(widths)
    line_xml = '<w:{side} w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
    numeric = re.compile(r"^[−+\-]?[\d ]+(,\d+)?( %| pp)?( \([\d ]+/[\d ]+\))?$|^[−+]")

    def row_xml(cells, is_header, is_last):
        out = ["<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_header else "")
               + "</w:trPr>"]
        for c, text in enumerate(cells):
            borders = ""
            if is_header:
                borders = line_xml.format(side="top") + line_xml.format(side="bottom")
            elif is_last:
                borders = line_xml.format(side="bottom")
            align = "center" if is_header or (c > 0 and numeric.match(text)) else "left"
            out.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{widths[c]}" w:type="dxa"/>'
                f"<w:tcBorders>{borders}</w:tcBorders></w:tcPr>"
                + paragraph(inline(text, size=SMALL, bold=is_header), align=align, before=30,
                            after=30, line=240, ind='<w:ind w:left="0" w:right="0"/>',
                            style=None)
                + "</w:tc>")
        out.append("</w:tr>")
        return "".join(out)

    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    body = [row_xml(header, True, False)]
    body += [row_xml(r, False, i == len(rows) - 1) for i, r in enumerate(rows)]
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{CONTENT_WIDTH}" w:type="dxa"/>'
            f'<w:tblInd w:w="{INDENT}" w:type="dxa"/><w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/>'
            f"</w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{''.join(body)}</w:tbl>")


# ---------------------------------------------------------------- figuras


def png_size(data: bytes) -> tuple[int, int]:
    """Ancho y alto en píxeles, leídos de la cabecera del PNG."""
    return struct.unpack(">II", data[16:24])


def image(alt: str, relative_path: str) -> str:
    data = (SOURCE.parent / relative_path).resolve().read_bytes()
    width_px, height_px = png_size(data)
    # Alto máximo de 2,8 pulgadas: así una figura alta cabe en media página sin dejar huecos.
    max_w, max_h = CONTENT_WIDTH * EMU_PER_DXA, int(2.8 * 914400)
    scale = min(max_w / width_px, max_h / height_px)
    cx, cy = int(width_px * scale), int(height_px * scale)
    rel_id = PKG.add_image(data)
    pid = PKG.next_drawing_id()
    alt = escape(alt, {'"': "&quot;"})
    drawing = (
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{pid}" name="Figura {pid}" descr="{alt}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{pid}" name="{alt}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rel_id}"/><a:stretch><a:fillRect/></a:stretch>'
        f'</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/>'
        '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        "</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>")
    return paragraph(drawing, align="center", before=60, after=60, line=240, keep_next=True)


# ---------------------------------------------------------------- ecuaciones


def math_run(text: str) -> str:
    """Texto de una ecuación. Las variables de una letra van en cursiva (estilo matemático);
    las palabras como "mín" o "redondeo" y las siglas como "CAG", en letra normal."""
    out = []
    for token in re.findall(r"[^\W\d_]{2,}|[^\W\d_]|[^\w]+|\d+", text):
        plain = len(token) > 1 and token.isalpha()
        style = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
        out.append(f'<m:r>{style}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>'
                   f'<w:sz w:val="{BODY}"/></w:rPr><m:t xml:space="preserve">{escape(token)}</m:t></m:r>')
    return "".join(out)


def omml(expression: str) -> str:
    """Traduce la mini sintaxis a OMML: X_{y} (subíndice) y \\frac{a}{b} (fracción)."""
    out, i = [], 0
    pattern = re.compile(r"\\frac\{([^}]*)\}\{([^}]*)\}|([^\s(),=+−·]+)_\{([^}]*)\}")
    for match in pattern.finditer(expression):
        if match.start() > i:
            out.append(math_run(expression[i:match.start()]))
        if match.group(1) is not None:
            out.append(f"<m:f><m:num>{omml(match.group(1))}</m:num>"
                       f"<m:den>{omml(match.group(2))}</m:den></m:f>")
        else:
            out.append(f"<m:sSub><m:e>{math_run(match.group(3))}</m:e>"
                       f"<m:sub>{math_run(match.group(4))}</m:sub></m:sSub>")
        i = match.end()
    if i < len(expression):
        out.append(math_run(expression[i:]))
    return "".join(out)


def equation(number: str) -> str:
    """Ecuación centrada con su número entre corchetes alineado a la derecha."""
    tabs = (f'<w:tabs><w:tab w:val="center" w:pos="{CONTENT_WIDTH // 2}"/>'
            f'<w:tab w:val="right" w:pos="{CONTENT_WIDTH}"/></w:tabs>')
    content = ("<w:r><w:tab/></w:r>" + f"<m:oMath>{omml(EQUATIONS[number])}</m:oMath>"
               + "<w:r><w:tab/></w:r>" + run(f"[{number}]"))
    return paragraph(content, align="left", tabs=tabs)


# ---------------------------------------------------------------- cabecera del artículo


def read_front_matter(markdown: str) -> tuple[dict, str]:
    match = re.match(r"^---\n(.*?)\n---\n", markdown, re.S)
    if not match:
        raise ValueError("article.md debe empezar con una portada entre líneas ---")
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, markdown[match.end():]


def front_matter(meta: dict) -> str:
    center = dict(align="center", before=0, after=0, line=276,
                  ind='<w:ind w:left="0" w:right="0"/>', style=None)
    parts = [
        paragraph(inline(meta["title_es"], bold=True, size=28), align="center", before=0,
                  after=0, line=276, ind='<w:ind w:left="143" w:right="156"/>', style=None),
        paragraph(inline(meta["title_en"], italic=True), align="center", before=120, after=0,
                  ind='<w:ind w:left="0" w:right="0"/>', style=None),
        paragraph(inline(meta["title_pt"], italic=True), align="center", before=120, after=240,
                  ind='<w:ind w:left="0" w:right="0"/>', style=None),
    ]
    orcid_rel = PKG.add_link(meta["orcid"])
    icon = ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            '<wp:extent cx="191135" cy="191135"/><wp:docPr id="99" name="ORCID"/>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic><pic:nvPicPr><pic:cNvPr id="99" name="ORCID"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{ORCID_ICON_REL}"/><a:stretch><a:fillRect/></a:stretch>'
            '</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="191135" cy="191135"/>'
            '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            "</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>")
    cell = "".join([
        paragraph(run(meta["author"], bold=True), **center),
        paragraph(inline(meta["affiliation"]), **center),
        paragraph(inline(meta["university"]), **center),
        paragraph(icon + run(" ") + f'<w:hyperlink r:id="{orcid_rel}" w:history="1">'
                  + run(meta["orcid"], style="Hipervnculo") + "</w:hyperlink>", **center),
        paragraph(run(meta["email"]), **center),
    ])
    none = "".join(f'<w:{s} w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                   for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    parts.append(f'<w:tbl><w:tblPr><w:tblW w:w="{CONTENT_WIDTH}" w:type="dxa"/>'
                 f'<w:tblInd w:w="{INDENT}" w:type="dxa"/><w:tblBorders>{none}</w:tblBorders>'
                 f'</w:tblPr><w:tblGrid><w:gridCol w:w="{CONTENT_WIDTH}"/></w:tblGrid>'
                 f'<w:tr><w:tc><w:tcPr><w:tcW w:w="{CONTENT_WIDTH}" w:type="dxa"/></w:tcPr>'
                 f"{cell}</w:tc></w:tr></w:tbl>")
    parts.append(paragraph(run("Recibido: ") + run(meta["received"]), align="left", before=360,
                           after=120))
    return "".join(parts)


# ---------------------------------------------------------------- cuerpo


def convert(body: str) -> str:
    lines = re.sub(r"<!--.*?-->", "", body, flags=re.S).split("\n")
    out, i, section, pending_caption = [], 0, "", None
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("# "):
            section = line[2:].strip()
            out.append(heading1(section))
            i += 1
            continue
        if line.startswith("## "):
            out.append(heading2(line[3:].strip()))
            i += 1
            continue
        if line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(table(block))
            continue
        figure = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", line)
        if figure:
            out.append(image(figure.group(1), figure.group(2)))
            i += 1
            continue
        eq = re.match(r"^\[\[eq:(\d+)\]\]$", line.strip())
        if eq:
            out.append(equation(eq.group(1)))
            i += 1
            continue
        if line.startswith(("- ", "* ")) or re.match(r"^\d+\. ", line):
            raise ValueError(f"No se permiten listas con viñetas en el artículo: {line[:40]}")

        text = line.strip()
        i += 1
        label = re.match(r"^\*\*((Tabla|Figura) \d+)\*\*$", text)
        if label:
            pending_caption = label.group(1)
            continue
        if pending_caption:
            out.append(caption(pending_caption, text))
            pending_caption = None
            continue
        if text.startswith("*Nota.*"):
            out.append(note(text))
            continue
        if section == "Referencias":
            out.append(paragraph(inline(text), align="left", before=0, after=120,
                                 ind='<w:ind w:left="720" w:hanging="720"/>'))
            continue
        out.append(body_paragraph(text))
    return "".join(out)


# ---------------------------------------------------------------- ensamblado del .docx


def relationships_xml(template_rels: str) -> str:
    kept = [rel for rel in re.findall(r"<Relationship [^>]*/>", template_rels)
            if not any(t in re.search(r'Type="([^"]+)"', rel).group(1) for t in DROP_REL_TYPES)
            or f'Id="{ORCID_ICON_REL}"' in rel]
    base = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    for rel_id, kind, target, external in PKG.relationships:
        mode = ' TargetMode="External"' if external else ""
        kept.append(f'<Relationship Id="{rel_id}" Type="{base}{kind}" '
                    f'Target="{escape(target, {chr(34): "&quot;"})}"{mode}/>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships '
            'xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(kept) + "</Relationships>")


def content_types_xml(template_types: str) -> str:
    return re.sub(r'<Override PartName="/word/(charts/|theme/themeOverride)[^"]*"[^>]*/>', "",
                  template_types)


def core_xml(meta: dict) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f"<dc:title>{escape(meta['title_es'])}</dc:title>"
            f"<dc:creator>{escape(meta['author'])}</dc:creator>"
            f"<cp:keywords>{escape(meta['keywords_es'])}</cp:keywords>"
            f"<cp:lastModifiedBy>{escape(meta['author'])}</cp:lastModifiedBy>"
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
            "</cp:coreProperties>")


def check_package(path: Path) -> None:
    """Falla si alguna relación interna apunta a una parte que no está en el ZIP.

    Word se niega a abrir (o pide "reparar") un .docx con referencias rotas, así que es
    mejor detectarlo al generarlo que al abrirlo.
    """
    with zipfile.ZipFile(path) as package:
        names = set(package.namelist())
        broken = []
        for rels in (n for n in names if n.endswith(".rels")):
            base = posixpath.dirname(posixpath.dirname(rels))  # word/_rels/x.rels -> word
            for target, mode in re.findall(r'Target="([^"]+)"(?: TargetMode="(\w+)")?',
                                           package.read(rels).decode("utf-8")):
                if mode == "External":
                    continue
                part = target.lstrip("/") if target.startswith("/") else \
                    posixpath.normpath(posixpath.join(base, target))
                if part not in names:
                    broken.append(f"{rels} -> {target}")
    if broken:
        raise SystemExit("Referencias rotas en el .docx:\n  " + "\n  ".join(broken))


def main() -> None:
    meta, body = read_front_matter(SOURCE.read_text(encoding="utf-8").replace("\r\n", "\n"))
    content = front_matter(meta) + convert(body)

    with zipfile.ZipFile(TEMPLATE) as template:
        document = template.read("word/document.xml").decode("utf-8")
        root_tag = re.search(r"<w:document [^>]*>", document).group(0)
        sect = re.search(r"<w:sectPr\b.*?</w:sectPr>", document, re.S).group(0)
        sect = re.sub(r"<w:footerReference [^>]*/>",
                      f'<w:footerReference w:type="default" r:id="{FOOTER_REL}"/>', sect)
        # El cuerpo usa estos prefijos de espacio de nombres; se declaran si faltan.
        needed = {
            "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
            "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
            "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
            "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
            "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
        }
        extra = "".join(f' xmlns:{prefix}="{uri}"' for prefix, uri in needed.items()
                        if f"xmlns:{prefix}=" not in root_tag)
        root_tag = root_tag[:-1] + extra + ">"
        new_document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                        f"{root_tag}<w:body>{content}{sect}</w:body></w:document>")

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as out:
            for item in template.infolist():
                name = item.filename
                if name.endswith("/") or DROP_PARTS.match(name):
                    continue
                if name == "word/document.xml":
                    data = new_document.encode("utf-8")
                elif name == "word/_rels/document.xml.rels":
                    data = relationships_xml(template.read(name).decode("utf-8")).encode("utf-8")
                elif name == "[Content_Types].xml":
                    data = content_types_xml(template.read(name).decode("utf-8")).encode("utf-8")
                elif name == "docProps/core.xml":
                    data = core_xml(meta).encode("utf-8")
                else:
                    data = template.read(name)
                out.writestr(name, data)
            for name, data in PKG.media.items():
                out.writestr(name, data)
    check_package(OUTPUT)
    print(f"Artículo exportado a {OUTPUT} ({OUTPUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check"]:
        # Comprueba sin regenerar: útil tras editar el Word a mano y en la integración continua.
        for docx in [Path(arg) for arg in sys.argv[2:]] or [OUTPUT]:
            check_package(docx)
            print(f"Sin referencias rotas: {docx}")
    else:
        main()
