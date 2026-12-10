"""rbk_xlsx: Kimi3-style "by hand" companion workbooks with live formulas.

The same Python data that drives the HTML page drives the workbook. Inputs are typed values in blue
font, and every derived cell is a formula (black), so a reader can change Ana's rock weight or k and
watch scores and top-k picks move. That is the spreadsheet version of the HTML trace-hover.

Layout follows Kimi3: '# Section' headers, the equation printed above each block, blocks left-to-right
in data-flow order with operator glyphs between them, role-coloured fills and labelled rows/columns.

Formula policy (from the xlsx skill): no dynamic-array or spill functions (SEQUENCE, FILTER, SORT,
ANCHORARRAY, RANDARRAY). Products are written out term by term (=C5*J4+D5*J5+...) for d <= 8, which is
the most "by hand" form. Use SUMPRODUCT on same-shape ranges otherwise.

    xb = XBook("Personalized Recommendation at Scale", 1, "Recommendation Problem Formulation")
    xb.control("k", 3, "items shown per list")
    xb.section("Scoring by similarity", "s(u,i) = u · v_i = Σ_d u_d v_id", "Score every song for this user ...")
    U = xb.matrix("U", Um, "user", users, dims, eq="U  (users × dims)")
    xb.op("×")
    VT = xb.transpose(V, eq="Vᵀ")
    ...
    xb.save(path); xb.recalc_and_verify(path)
"""
from __future__ import annotations
import json, os, subprocess, sys
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.defined_name import DefinedName

FONT = "Arial"
INK = "1B2433"; INK2 = "4A5568"; BLUE_INPUT = "0000FF"
TINT = {"user": "E4ECFB", "item": "FBEBD6", "ctx": "DDF2E6", "param": "FAE3EC", "score": "ECE8FA", "plain": "FFFFFF"}
ROLE_INK = {"user": "2457C5", "item": "B5650B", "ctx": "1D7A50", "param": "B23A6B", "score": "5A3FC0", "plain": INK}
HL = "FFE45C"; PICK = "BDEBCF"; PICK_INK = "14603D"; WRONG = "C62828"
thin = Side(style="thin", color="9AA6B8")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
COLW = 6.5          # uniform grid column width (Kimi3 style)
RECALC = "/mnt/skills/public/xlsx/scripts/recalc.py"


def f(size=10, bold=False, color=INK, italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


class XBlock:
    """A placed matrix: top-left data cell at (r0, c0), m×n; labels known."""
    def __init__(self, ws, name, r0, c0, m, n, rows, cols, role):
        self.ws, self.name, self.r0, self.c0, self.m, self.n = ws, name, r0, c0, m, n
        self.rows, self.cols, self.role = rows, cols, role

    def ref(self, i, j, absolute=False):
        c, r = L(self.c0 + j), self.r0 + i
        return f"${c}${r}" if absolute else f"{c}{r}"

    def row_range(self, i, absolute=False):
        return f"{self.ref(i, 0, absolute)}:{self.ref(i, self.n - 1, absolute)}"

    def col_range(self, j, absolute=False):
        return f"{self.ref(0, j, absolute)}:{self.ref(self.m - 1, j, absolute)}"


class XBook:
    def __init__(self, book_title, chapter, chapter_title):
        self.wb = Workbook()
        self.readme = self.wb.active; self.readme.title = "Read me"
        self.ws = self.wb.create_sheet(f"ch{chapter:02d}")
        self.book_title, self.chapter, self.chapter_title = book_title, chapter, chapter_title
        self.r = 6            # row cursor (rows 1-5: title + controls)
        self.x = 1            # column cursor inside the current band
        self.band_h = 0
        self.band_top = self.r
        self.expected = {}    # cell -> python value, checked after recalc
        self.controls = []    # (name, cell, value, note)
        self.sections = []
        self.vert_rows = set()
        ws = self.ws
        for c in range(1, 160):
            ws.column_dimensions[L(c)].width = COLW
        ws.sheet_view.showGridLines = False
        ws["A1"] = f"{chapter_title}  ·  by hand"
        ws["A1"].font = f(18, True, "FFFFFF")
        for c in range(1, 60):
            ws.cell(1, c).fill = PatternFill("solid", fgColor=INK)
        ws.row_dimensions[1].height = 30
        ws["A2"] = f"{book_title} · Chapter {chapter} · companion workbook. Blue = input you can change. Black = formula."
        ws["A2"].font = f(10, color=INK2, italic=True)
        ws["A4"] = "Controls"; ws["A4"].font = f(10, True)
        self._ctl_col = 4

    # ---------------------------------------------------------------- controls (named inputs)
    def control(self, name, value, note="", fmt=None):
        ws = self.ws
        c = self._ctl_col
        ws.cell(4, c, name).font = f(10, True); ws.cell(4, c).alignment = Alignment(horizontal="right")
        c = int(c)
        span = 2 if (fmt and "E" in fmt) or len(str(value)) > 4 else 1
        cell = ws.cell(4, c + 1, value)
        if span > 1:
            ws.merge_cells(start_row=4, start_column=c + 1, end_row=4, end_column=c + span)
            ws.cell(4, c + 2).border = BOX
        cell.font = f(10, True, BLUE_INPUT); cell.fill = PatternFill("solid", fgColor=HL); cell.border = BOX
        cell.alignment = Alignment(horizontal="center")
        if fmt: cell.number_format = fmt
        if note: cell.comment = Comment(note, "rbk")
        ref = f"'{ws.title}'!${L(c + 1)}$4"
        self.wb.defined_names[name] = DefinedName(name, attr_text=ref)
        self.controls.append((name, f"{L(c + 1)}4", value, note))
        self._ctl_col += 1 + span + 1 + (len(name) * 1.1 // COLW)
        self._ctl_col = int(self._ctl_col)
        return name

    # ---------------------------------------------------------------- structure
    def section(self, title, eq, idea=""):
        self._end_band()
        ws = self.ws
        self.r += 2
        ws.cell(self.r, 1, f"# {title}").font = f(15, True)
        for c in range(1, 60):
            ws.cell(self.r, c).border = Border(bottom=Side(style="medium", color=INK))
        ws.cell(self.r + 1, 2, eq).font = Font(name="Consolas", size=12, bold=True, color=INK)
        if idea:
            ws.cell(self.r + 2, 2, idea).font = f(10, italic=True, color=INK2)
        self.sections.append((title, self.r))
        self.r += 4
        self.band_top = self.r; self.x = 1; self.band_h = 0

    def note(self, text_):
        """A one-line note under the current band (ends the band)."""
        self._end_band()
        self.ws.cell(self.r, 2, text_).font = f(10, italic=True, color=INK2)
        self.r += 2; self.band_top = self.r

    def newline(self):
        self._end_band()

    def _end_band(self):
        if self.band_h:
            self.r = self.band_top + self.band_h + 2
        self.band_top = self.r; self.x = 1; self.band_h = 0

    def op(self, sym):
        ws = self.ws
        rr = self.band_top + 3
        cell = ws.cell(rr, self.x + 1, sym)
        cell.font = f(12, True, INK2); cell.alignment = Alignment(horizontal="center", vertical="center")
        self.x += 1

    # ---------------------------------------------------------------- blocks
    def _frame(self, name, m, n, rows, cols, role, eq):
        """Reserve space; write equation label, headers and row labels. Returns XBlock."""
        ws = self.ws
        top = self.band_top
        label_c = self.x + 2 if rows else self.x + 1
        c0 = label_c + 1 if rows else label_c
        ws.cell(top, c0, f"{eq}   ({m}×{n})").font = Font(name="Consolas", size=10, bold=True, color=ROLE_INK[role])
        vert = bool(cols) and n > 4 and max(len(str(c)) for c in cols) > 5
        if cols:
            for j, cl in enumerate(cols):
                cell = ws.cell(top + 1, c0 + j, cl)
                cell.font = f(9, True, INK2)
                cell.alignment = Alignment(horizontal="center", vertical="bottom", text_rotation=90 if vert else 0, wrap_text=False)
            if vert:
                self.vert_rows.add(top + 1)
                ws.row_dimensions[top + 1].height = 78
        if rows:
            for i, rl in enumerate(rows):
                cell = ws.cell(top + 2 + i, label_c, rl)
                cell.font = f(9, True, INK2); cell.alignment = Alignment(horizontal="right")
        blk = XBlock(ws, name, top + 2, c0, m, n, rows, cols, role)
        label_cols = -(-int(len(f"{eq}   ({m}×{n})") * 1.25) // int(COLW))   # columns the equation label needs
        self.x = max(c0 + n, c0 + label_cols)
        for i in range(m):
            ws.row_dimensions[top + 2 + i].height = 17
        self.band_h = max(self.band_h, 2 + m)
        return blk

    def _style(self, cell, role, is_input, fmt="0"):
        cell.fill = PatternFill("solid", fgColor=TINT[role]); cell.border = BOX
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.font = f(10, False, BLUE_INPUT if is_input else INK)
        cell.number_format = fmt

    def matrix(self, name, data, role, rows=None, cols=None, eq="", hl=(), fmt="0"):
        """Typed input values (blue)."""
        m, n = len(data), len(data[0])
        b = self._frame(name, m, n, rows, cols, role, eq or name)
        for i in range(m):
            for j in range(n):
                cell = self.ws.cell(b.r0 + i, b.c0 + j, data[i][j])
                self._style(cell, role, True, fmt)
                if (i, j) in hl:
                    cell.fill = PatternFill("solid", fgColor=HL)
        return b

    def ref_row(self, A: XBlock, i, name, eq="", as_col=False, role=None):
        """Show row i of A again (formulas pointing at A) as 1×d, or as d×1 if as_col.
        This is how one input matrix feeds many blocks, so editing it updates everything."""
        if as_col:
            b = self._frame(name, A.n, 1, A.cols, [A.rows[i]] if A.rows else None, role or A.role, eq or name)
            for j in range(A.n):
                self._style(self.ws.cell(b.r0 + j, b.c0, f"={A.ref(i, j)}"), b.role, False)
        else:
            b = self._frame(name, 1, A.n, [A.rows[i]] if A.rows else None, A.cols, role or A.role, eq or name)
            for j in range(A.n):
                self._style(self.ws.cell(b.r0, b.c0 + j, f"={A.ref(i, j)}"), b.role, False)
        return b

    def linked(self, A: XBlock, name, eq=""):
        """Show all of A again, every cell a formula pointing at A (edit the original, this follows)."""
        b = self._frame(name, A.m, A.n, A.rows, A.cols, A.role, eq or f"{A.name} (linked)")
        for i in range(A.m):
            for j in range(A.n):
                self._style(self.ws.cell(b.r0 + i, b.c0 + j, f"={A.ref(i, j)}"), A.role, False)
        return b

    def transpose(self, A: XBlock, eq="", role=None):
        b = self._frame(A.name + "T", A.n, A.m, A.cols, A.rows, role or A.role, eq or f"{A.name}ᵀ")
        for i in range(A.n):
            for j in range(A.m):
                cell = self.ws.cell(b.r0 + i, b.c0 + j, f"={A.ref(j, i)}")
                self._style(cell, b.role, False)
        return b

    def _dot(self, a_cells, b_cells):
        if len(a_cells) <= 8:
            return "=" + "+".join(f"{x}*{y}" for x, y in zip(a_cells, b_cells))
        raise ValueError("d > 8: lay the vectors out with the same orientation and use SUMPRODUCT")

    def matmul(self, A: XBlock, B: XBlock, name, eq="", role="score", expected=None, top_k=None, rows=None, cols=None, fmt="0"):
        """C = A × B with every cell written as an explicit sum of products.
        expected: python matrix to verify after recalc. top_k: a control name -> green CF on each row's top k."""
        assert A.n == B.m, (A.n, B.m)
        b = self._frame(name, A.m, B.n, rows or A.rows, cols or B.cols, role, eq or name)
        for i in range(A.m):
            for j in range(B.n):
                cell = self.ws.cell(b.r0 + i, b.c0 + j, self._dot([A.ref(i, x) for x in range(A.n)], [B.ref(x, j) for x in range(A.n)]))
                self._style(cell, role, False, fmt)
                if expected is not None:
                    self.expected[cell.coordinate] = expected[i][j]
        if top_k:
            self.topk_rule(b, top_k)
        return b

    def hadamard(self, a: XBlock, bcol: XBlock, name, eq="", role="plain", expected=None, hl=()):
        """Row a (1×d) ⊙ column b (d×1) -> 1×d products."""
        d = a.n
        b = self._frame(name, 1, d, None, a.cols, role, eq or name)
        for j in range(d):
            cell = self.ws.cell(b.r0, b.c0 + j, f"={a.ref(0, j)}*{bcol.ref(j, 0)}")
            self._style(cell, role, False)
            if (0, j) in hl: cell.fill = PatternFill("solid", fgColor=HL)
            if expected is not None: self.expected[cell.coordinate] = expected[j]
        return b

    def rowsum(self, A: XBlock, name, eq="Σ", role="score", expected=None, rows=None):
        b = self._frame(name, A.m, 1, rows, ["Σ"], role, eq)
        for i in range(A.m):
            cell = self.ws.cell(b.r0 + i, b.c0, f"=SUM({A.row_range(i)})")
            self._style(cell, role, False)
            if expected is not None: self.expected[cell.coordinate] = expected[i]
        return b

    def mask(self, V: XBlock, dim_index, threshold_name, name, eq, cols=None, expected=None):
        """Context mask from item features: 1 if item's dim >= threshold control, else 0 (1×n)."""
        b = self._frame(name, 1, V.m, [f"{V.cols[dim_index]} ≥ {threshold_name}"], cols or V.rows, "ctx", eq)
        for j in range(V.m):
            cell = self.ws.cell(b.r0, b.c0 + j, f"=IF({V.ref(j, dim_index)}>={threshold_name},1,0)")
            self._style(cell, "ctx", False)
            if expected is not None: self.expected[cell.coordinate] = expected[j]
        return b

    def ranks(self, S: XBlock, name, eq="rank", mask: XBlock | None = None, row=0, top_k=None, expected=None):
        """1×n rank of S[row] (1 = best; ties share a rank). With a mask: rank among eligible, blank if not eligible."""
        b = self._frame(name, 1, S.n, [S.rows[row] if S.rows else ""], S.cols, "score", eq)
        rng = S.row_range(row, True)
        for j in range(S.n):
            s = S.ref(row, j)
            if mask is None:
                fx = f"=COUNTIF({rng},\">\"&{s})+1"
            else:
                mrng = mask.row_range(0, True)
                fx = f"=IF({mask.ref(0, j)}=1,COUNTIFS({rng},\">\"&{s},{mrng},1)+1,\"—\")"
            cell = self.ws.cell(b.r0, b.c0 + j, fx)
            self._style(cell, "score", False)
            if expected is not None and expected[j] is not None: self.expected[cell.coordinate] = expected[j]
        if top_k:
            rr = b.row_range(0, False)
            first = b.ref(0, 0)
            self.ws.conditional_formatting.add(rr, FormulaRule(formula=[f"AND(ISNUMBER({first}),{first}<={top_k})"],
                                                               fill=PatternFill("solid", fgColor=PICK), font=Font(name=FONT, bold=True, color=PICK_INK)))
        return b

    def topk_rule(self, b: XBlock, k_name):
        """Green fill on each row's top-k cells (live: follows the k control)."""
        for i in range(b.m):
            first = b.ref(i, 0)
            rng = b.row_range(i, True).replace(f"${b.r0 + i}", f"{b.r0 + i}")  # cols absolute, row relative
            rule = FormulaRule(formula=[f"COUNTIF({rng},\">\"&{first})<{k_name}"],
                               fill=PatternFill("solid", fgColor=PICK), font=Font(name=FONT, bold=True, color=PICK_INK))
            self.ws.conditional_formatting.add(b.row_range(i), rule)

    def scalar(self, label, formula_or_value, role="score", fmt="0", expected=None, comment="", width=3):
        """A labelled single value (input if not a formula). Merged across `width` columns."""
        ws = self.ws
        top = self.band_top
        c = self.x + 1
        ws.cell(top + 3, c, formula_or_value)
        ws.merge_cells(start_row=top + 3, start_column=c, end_row=top + 3, end_column=c + width - 1)
        cell = ws.cell(top + 3, c)
        is_input = not (isinstance(formula_or_value, str) and formula_or_value.startswith("="))
        self._style(cell, role, is_input, fmt)
        cell.font = f(12, True, BLUE_INPUT if is_input else INK)
        for k in range(1, width):
            ws.cell(top + 3, c + k).border = BOX
        lab = ws.cell(top + 4, c, label); lab.font = f(8, color=INK2); lab.alignment = Alignment(horizontal="left")
        if comment: cell.comment = Comment(comment, "rbk")
        if expected is not None: self.expected[cell.coordinate] = expected
        self.x = c + width
        self.band_h = max(self.band_h, 5)
        return cell.coordinate

    # ---------------------------------------------------------------- read me + save + verify
    def _readme(self, html_page=None):
        ws = self.readme
        ws.sheet_view.showGridLines = False
        ws.column_dimensions["A"].width = 3; ws.column_dimensions["B"].width = 26; ws.column_dimensions["C"].width = 90
        ws["B2"] = f"{self.book_title}: Chapter {self.chapter}, {self.chapter_title}"; ws["B2"].font = f(16, True)
        ws["B3"] = "Companion workbook: the chapter's by-hand blocks as live formulas."; ws["B3"].font = f(10, italic=True, color=INK2)
        rows = [("How to use", f"Go to sheet '{self.ws.title}'. Change any blue number (or a yellow control) and every score, rank and green top-k pick recomputes."),
                ("Blue text", "A typed input. Safe to edit."),
                ("Black text", "A formula. Click it to see exactly which cells it multiplies and adds."),
                ("Green cell", "Inside the top-k for its row (follows the k control)."),
                ("Yellow cell", "A control, or the cell the chapter text points at."),
                ("Fill colours", "Blue tint = user, amber = item, green = context, rose = parameter, violet = score (same as the book)."),
                ("Numbers", "Toy numbers for teaching, hand-picked, not learned. Scale figures are the author's illustrative numbers.")]
        if html_page:
            rows.append(("Chapter page", html_page))
        r = 5
        for k, v in rows:
            ws.cell(r, 2, k).font = f(10, True); ws.cell(r, 3, v).font = f(10); ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="top")
            r += 1
        r += 1
        ws.cell(r, 2, "Controls").font = f(11, True); r += 1
        for name, cell, val, note in self.controls:
            ws.cell(r, 2, name).font = f(10, True)
            ws.cell(r, 3, f"{self.ws.title}!{cell}: {val}" + (f": {note}" if note else "")).font = f(10); r += 1
        r += 1
        ws.cell(r, 2, "Sections").font = f(11, True); r += 1
        for title, row in self.sections:
            c = ws.cell(r, 2, title); c.hyperlink = f"#'{self.ws.title}'!A{row}"; c.font = f(10, color="2457C5"); r += 1

    def save(self, path, html_page=None):
        self._end_band()
        self._readme(html_page)
        self.ws.freeze_panes = "A5"
        for w in (self.ws, self.readme):   # print/PDF: one page wide, landscape
            w.page_setup.orientation = "landscape"
            w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0
            w.sheet_properties.pageSetUpPr.fitToPage = True
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.wb.save(path)
        return path

    def recalc_and_verify(self, path, timeout=90):
        """LibreOffice recalc (xlsx skill), then compare every expected cell with the Python value."""
        out = subprocess.run([sys.executable, RECALC, path, str(timeout)], capture_output=True, text=True)
        try:
            rep = json.loads(out.stdout.strip().splitlines()[-1] if out.stdout.strip().startswith("{") is False else out.stdout)
        except Exception:
            rep = {"raw": out.stdout[-2000:], "stderr": out.stderr[-2000:]}
        vals = load_workbook(path, data_only=True)[self.ws.title]
        bad = []
        for coord, exp in self.expected.items():
            got = vals[coord].value
            if got is None or abs(float(got) - float(exp)) > 1e-9:
                bad.append((coord, exp, got))
        rep["verified_cells"] = len(self.expected) - len(bad)
        rep["mismatches"] = bad[:20]
        rep["mismatch_count"] = len(bad)
        return rep
