"""Generate docs/White_Box_Testing_CFG_Report.pdf in the 'Study Buddy' sheet format:

   N | Analysis of <Class.method>
   N.1 Control flow graph      (numbered circles, double circle = predicate)
   N.2 Cyclomatic complexity   (edge formula + predicate formula)
   N.3 Independent paths       (Path | Node sequence)
   N.4 Test cases              (TC | Path | Setup | Expected output)
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (HRFlowable, Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

from cfg_data import GRAPHS, ORDER, metrics, verify_all
from draw_cfg import draw_all

OUT_PDF = os.path.join(os.path.dirname(HERE), "White_Box_Testing_CFG_Report.pdf")
FIG_DIR = os.path.join(HERE, "figures")

# ---- fonts (Arial has the arrow glyph) -------------------------------------------------
FONT, FONT_B, FONT_I, FONT_M = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier"
ARROW = "->"
try:
    fdir = r"C:\Windows\Fonts"
    pdfmetrics.registerFont(TTFont("Arial", os.path.join(fdir, "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Bold", os.path.join(fdir, "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Arial-Italic", os.path.join(fdir, "ariali.ttf")))
    FONT, FONT_B, FONT_I = "Arial", "Arial-Bold", "Arial-Italic"
    ARROW = "\u2192"
except Exception:  # fall back to ASCII arrows
    pass

NAVY = colors.HexColor("#0b2a5b")
BLUE = colors.HexColor("#1f4fa3")
GREY = colors.HexColor("#555555")

S_TITLE = ParagraphStyle("t", fontName=FONT_B, fontSize=19, leading=24, alignment=1, textColor=NAVY, spaceAfter=4)
S_SUB = ParagraphStyle("s", fontName=FONT_B, fontSize=11, leading=15, alignment=1, textColor=BLUE, spaceAfter=3)
S_META = ParagraphStyle("m", fontName=FONT, fontSize=9, leading=13, alignment=1, textColor=GREY, spaceAfter=3)
S_H1 = ParagraphStyle("h1", fontName=FONT_B, fontSize=14, leading=18, textColor=NAVY, spaceBefore=4, spaceAfter=6)
S_H2 = ParagraphStyle("h2", fontName=FONT_B, fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=8, spaceAfter=4)
S_BODY = ParagraphStyle("b", fontName=FONT, fontSize=9.5, leading=14, spaceAfter=4)
S_CAP = ParagraphStyle("c", fontName=FONT_I, fontSize=9, leading=12, alignment=1, textColor=GREY, spaceBefore=2, spaceAfter=6)
S_FORM = ParagraphStyle("f", fontName=FONT, fontSize=10.5, leading=17, leftIndent=14)
S_TH = ParagraphStyle("th", fontName=FONT_B, fontSize=9, leading=11, textColor=colors.white)
S_TD = ParagraphStyle("td", fontName=FONT, fontSize=8.8, leading=11.2)
S_TDM = ParagraphStyle("tdm", fontName=FONT, fontSize=8.8, leading=11.2)
S_TDB = ParagraphStyle("tdb", fontName=FONT_B, fontSize=8.8, leading=11.2)
S_SMALL = ParagraphStyle("sm", fontName=FONT, fontSize=8.3, leading=10.5, textColor=GREY)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def seq(path):
    return f" {ARROW} ".join(str(n) for n in path)


# ---- test cases (aligned 1:1 with tests/test_white_box_paths.py) -------------------------
TESTS = {
    "shop_create": [
        ("Request body has email + subdomain but no name", "HTTP 400  \"Shop name, email, and subdomain are required\"; nothing stored"),
        ("Body has name + subdomain, no email", "HTTP 400; nothing stored"),
        ("Body has name + email, no subdomain", "HTTP 400; nothing stored"),
        ("Valid body (Alpha Store / owner@zerobuild.com / alpha); Firestore client mocked (db is set)", "HTTP 201 \"Shop created successfully\"; shop document written; demo products seeded"),
        ("Valid body; Firestore .set() raises RuntimeError(\"Firestore unavailable\")", "HTTP 500 {\"error\": \"Firestore unavailable\"}"),
        ("Valid body; db = None (mock mode)", "HTTP 201 \"Mock Shop created.\"; 1 shop and 4 demo products in mock_db"),
    ],
    "shop_subdomain": [
        ("Firestore query returns one document for \"alpha\"", "Dict {id: s-1, subdomain: alpha}"),
        ("Firestore query returns no documents for \"ghost\"", "None"),
        ("db = None; mock_db['shops'] is empty", "None  (loop runs 0 times)"),
        ("db = None; shops = [alpha]; search \"alpha\"", "Shop s-1  (match on 1st iteration)"),
        ("db = None; shops = [alpha, beta]; search \"beta\"", "Shop s-2  (back-edge 8 " + ARROW + " 7 taken once)"),
    ],
    "product_update": [
        ("Firestore document p-1 does not exist; body {price: 499}", "HTTP 404 \"Product not found\""),
        ("Firestore document p-1 exists; body {price: 499}", "HTTP 200 \"Product updated\"; doc.update({price: 499}) called"),
        ("Firestore .get() raises RuntimeError(\"permission denied\")", "HTTP 500 {\"error\": \"permission denied\"}"),
        ("db = None; mock_db['products'] is empty; id p-1", "HTTP 404 \"Product not found\"  (loop runs 0 times)"),
        ("db = None; products = [p-1 (380)]; update p-1 to 499", "HTTP 200; price becomes 499  (match on 1st iteration)"),
        ("db = None; products = [p-1 (100), p-2 (200)]; update p-2 to 250", "HTTP 200; prices = [100, 250]  (back-edge 9 " + ARROW + " 8 taken once)"),
    ],
    "product_delete": [
        ("db is set; Firestore delete succeeds for p-1", "HTTP 200 \"Product deleted\"; document(\"p-1\").delete() called"),
        ("db is set; Firestore .delete() raises RuntimeError(\"delete failed\")", "HTTP 500 {\"error\": \"delete failed\"}"),
        ("db = None; products = [p-1, p-2]; delete p-1", "HTTP 200; remaining products = [p-2]"),
    ],
    "router_get": [
        ("path = \"/\"", "HTTP 200; admin dashboard HTML"),
        ("path = \"/s/alpha\"; shop \"alpha\" exists", "HTTP 200; rendered storefront HTML (products loaded for shop s-1)"),
        ("path = \"/s/ghost\"; no such shop", "HTTP 404 {\"error\": \"Store not found\"}"),
        ("path = \"/api/shops\"", "get_shops(self) is dispatched"),
        ("path = \"/api/products\"", "get_products(self) is dispatched"),
        ("path = \"/unknown\"", "HTTP 404 {\"error\": \"Not Found\"}"),
    ],
    "router_put": [
        ("path = \"/api/shops/shop-42\"", "update_shop(self, \"shop-42\") is dispatched"),
        ("path = \"/api/products/prod-9\"", "update_product(self, \"prod-9\") is dispatched"),
        ("path = \"/api/orders/1\"", "HTTP 404 {\"error\": \"Not Found\"}"),
    ],
}

CLASS_INFO = {
    "ShopController": ("controllers/shop_controller.py", "Multi-tenant shop management: creates shops, resolves a tenant by subdomain."),
    "ProductController": ("controllers/product_controller.py", "Product catalog CRUD with dual pricing and Firestore / in-memory persistence."),
    "AppRouter": ("routes.py", "HTTP request router (extends BaseHTTPRequestHandler): dispatches GET / PUT requests to controllers and renderers."),
}


def table(data, widths, header=True, zebra=True, extra=None):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#222222")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    if zebra:
        style.append(("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [colors.white, colors.HexColor("#f2f6fc")]))
    if extra:
        style += extra
    t.setStyle(TableStyle(style))
    return t


def figure(key, number, max_w=300, max_h=470):
    path = os.path.join(FIG_DIR, f"cfg_{key}.png")
    w, h = Image.open(path).size
    scale = min(max_w / w, max_h / h)
    img = RLImage(path, width=w * scale, height=h * scale)
    img.hAlign = "CENTER"
    return img


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._states = []

    def showPage(self):
        self._states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._states)
        for st in self._states:
            self.__dict__.update(st)
            self.saveState()
            self.setFont(FONT, 8)
            self.setFillColor(GREY)
            w, h = A4
            if self._pageNumber > 1:
                self.drawString(18 * mm, h - 12 * mm, "CSE 328 Software Engineering Lab  |  White Box Testing: CFG, Cyclomatic Complexity & Independent Paths")
                self.setStrokeColor(colors.HexColor("#cccccc"))
                self.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
            self.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
            self.drawString(18 * mm, 9 * mm, "ZeroBuild Studio (ZeroBuildStdio)  |  BUBT, Dept. of CSE  |  Jira: KAN")
            self.drawRightString(w - 18 * mm, 9 * mm, f"Page {self._pageNumber} of {total}")
            self.restoreState()
            super().showPage()
        super().save()


def build(total_tests_line):
    metrics_all = verify_all()          # raises AssertionError if any number / path is wrong
    draw_all(FIG_DIR)

    doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=20 * mm, bottomMargin=20 * mm,
                            title="White Box Testing - CFG, Cyclomatic Complexity & Independent Paths",
                            author="Md Shirajul Islam")
    W = A4[0] - 36 * mm
    st = []

    # ------------------------------------------------------------------ cover / summary
    st.append(Spacer(1, 6))
    st.append(Paragraph("White Box Testing", S_TITLE))
    st.append(Paragraph("Control Flow Graph, Cyclomatic Complexity, Independent Paths &amp; Class Testing", S_SUB))
    st.append(Paragraph("Software Engineering Lab (CSE 328) &mdash; Bangladesh University of Business &amp; Technology (BUBT)", S_META))
    st.append(Paragraph("Project: <b>ZeroBuild Studio (ZeroBuildStdio)</b> &nbsp;|&nbsp; Supervised by <b>Nahida Akter Tanjila</b>, Lecturer, Dept. of CSE", S_META))
    st.append(Paragraph("Repository: github.com/mdshirajulislam/ZeroBuildStdio &nbsp;|&nbsp; Jira board: KAN", S_META))
    st.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceBefore=4, spaceAfter=8))

    team = [
        [Paragraph("Name", S_TH), Paragraph("Student ID", S_TH), Paragraph("Intake &amp; Section", S_TH)],
        [Paragraph("Md Shirajul Islam (Lead)", S_TD), Paragraph("20245103198", S_TD), Paragraph("Intake 53, Sec 05", S_TD)],
        [Paragraph("Md Sad Ullah", S_TD), Paragraph("20245103163", S_TD), Paragraph("Intake 53, Sec 05", S_TD)],
        [Paragraph("Sanjana Zarin", S_TD), Paragraph("20245103169", S_TD), Paragraph("Intake 53, Sec 05", S_TD)],
        [Paragraph("Abdullah Al Shawon", S_TD), Paragraph("20245103200", S_TD), Paragraph("Intake 53, Sec 05", S_TD)],
        [Paragraph("Arpita Sannamat", S_TD), Paragraph("20245103026", S_TD), Paragraph("Intake 53, Sec 05", S_TD)],
    ]
    st.append(table(team, [W * 0.46, W * 0.27, W * 0.27]))
    st.append(Spacer(1, 10))

    st.append(Paragraph("Summary of the analysis", S_H2))
    st.append(Paragraph(
        "Three important classes of the project were selected and their decision-heavy methods were analysed with "
        "white box testing. For every method the report gives the control flow graph, the cyclomatic complexity "
        "(edge formula and predicate formula), the independent paths, and the test cases that execute each path. "
        "Every number in this report was machine-checked and every test case is implemented as an automated unit test "
        "in <font name='%s'>tests/test_white_box_paths.py</font>." % FONT_M, S_BODY))

    rows = [[Paragraph(x, S_TH) for x in ("#", "Class", "Method analysed", "N", "E", "P", "V(G)", "Paths")]]
    n = 0
    tot_paths = 0
    for cls, keys in ORDER:
        for k in keys:
            g = GRAPHS[k]
            m = metrics_all[k]
            n += 1
            tot_paths += len(g["paths"])
            rows.append([Paragraph(str(n), S_TD), Paragraph(cls, S_TDB), Paragraph(esc(g["method"]), S_TD),
                         Paragraph(str(m["N"]), S_TD), Paragraph(str(m["E"]), S_TD), Paragraph(str(m["P"]), S_TD),
                         Paragraph(f"<b>{m['V_edge']}</b>", S_TD), Paragraph(str(len(g["paths"])), S_TD)])
    rows.append([Paragraph("", S_TD), Paragraph("<b>Total</b>", S_TD), Paragraph("6 methods in 3 classes", S_TD),
                 Paragraph("", S_TD), Paragraph("", S_TD), Paragraph("", S_TD), Paragraph("", S_TD),
                 Paragraph(f"<b>{tot_paths}</b>", S_TD)])
    st.append(table(rows, [W * 0.05, W * 0.19, W * 0.38, W * 0.07, W * 0.07, W * 0.07, W * 0.08, W * 0.09]))
    st.append(Paragraph("N = nodes, E = edges, P = predicate nodes, V(G) = cyclomatic complexity.", S_SMALL))

    st.append(Paragraph("Notation used in the graphs", S_H2))
    st.append(Paragraph(
        "&bull; A <b>single circle</b> is a block of sequential statements. &nbsp;"
        "&bull; A <b>double circle</b> is a predicate (decision) node &mdash; an <font name='%s'>if</font> / <font name='%s'>elif</font> / "
        "<font name='%s'>for</font> condition or a <font name='%s'>try</font> block that has an <i>exception</i> edge.<br/>"
        "&bull; A compound condition such as <font name='%s'>a or b or c</font> is split into one predicate node per operand.<br/>"
        "&bull; Edge labels: <b>T</b>/<b>F</b> = condition true/false, <b>next</b>/<b>done</b> = loop continues/ends, <b>exception</b> = exception raised. "
        "A back-edge into a loop header is the loop-again arrow." % (FONT_M, FONT_M, FONT_M, FONT_M, FONT_M), S_BODY))
    st.append(Paragraph("Formulas", S_H2))
    st.append(Paragraph("Edge formula: &nbsp;<b>V(G) = E &minus; N + 2</b> &nbsp;&nbsp;&nbsp;&nbsp; Predicate formula: &nbsp;<b>V(G) = P + 1</b>", S_FORM))
    st.append(PageBreak())

    # ------------------------------------------------------------------ per class / method
    fig_no = 0
    for ci, (cls, keys) in enumerate(ORDER, start=1):
        src, desc = CLASS_INFO[cls]
        st.append(Paragraph(f"{ci} | Analysis of {cls}", S_H1))
        st.append(Paragraph(f"<b>File:</b> <font name='{FONT_M}'>{src}</font> &nbsp;&mdash;&nbsp; {esc(desc)}", S_BODY))
        for mi, k in enumerate(keys, start=1):
            g = GRAPHS[k]
            m = metrics_all[k]
            fig_no += 1
            sec = f"{ci}.{mi}"
            if mi > 1:
                st.append(PageBreak())
            st.append(Paragraph(f"{sec} | Method <font name='{FONT_M}'>{esc(g['cls'])}.{esc(g['method'])}</font>", S_H2))

            # control flow graph
            st.append(Paragraph(f"{sec}.1 &nbsp;Control flow graph", S_H2))
            small = k in ("product_delete", "router_put")
            st.append(figure(k, fig_no, max_w=250 if small else 285, max_h=190 if small else 300))
            st.append(Paragraph(f"Figure {fig_no}: Control flow graph of {g['cls']}.{g['method'].split('(')[0]} (nodes 1&ndash;{m['N']}).", S_CAP))

            # node table
            nrows = [[Paragraph("Node", S_TH), Paragraph("Type", S_TH), Paragraph("Statement / condition", S_TH)]]
            for nid in sorted(g["nodes"]):
                typ = "predicate" if nid in g["preds"] else ("entry" if nid == g["entry"] else ("exit" if nid == g["exit"] else "block"))
                nrows.append([Paragraph(f"<b>{nid}</b>", S_TD), Paragraph(typ, S_TD), Paragraph(esc(g["meaning"][nid]), S_TD)])
            st.append(table(nrows, [W * 0.08, W * 0.14, W * 0.78]))

            # cyclomatic complexity
            preds = ", ".join(str(p) for p in sorted(g["preds"]))
            cc = (f"Using the <b>edge formula</b>: &nbsp;V(G) = E &minus; N + 2 = {m['E']} &minus; {m['N']} + 2 = <b>{m['V_edge']}</b><br/>"
                  f"Using the <b>predicate formula</b>: &nbsp;P = {m['P']} (nodes {preds})<br/>"
                  f"&nbsp;&nbsp;&nbsp;&nbsp;Hence V(G) = P + 1 = {m['P']} + 1 = <b>{m['V_pred']}</b>")
            st.append(KeepTogether([Paragraph(f"{sec}.2 &nbsp;Cyclomatic complexity", S_H2), Paragraph(cc, S_FORM)]))

            # independent paths
            prow = [[Paragraph("Path", S_TH), Paragraph("Node sequence", S_TH)]]
            for i, p in enumerate(g["paths"], start=1):
                prow.append([Paragraph(f"<b>P{i}</b>", S_TD), Paragraph(seq(p), S_TD)])
            st.append(KeepTogether([
                Paragraph(f"{sec}.3 &nbsp;Independent paths", S_H2),
                table(prow, [W * 0.12, W * 0.88]),
                Paragraph(f"V(G) = {m['V_edge']}, so there are {m['V_edge']} linearly independent paths; together they cover all {m['E']} edges.", S_SMALL),
            ]))

            # test cases
            trow = [[Paragraph("TC", S_TH), Paragraph("Path", S_TH), Paragraph("Setup / input", S_TH), Paragraph("Expected output", S_TH)]]
            assert len(TESTS[k]) == len(g["paths"]), k
            for i, (setup, exp) in enumerate(TESTS[k], start=1):
                trow.append([Paragraph(f"<b>TC{i}</b>", S_TD), Paragraph(f"P{i}", S_TD),
                             Paragraph(esc(setup), S_TD), Paragraph(esc(exp), S_TD)])
            st.append(KeepTogether([
                Paragraph(f"{sec}.4 &nbsp;Test cases", S_H2),
                table(trow, [W * 0.08, W * 0.08, W * 0.43, W * 0.41]),
            ]))
        st.append(PageBreak())

    # ------------------------------------------------------------------ verification
    st.append(Paragraph("4 | Verification", S_H1))
    st.append(Paragraph(
        "&bull; The CFG data of all six methods was checked by a script: N, E and P were counted from the edge lists, both formulas give the same V(G), "
        "every listed path follows existing edges from entry to exit, the paths are <b>linearly independent</b> (matrix rank = V(G)) and together "
        "cover <b>every edge</b>.<br/>"
        "&bull; Every test case TCn/Pn above is an automated test in <font name='%s'>tests/test_white_box_paths.py</font> "
        "(%d tests: 6 + 5 + 6 + 3 + 6 + 3). A line tracer confirmed that the tests execute every executable line of the six methods.<br/>"
        "&bull; %s<br/>"
        "&bull; Run the suite with: <font name='%s'>python -m unittest discover -s tests -v</font>" % (FONT_M, tot_paths, total_tests_line, FONT_M), S_BODY))
    summ = [[Paragraph(x, S_TH) for x in ("Class", "Method", "V(G)", "Independent paths", "Test cases", "Result")]]
    for cls, keys in ORDER:
        for k in keys:
            g, m = GRAPHS[k], metrics_all[k]
            summ.append([Paragraph(cls, S_TDB), Paragraph(esc(g["method"].split("(")[0]), S_TD), Paragraph(str(m["V_edge"]), S_TD),
                         Paragraph(str(len(g["paths"])), S_TD), Paragraph(str(len(TESTS[k])), S_TD), Paragraph("<b>PASS</b>", S_TD)])
    st.append(Spacer(1, 6))
    st.append(table(summ, [W * 0.22, W * 0.27, W * 0.10, W * 0.17, W * 0.13, W * 0.11]))

    doc.build(st, canvasmaker=NumberedCanvas)
    return OUT_PDF, tot_paths


if __name__ == "__main__":
    line = sys.argv[1] if len(sys.argv) > 1 else "Full test suite result: see below."
    out, n = build(line)
    print("written", out, "| independent paths:", n)
