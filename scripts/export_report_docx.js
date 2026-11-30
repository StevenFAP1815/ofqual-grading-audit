/*
 * Convierte docs/report.md en docs/ofqual_audit_report.docx con formato APA 7.ª edición
 * (trabajo de estudiante).
 *
 * Reglas APA aplicadas:
 *   - Times New Roman 12, doble espacio en todo el texto, márgenes de 1 pulgada, alineación
 *     a la izquierda (sin justificar) y sangría de 0,5 pulgadas en la primera línea.
 *   - Número de página arriba a la derecha en todas las páginas, incluida la portada.
 *   - Portada de estudiante: título en negrita, autor, afiliación, curso, docente y fecha.
 *   - Títulos: nivel 1 centrado en negrita; nivel 2 a la izquierda en negrita;
 *     nivel 3 a la izquierda en negrita y cursiva.
 *   - Tablas: número en negrita, título en cursiva, solo líneas horizontales y nota debajo.
 *   - Figuras: número en negrita, título en cursiva, imagen y nota debajo.
 *   - Referencias en página nueva, con sangría francesa de 0,5 pulgadas.
 *
 * Convenciones del Markdown de origen (ver el comentario al inicio de report.md):
 *   \newpage, **Tabla N**, **Figura N**, *Nota.*, $$ ecuación (N) $$, ==dato por completar==,
 *   *cursiva*, **negrita**, `código`, ~subíndice~ y \* para un asterisco literal.
 *
 * Requisitos: Node.js y el paquete npm "docx".
 * Uso (desde la raíz del proyecto):  node scripts/export_report_docx.js
 */
"use strict";

const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Document, Header, ImageRun, LevelFormat, Packer, PageBreak,
  PageNumber, Paragraph, Tab, TabStopType, Table, TableCell, TableRow, TextRun, WidthType,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const INPUT = path.join(ROOT, "docs", "report.md");
const OUTPUT = path.join(ROOT, "docs", "ofqual_audit_report.docx");

// Medidas en DXA (1440 = 1 pulgada). Página tamaño carta con márgenes de 1 pulgada.
const PAGE = { width: 12240, height: 15840, margin: 1440 };
const CONTENT_WIDTH = PAGE.width - 2 * PAGE.margin; // 9360
const INDENT = 720; // 0,5 pulgadas
const DOUBLE = 480; // interlineado doble
const SINGLE = 240;
const FONT = "Times New Roman";
const BODY_SIZE = 24; // 12 pt (docx usa medios puntos)
const TABLE_SIZE = 20; // 10 pt: APA permite letra más pequeña en tablas

/* ---------- Formato en línea ---------- */

const LITERAL_ASTERISK = "\u0000";

/**
 * Convierte texto con marcas en TextRun.
 * Soporta **negrita**, *cursiva*, `código`, ~subíndice~ y ==resaltado==.
 */
function inlineRuns(text, base = {}) {
  const source = text.replace(/\\\*/g, LITERAL_ASTERISK);
  const pattern = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|~[^~\s]+~|==[^=]+==)/g;
  const runs = [];
  const push = (value, extra = {}) => runs.push(new TextRun({
    text: value.replace(new RegExp(LITERAL_ASTERISK, "g"), "*"), font: FONT, ...base, ...extra,
  }));
  let last = 0;
  for (const match of source.matchAll(pattern)) {
    if (match.index > last) push(source.slice(last, match.index));
    const token = match[0];
    if (token.startsWith("**")) runs.push(...inlineRuns(token.slice(2, -2), { ...base, bold: true }));
    else if (token.startsWith("`")) push(token.slice(1, -1), { font: "Courier New", size: base.codeSize || base.size || 20 });
    else if (token.startsWith("~")) push(token.slice(1, -1), { subScript: true });
    else if (token.startsWith("==")) runs.push(...inlineRuns(token.slice(2, -2), { ...base, highlight: "yellow" }));
    else runs.push(...inlineRuns(token.slice(1, -1), { ...base, italics: true }));
    last = match.index + token.length;
  }
  if (last < source.length) push(source.slice(last));
  return runs;
}

/* ---------- Párrafos con estilo APA ---------- */

const bodyParagraph = (text, options = {}) => new Paragraph({
  spacing: { line: DOUBLE, before: 0, after: 0 },
  indent: options.noIndent ? undefined : { firstLine: INDENT },
  alignment: options.center ? AlignmentType.CENTER : AlignmentType.LEFT,
  keepNext: options.keepNext,
  children: inlineRuns(text, { size: BODY_SIZE }),
});

function headingParagraph(level, text) {
  const run = { size: BODY_SIZE, bold: true, italics: level === 3 ? true : undefined };
  return new Paragraph({
    spacing: { line: DOUBLE, before: 0, after: 0 },
    alignment: level === 1 ? AlignmentType.CENTER : AlignmentType.LEFT,
    keepNext: true,
    keepLines: true,
    outlineLevel: level - 1,
    children: inlineRuns(text, run),
  });
}

const pageBreak = () => new Paragraph({ children: [new PageBreak()] });

/** Ecuación centrada con su número alineado a la derecha: "expresión (N)". */
function equationParagraph(content) {
  const match = content.match(/^(.*?)\s*\((\d+)\)\s*$/);
  const expression = match ? match[1] : content;
  const children = [new TextRun({ children: [new Tab()], font: FONT, size: BODY_SIZE }),
    ...inlineRuns(expression, { size: BODY_SIZE })];
  if (match) children.push(new TextRun({ children: [new Tab(), `(${match[2]})`], font: FONT, size: BODY_SIZE }));
  return new Paragraph({
    spacing: { line: DOUBLE, before: 0, after: 0 },
    tabStops: [
      { type: TabStopType.CENTER, position: CONTENT_WIDTH / 2 },
      { type: TabStopType.RIGHT, position: CONTENT_WIDTH },
    ],
    children,
  });
}

/* ---------- Figuras ---------- */

function pngSize(buffer) {
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

function imageParagraph(alt, relativePath) {
  const data = fs.readFileSync(path.resolve(path.dirname(INPUT), relativePath));
  const { width, height } = pngSize(data);
  const maxWidth = 600; // píxeles a 96 ppp, algo menos que el ancho útil (6,5 pulgadas)
  const maxHeight = 520;
  const scale = Math.min(1, maxWidth / width, maxHeight / height);
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { line: SINGLE, before: 0, after: 0 },
    keepNext: true,
    children: [new ImageRun({
      type: "png", data,
      transformation: { width: Math.round(width * scale), height: Math.round(height * scale) },
      altText: { title: alt, description: alt, name: alt },
    })],
  });
}

/* ---------- Tablas APA: solo líneas horizontales ---------- */

/** Divide una fila "| a | b \| c |" en celdas, respetando los "\|" escapados. */
function parseTableRow(line) {
  const cells = line.trim().replace(/^\|/, "").replace(/\|$/, "").split(/(?<!\\)\|/);
  return cells.map((cell) => cell.trim().replace(/\\\|/g, "|"));
}

const visibleLength = (text) => text.replace(/[*`~=\\]/g, "").length;

function buildTable(lines) {
  const header = parseTableRow(lines[0]);
  const body = lines.slice(2).map(parseTableRow);
  const columns = header.length;

  // El código (`...`) se muestra en letra más pequeña, así que ocupa menos ancho.
  const cellWidth = (text) => (/^`[^`]+`$/.test(text.trim()) ? 0.7 : 1) * visibleLength(text);
  // Los encabezados pueden ocupar dos líneas; los datos no deberían partirse. Por eso el
  // encabezado cuenta la mitad al calcular el ancho de cada columna.
  const lengths = Array.from({ length: columns }, (_, c) => Math.min(70, Math.max(
    9, 0.5 * visibleLength(header[c] || ""), ...body.map((row) => cellWidth(row[c] || "")))));
  const total = lengths.reduce((a, b) => a + b, 0);
  const widths = lengths.map((len) => Math.floor((len / total) * CONTENT_WIDTH));
  widths[widths.length - 1] += CONTENT_WIDTH - widths.reduce((a, b) => a + b, 0);

  const line = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
  const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
  const isNumeric = (text) => /^[−+\-–]?[\d.,]+\s*(%|pp)?$|^—$|^\d+ → |^[−+]?\d+,\d+ → /.test(text.trim());

  const makeRow = (cells, rowIndex, isHeader, isLast) => new TableRow({
    tableHeader: isHeader,
    cantSplit: true,
    children: cells.map((text, c) => new TableCell({
      width: { size: widths[c], type: WidthType.DXA },
      margins: { top: 40, bottom: 40, left: 80, right: 80 },
      borders: {
        top: isHeader ? line : none,
        bottom: isHeader || isLast ? line : none,
        left: none,
        right: none,
      },
      children: [new Paragraph({
        spacing: { line: SINGLE, before: 0, after: 0 },
        alignment: isHeader || (c > 0 && isNumeric(text)) ? AlignmentType.CENTER : AlignmentType.LEFT,
        children: inlineRuns(text, { size: TABLE_SIZE, codeSize: 14 }),
      })],
    })),
  });

  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: widths,
    borders: {
      top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none,
    },
    rows: [
      makeRow(header, 0, true, false),
      ...body.map((row, r) => makeRow(row, r + 1, false, r === body.length - 1)),
    ],
  });
}

/* ---------- Portada (trabajo de estudiante) ---------- */

function parseFrontMatter(markdown) {
  const match = markdown.match(/^---\n([\s\S]*?)\n---\n/);
  if (!match) throw new Error("report.md debe empezar con un bloque de metadatos entre ---");
  const meta = {};
  for (const line of match[1].split("\n")) {
    const separator = line.indexOf(":");
    if (separator > 0) meta[line.slice(0, separator).trim()] = line.slice(separator + 1).trim();
  }
  return { meta, body: markdown.slice(match[0].length) };
}

function titlePage(meta) {
  const blank = () => bodyParagraph("", { noIndent: true });
  return [
    blank(), blank(), blank(),
    new Paragraph({
      spacing: { line: DOUBLE, before: 0, after: 0 },
      alignment: AlignmentType.CENTER,
      children: inlineRuns(meta.title, { size: BODY_SIZE, bold: true }),
    }),
    blank(),
    ...["author", "affiliation", "course", "instructor", "date"]
      .filter((key) => meta[key])
      .map((key) => bodyParagraph(meta[key], { noIndent: true, center: true })),
  ];
}

/* ---------- Conversión del cuerpo ---------- */

function convert(body) {
  const lines = body.replace(/<!--[\s\S]*?-->/g, "").split("\n");
  const blocks = [];
  let i = 0;
  let section = ""; // título de nivel 1 actual: decide el formato de sus párrafos
  let listInstance = 0;
  let previousWasList = false;
  let expectCaptionTitle = false;

  const startsBlock = (line) =>
    line.trim() === "" || /^(#{1,3} |\||\$\$|!\[|\\newpage|- |\d+\. )/.test(line);

  while (i < lines.length) {
    const line = lines[i];
    if (line.trim() === "") { i++; continue; }
    if (!/^(- |\d+\. )/.test(line)) previousWasList = false;

    if (line.trim() === "\\newpage") { blocks.push(pageBreak()); i++; continue; }

    const heading = line.match(/^(#{1,3}) (.*)$/);
    if (heading) {
      const level = heading[1].length;
      if (level === 1) section = heading[2];
      blocks.push(headingParagraph(level, heading[2]));
      i++; continue;
    }

    if (line.startsWith("$$")) {
      blocks.push(equationParagraph(line.replace(/^\$\$\s*|\s*\$\$$/g, "")));
      i++; continue;
    }

    const image = line.match(/^!\[([^\]]*)\]\(([^)]+)\)/);
    if (image) { blocks.push(imageParagraph(image[1], image[2])); i++; continue; }

    if (line.startsWith("|")) {
      const tableLines = [];
      while (i < lines.length && lines[i].startsWith("|")) tableLines.push(lines[i++]);
      blocks.push(buildTable(tableLines));
      continue;
    }

    const listItem = line.match(/^(- |(\d+)\. )(.*)$/);
    if (listItem) {
      if (!previousWasList) listInstance++;
      previousWasList = true;
      let text = listItem[3];
      i++;
      while (i < lines.length && /^ {2,}\S/.test(lines[i])) text += " " + lines[i++].trim();
      blocks.push(new Paragraph({
        numbering: { reference: listItem[2] ? "numbers" : "bullets", level: 0, instance: listInstance },
        spacing: { line: DOUBLE, before: 0, after: 0 },
        children: inlineRuns(text, { size: BODY_SIZE }),
      }));
      continue;
    }

    // Párrafo: une las líneas consecutivas.
    let text = line;
    i++;
    while (i < lines.length && !startsBlock(lines[i])) text += " " + lines[i++].trim();

    if (/^\*\*(Tabla|Figura) [A-Z]?\d+\*\*$/.test(text)) {
      blocks.push(bodyParagraph(text, { noIndent: true, keepNext: true }));
      expectCaptionTitle = true;
      continue;
    }
    if (expectCaptionTitle) {
      expectCaptionTitle = false;
      blocks.push(bodyParagraph(text, { noIndent: true, keepNext: true }));
      continue;
    }
    if (text.startsWith("*Nota.*")) {
      blocks.push(bodyParagraph(text, { noIndent: true }));
      continue;
    }
    if (section === "Referencias") {
      blocks.push(new Paragraph({
        spacing: { line: DOUBLE, before: 0, after: 0 },
        indent: { left: INDENT, hanging: INDENT }, // sangría francesa
        children: inlineRuns(text, { size: BODY_SIZE }),
      }));
      continue;
    }
    if (section === "Resumen" && !text.startsWith("*Palabras clave:*")) {
      blocks.push(bodyParagraph(text, { noIndent: true })); // APA: el resumen va sin sangría
      continue;
    }
    blocks.push(bodyParagraph(text));
  }
  return blocks;
}

/* ---------- Documento ---------- */

const { meta, body } = parseFrontMatter(fs.readFileSync(INPUT, "utf8").replace(/\r\n/g, "\n"));
const plain = (text) => text.replace(/==|\*\*|\*/g, "");

const doc = new Document({
  creator: plain(meta.author),
  title: plain(meta.title),
  styles: {
    default: {
      document: {
        run: { font: FONT, size: BODY_SIZE },
        paragraph: { spacing: { line: DOUBLE, before: 0, after: 0 } },
      },
    },
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: INDENT, hanging: 360 } } } }] },
      { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: INDENT, hanging: 360 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: PAGE.width, height: PAGE.height },
        margin: { top: PAGE.margin, right: PAGE.margin, bottom: PAGE.margin, left: PAGE.margin,
          header: 720, footer: 720 },
      },
    },
    headers: {
      default: new Header({ children: [new Paragraph({
        alignment: AlignmentType.RIGHT,
        children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: BODY_SIZE })],
      })] }),
    },
    children: [...titlePage(meta), ...convert(body)],
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync(OUTPUT, buffer);
  console.log(`Informe exportado a ${OUTPUT} (${Math.round(buffer.length / 1024)} KB)`);
});
