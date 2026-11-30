/*
 * Convierte docs/report.md en docs/ofqual_audit_report.docx (Word).
 *
 * Soporta el subconjunto de Markdown que usa el informe: títulos (#, ##, ###),
 * párrafos, listas (- y 1.), tablas, imágenes, separadores (---) y formato
 * en línea (**negrita**, *cursiva*, `código`).
 *
 * Requisitos: Node.js y la librería npm "docx".
 * Uso (desde la raíz del proyecto):
 *     node scripts/export_report_docx.js
 */
"use strict";

const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Document, Footer, Header, HeadingLevel, ImageRun, LevelFormat,
  Packer, PageNumber, Paragraph, ShadingType, Table, TableCell, TableRow, TextRun, WidthType,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const INPUT = path.join(ROOT, "docs", "report.md");
const OUTPUT = path.join(ROOT, "docs", "ofqual_audit_report.docx");

// Página tamaño carta con márgenes de 1 pulgada. Unidades DXA: 1440 = 1 pulgada.
const PAGE_WIDTH = 12240;
const MARGIN = 1440;
const CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN; // 9360
const FONT = "Calibri";
const ACCENT = "1F4E79";

/* ---------- Formato en línea ---------- */

/** Convierte "texto con **negrita** y *cursiva*" en una lista de TextRun. */
function inlineRuns(text, base = {}) {
  const runs = [];
  const pattern = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)/g;
  let last = 0;
  for (const match of text.matchAll(pattern)) {
    if (match.index > last) runs.push(new TextRun({ text: text.slice(last, match.index), ...base }));
    const token = match[0];
    if (token.startsWith("**")) runs.push(new TextRun({ text: token.slice(2, -2), bold: true, ...base }));
    else if (token.startsWith("`")) runs.push(new TextRun({ text: token.slice(1, -1), font: "Consolas", size: 20, ...base }));
    else runs.push(new TextRun({ text: token.slice(1, -1), italics: true, ...base }));
    last = match.index + token.length;
  }
  if (last < text.length) runs.push(new TextRun({ text: text.slice(last), ...base }));
  return runs;
}

/* ---------- Bloques ---------- */

/** Lee ancho y alto de un PNG (bytes 16-23 de la cabecera). */
function pngSize(buffer) {
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

function imageParagraph(alt, relativePath) {
  const file = path.resolve(path.dirname(INPUT), relativePath);
  const data = fs.readFileSync(file);
  const { width, height } = pngSize(data);
  const maxWidth = 620; // píxeles, cabe en el ancho de la página
  const scale = Math.min(1, maxWidth / width);
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 120, after: 60 },
      children: [new ImageRun({
        type: "png", data,
        transformation: { width: Math.round(width * scale), height: Math.round(height * scale) },
        altText: { title: alt, description: alt, name: alt },
      })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: alt, italics: true, size: 18, color: "555555" })],
    }),
  ];
}

function parseTableRow(line) {
  return line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim());
}

function buildTable(lines) {
  const header = parseTableRow(lines[0]);
  const body = lines.slice(2).map(parseTableRow); // lines[1] es la fila separadora |---|
  const columns = header.length;

  // Ancho de cada columna proporcional a su texto más largo (con mínimo y máximo).
  const lengths = Array.from({ length: columns }, (_, c) =>
    Math.min(60, Math.max(8, ...[header, ...body].map((row) => (row[c] || "").replace(/\*/g, "").length))));
  const total = lengths.reduce((a, b) => a + b, 0);
  const widths = lengths.map((len) => Math.floor((len / total) * CONTENT_WIDTH));
  widths[widths.length - 1] += CONTENT_WIDTH - widths.reduce((a, b) => a + b, 0);

  const border = { style: BorderStyle.SINGLE, size: 4, color: "C9C6BC" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const makeRow = (cells, isHeader) => new TableRow({
    tableHeader: isHeader,
    children: cells.map((text, c) => new TableCell({
      borders,
      width: { size: widths[c], type: WidthType.DXA },
      shading: isHeader ? { fill: "E8EEF5", type: ShadingType.CLEAR, color: "auto" } : undefined,
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: [new Paragraph({ children: inlineRuns(text, { size: 19, bold: isHeader || undefined }) })],
    })),
  });

  return new Table({
    width: { size: CONTENT_WIDTH, type: WidthType.DXA },
    columnWidths: widths,
    rows: [makeRow(header, true), ...body.map((row) => makeRow(row, false))],
  });
}

/* ---------- Conversión ---------- */

function convert(markdown) {
  const lines = markdown.replace(/\r\n/g, "\n").split("\n");
  const blocks = [];
  let i = 0;
  let inHeaderBlock = true; // Hasta el primer "---": líneas "**Etiqueta:** valor" de la portada.
  let listInstance = 0; // Cada lista numerada nueva vuelve a empezar en 1.
  let previousWasList = false;

  const isSpecial = (line) =>
    /^(#{1,3} |\|)|^---\s*$|^!\[/.test(line) || /^(- |\d+\. )/.test(line) || line.trim() === "";

  while (i < lines.length) {
    const line = lines[i];

    if (line.trim() === "") { i++; continue; }

    const startsList = /^(- |\d+\. )/.test(line);
    if (!startsList) previousWasList = false;

    if (/^---\s*$/.test(line)) {
      inHeaderBlock = false;
      blocks.push(new Paragraph({
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "C9C6BC", space: 1 } },
        spacing: { before: 120, after: 240 }, children: [],
      }));
      i++; continue;
    }

    const heading = line.match(/^(#{1,3}) (.*)$/);
    if (heading) {
      const level = heading[1].length;
      const style = [null, HeadingLevel.TITLE, HeadingLevel.HEADING_1, HeadingLevel.HEADING_2][level];
      blocks.push(new Paragraph({ heading: style, children: inlineRuns(heading[2]) }));
      i++; continue;
    }

    const image = line.match(/^!\[([^\]]*)\]\(([^)]+)\)/);
    if (image) { blocks.push(...imageParagraph(image[1], image[2])); i++; continue; }

    if (line.startsWith("|")) {
      const tableLines = [];
      while (i < lines.length && lines[i].startsWith("|")) tableLines.push(lines[i++]);
      blocks.push(buildTable(tableLines));
      blocks.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
      continue;
    }

    const listItem = line.match(/^(- |(\d+)\. )(.*)$/);
    if (listItem) {
      const numbered = Boolean(listItem[2]);
      if (!previousWasList) listInstance++;
      previousWasList = true;
      let text = listItem[3];
      i++;
      // Líneas de continuación (sangradas) pertenecen al mismo elemento.
      while (i < lines.length && /^ {2,}\S/.test(lines[i])) text += " " + lines[i++].trim();
      blocks.push(new Paragraph({
        numbering: { reference: numbered ? "numbers" : "bullets", level: 0, instance: listInstance },
        spacing: { after: 80 },
        children: inlineRuns(text),
      }));
      continue;
    }

    // Párrafo: une líneas consecutivas. Las líneas tipo "**Etiqueta:** valor" de la
    // cabecera del informe se mantienen como párrafos separados.
    if (inHeaderBlock && /^\*\*[^*]+:\*\*/.test(line)) {
      blocks.push(new Paragraph({ spacing: { after: 40 }, children: inlineRuns(line) }));
      i++; continue;
    }
    let text = line;
    i++;
    while (i < lines.length && !isSpecial(lines[i])) {
      text += " " + lines[i++].trim();
    }
    blocks.push(new Paragraph({ spacing: { after: 160 }, children: inlineRuns(text) }));
  }
  return blocks;
}

const heading = (size, before, after) => ({
  run: { font: FONT, size, bold: true, color: ACCENT },
  paragraph: { spacing: { before, after }, keepNext: true, keepLines: true },
});

const doc = new Document({
  creator: "Steven Cuéllar",
  title: "Auditoría ética de un sistema de asignación automática de notas",
  styles: {
    default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { line: 276 } } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 40, bold: true, color: "1D2433" },
        paragraph: { spacing: { before: 0, after: 200 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        ...heading(30, 360, 160), paragraph: { ...heading(30, 360, 160).paragraph, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        ...heading(25, 240, 120), paragraph: { ...heading(25, 240, 120).paragraph, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 540, hanging: 300 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: { size: { width: PAGE_WIDTH, height: 15840 }, margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN } },
    },
    headers: { default: new Header({ children: [new Paragraph({
      alignment: AlignmentType.RIGHT,
      children: [new TextRun({ text: "Auditoría ética · Algoritmo de notas tipo Ofqual", size: 16, color: "888888" })],
    })] }) },
    footers: { default: new Footer({ children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "888888" })],
    })] }) },
    children: convert(fs.readFileSync(INPUT, "utf8")),
  }],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync(OUTPUT, buffer);
  console.log(`Informe exportado a ${OUTPUT} (${Math.round(buffer.length / 1024)} KB)`);
});
