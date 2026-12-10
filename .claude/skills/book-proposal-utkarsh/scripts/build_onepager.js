// Build a one-page book proposal (.docx) from a JSON content file.
// Usage: node build_onepager.js proposal.json out.docx [--size 19]
// JSON: { title, subtitle, meta:[...], hook, sections:[{head, paras?:[..], bullets?:[..], table?:[[left,right],..]}] }
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat, BorderStyle,
        Table, TableRow, TableCell, WidthType, ShadingType } = require("docx");

const [, , inPath, outPath, ...rest] = process.argv;
const sizeArg = rest.indexOf("--size");
const SZ = sizeArg >= 0 ? parseInt(rest[sizeArg + 1], 10) : 19;   // half-points: 19 = 9.5 pt
const C = JSON.parse(fs.readFileSync(inPath, "utf8"));
const INK = "1B2433", MUTE = "4A5568", ACC = "1F4E8C", RULE = "C9D1DD", F = "Calibri";
const PAGE_W = 12240, MARGIN = 860, TEXT_W = PAGE_W - 2 * MARGIN;

const run = (t, o = {}) => new TextRun({ text: t, font: F, size: SZ, color: INK, ...o });
const para = (t, o = {}) => new Paragraph({ children: [run(t)], spacing: { after: 50, line: 245 }, ...o });
const head = (t) => new Paragraph({
  children: [new TextRun({ text: t, font: F, size: SZ, bold: true, color: ACC })],
  spacing: { before: 90, after: 25 },
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: RULE, space: 1 } },
});
const bullet = (t) => new Paragraph({ numbering: { reference: "b", level: 0 }, children: [run(t)], spacing: { after: 20, line: 240 } });
const cell = (t, w, opts = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA },
  margins: { top: 30, bottom: 30, left: 80, right: 80 },
  ...(opts.fill ? { shading: { type: ShadingType.CLEAR, color: "auto", fill: opts.fill } } : {}),
  children: [new Paragraph({ children: [run(t, { size: SZ - 2, ...(opts.run || {}) })], spacing: { after: 0, line: 228 } })],
});
const table = (rows) => {
  const w1 = Math.round(TEXT_W * 0.42), w2 = TEXT_W - w1;
  const header = new TableRow({ tableHeader: true, children: [
    cell("Title", w1, { fill: "E8EDF4", run: { bold: true } }), cell("How this book differs", w2, { fill: "E8EDF4", run: { bold: true } })] });
  return new Table({ width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: [w1, w2],
    rows: [header, ...rows.map(([a, b]) => new TableRow({ children: [cell(a, w1, { run: { italics: false } }), cell(b, w2)] }))] });
};

const body = [
  new Paragraph({ children: [new TextRun({ text: C.title, font: F, size: 32, bold: true, color: INK })], spacing: { after: 10 } }),
  new Paragraph({ children: [new TextRun({ text: C.subtitle, font: F, size: 22, color: MUTE })], spacing: { after: 30 } }),
  new Paragraph({ children: [run(C.meta.join("  ·  "), { size: SZ - 3, color: MUTE })], spacing: { after: 70 } }),
  new Paragraph({ children: [run(C.hook, { italics: true, size: SZ + 2 })], spacing: { after: 40 },
    border: { left: { style: BorderStyle.SINGLE, size: 18, color: ACC, space: 6 } }, indent: { left: 120 } }),
];
for (const s of C.sections) {
  body.push(head(s.head));
  (s.paras || []).forEach(t => body.push(para(t)));
  (s.bullets || []).forEach(t => body.push(bullet(t)));
  if (s.table) body.push(table(s.table));
}

const doc = new Document({
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 280, hanging: 180 } } } }] }] },
  sections: [{ properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: 700, bottom: 640, left: MARGIN, right: MARGIN } } }, children: body }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(outPath, b); console.log("wrote", outPath); });
