"""Generate the complete three-file CFG summary PDF."""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak


OUT = r"D:\SWE Project\docs\Three_File_CFG_Complete.pdf"


def th(text):
    return Paragraph(text, ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white))


def td(text):
    return Paragraph(text, ParagraphStyle("td", fontName="Helvetica", fontSize=7.5, leading=10))


def build():
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="Three-File CFG, Cyclomatic Complexity and Basis Paths")
    styles = getSampleStyleSheet()
    title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold",
                            textColor=colors.HexColor("#0b2a5b"), fontSize=18, leading=22)
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontName="Helvetica-Bold",
                        textColor=colors.HexColor("#1f4fa3"), fontSize=13, leading=16)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontName="Helvetica-Bold",
                        textColor=colors.HexColor("#1f4fa3"), fontSize=10.5, leading=13)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontName="Helvetica",
                          fontSize=8.5, leading=12)

    story = [
        Paragraph("Three-File CFG &amp; Cyclomatic Complexity Report", title),
        Spacer(1, 5),
        Paragraph("routes.py | controllers/shop_controller.py | controllers/product_controller.py",
                  h2),
        Paragraph("Project: ZeroBuild Studio (ZeroBuildStdio) | CSE 328 White Box Testing",
                  body),
        Spacer(1, 10),
    ]

    inventories = [
        ("1. routes.py", [
            ["Feature / Method", "V(G)", "Independent Paths", "Main Test Cases"],
            ["serve_static_file", "2", "2", "File exists / file missing"],
            ["AppRouter.do_OPTIONS", "1", "1", "CORS 204 response"],
            ["AppRouter.do_GET", "27", "27", "Dashboard, storefront, manifest, inactive store, API routes, unknown route"],
            ["AppRouter.do_POST", "19", "19", "POST create/update/action routes and unknown route"],
            ["AppRouter.do_PUT", "3", "3", "Shop, product, unknown route"],
            ["AppRouter.do_DELETE", "3", "3", "Product, coupon, unknown route"],
        ]),
        ("2. controllers/shop_controller.py", [
            ["Feature / Method", "V(G)", "Independent Paths", "Main Test Cases"],
            ["create_shop", "10", "10", "Missing fields, invalid/duplicate subdomain, DB success/error, mock success"],
            ["get_shops", "13", "13", "DB/mock success, role filter, owner UID/email match, exception"],
            ["update_shop", "18", "18", "DB/mock, exists, ownership, success, 403/404/500"],
            ["get_shop_by_subdomain", "5", "5", "Firestore match/empty, mock empty/first match/back-edge match"],
        ]),
        ("3. controllers/product_controller.py", [
            ["Feature / Method", "V(G)", "Independent Paths", "Main Test Cases"],
            ["create_product", "13", "13", "Missing fields, negative/invalid price, variants, DB/mock success/error"],
            ["get_products", "6", "6", "With/without shop_id, DB/mock success/error/filter"],
            ["get_products_for_shop", "2", "2", "DB query / mock list match"],
            ["add_demo_products", "3", "3", "Firestore demo writes / mock demo append"],
            ["update_product", "6", "6", "Firestore missing/existing/error, mock empty/first/back-edge match"],
            ["adjust_stock", "8", "8", "Feature denied, invalid delta, DB/mock, missing, stock clamp"],
            ["delete_product", "3", "3", "Firestore success/error, mock delete/no target"],
        ]),
    ]

    for heading, data in inventories:
        story.append(Paragraph(heading, h1))
        rows = [[th(x) if r == 0 else td(x) for x in row] for r, row in enumerate(data)]
        table = Table(rows, colWidths=[38 * mm, 14 * mm, 20 * mm, 108 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b2a5b")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#777777")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fc")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(table)
        story.append(Spacer(1, 8))

    story.append(PageBreak())
    story.append(Paragraph("Verified Detailed CFG Set", h1))
    story.append(Paragraph(
        "The existing numbered CFG report verifies the following six decision-heavy methods by N, E, P, "
        "V(G), independent-path linear independence, and automated test cases:",
        body))

    verified = [
        ["File", "Method", "N", "E", "P", "V(G)", "Basis Paths"],
        ["routes.py", "do_GET", "13", "17", "5", "6", "6"],
        ["routes.py", "do_PUT", "7", "8", "2", "3", "3"],
        ["shop_controller.py", "create_shop", "11", "15", "5", "6", "6"],
        ["shop_controller.py", "get_shop_by_subdomain", "11", "14", "4", "5", "5"],
        ["product_controller.py", "update_product", "12", "16", "5", "6", "6"],
        ["product_controller.py", "delete_product", "6", "7", "2", "3", "3"],
    ]
    rows = [[th(x) if r == 0 else td(x) for x in row] for r, row in enumerate(verified)]
    table = Table(rows, colWidths=[34 * mm, 48 * mm, 12 * mm, 12 * mm, 12 * mm, 16 * mm, 25 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b2a5b")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#777777")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fc")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(table)

    story.append(Spacer(1, 12))
    story.append(Paragraph("McCabe Formula", h2))
    story.append(Paragraph(
        "E - N + 2 = V(G) &nbsp;&nbsp; | &nbsp;&nbsp; P + 1 = V(G) &nbsp;&nbsp; | &nbsp;&nbsp; "
        "Number of regions = V(G)", body))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Automated artifacts:",
        h2))
    story.append(Paragraph(
        "docs/White_Box_Testing_CFG_Report.pdf | docs/Three_File_CFG_Complete.md | "
        "docs/white_box/cfg_data.py | docs/white_box/draw_cfg.py | "
        "tests/test_white_box_paths.py | tests/test_cfg_cyclomatic_paths.py",
        body))

    doc.build(story)
    print("Generated", OUT)


if __name__ == "__main__":
    build()
