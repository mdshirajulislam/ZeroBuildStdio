"""Control Flow Graph (CFG) definitions for White Box Testing of ZeroBuildStdio.

Three classes / six methods are analysed:
  1. ShopController     -> create_shop, get_shop_by_subdomain
  2. ProductController  -> update_product, delete_product
  3. AppRouter          -> do_GET, do_PUT

Each graph is described as plain data so that N, E, P, V(G) and the independent paths
can be machine-verified (see verify_all()) and the figures can be drawn automatically.
Convention (same as the study-buddy reference sheets):
  * single circle  = normal statement block
  * double circle  = predicate (decision) node, incl. `try` nodes with an exception edge
  * a compound condition (a or b or c) is split into one predicate node per operand
"""

from fractions import Fraction

# edge = (from, to, label, curvature)   curvature is only used for drawing
GRAPHS = {}


def _g(key, title, cls, method, source_file, nodes, preds, edges, paths, entry, exit_node, meaning, size):
    GRAPHS[key] = dict(
        key=key, title=title, cls=cls, method=method, source_file=source_file,
        nodes=nodes, preds=set(preds), edges=edges, paths=paths,
        entry=entry, exit=exit_node, meaning=meaning, size=size,
    )


# --------------------------------------------------------------------------------------
# 1. ShopController.create_shop
# --------------------------------------------------------------------------------------
_g(
    "shop_create", "ShopController.create_shop", "ShopController", "create_shop(handler)",
    "controllers/shop_controller.py",
    nodes={
        1: (46, 4), 2: (46, 16), 3: (46, 28), 4: (46, 40), 5: (88, 28),
        6: (46, 53), 7: (46, 65), 8: (28, 80), 9: (8, 94), 10: (68, 80), 11: (46, 106),
    },
    preds=[2, 3, 4, 7, 8],
    edges=[
        (1, 2, "", 0), (2, 3, "F", 0), (2, 5, "T", -0.25), (3, 4, "F", 0), (3, 5, "T", -0.12),
        (4, 5, "T", 0.0), (4, 6, "F", 0), (5, 11, "", -0.30), (6, 7, "", 0),
        (7, 8, "T", 0), (7, 10, "F", 0), (8, 11, "", 0), (8, 9, "exception", 0),
        (9, 11, "", 0.0), (10, 11, "", 0),
    ],
    paths=[
        [1, 2, 5, 11], [1, 2, 3, 5, 11], [1, 2, 3, 4, 5, 11],
        [1, 2, 3, 4, 6, 7, 8, 11], [1, 2, 3, 4, 6, 7, 8, 9, 11], [1, 2, 3, 4, 6, 7, 10, 11],
    ],
    entry=1, exit_node=11,
    meaning={
        1: "def create_shop: body = parse_request_body(handler); read name/email/subdomain/theme",
        2: "if not shop_name",
        3: "or not owner_email",
        4: "or not subdomain",
        5: "send_json_response(400, error); return",
        6: "shop_id = uuid4(); shop_data = {...}",
        7: "if db:",
        8: "try: db...set(shop_data); add_demo_products(); send 201",
        9: "except Exception: send_json_response(500, error)",
        10: "else: mock_db['shops'].append(); add_demo_products(); send 201",
        11: "exit",
    },
    size=(7.0, 8.6),
)

# --------------------------------------------------------------------------------------
# 2. ShopController.get_shop_by_subdomain
# --------------------------------------------------------------------------------------
_g(
    "shop_subdomain", "ShopController.get_shop_by_subdomain", "ShopController", "get_shop_by_subdomain(subdomain)",
    "controllers/shop_controller.py",
    nodes={
        1: (46, 4), 2: (46, 16), 3: (24, 30), 4: (24, 44), 5: (8, 62), 6: (40, 62),
        7: (68, 30), 8: (68, 46), 9: (92, 62), 10: (50, 62), 11: (46, 80),
    },
    preds=[2, 4, 7, 8],
    edges=[
        (1, 2, "", 0), (2, 3, "T", 0), (2, 7, "F", 0), (3, 4, "", 0), (4, 5, "next", 0),
        (4, 6, "done", 0), (5, 11, "", 0.1), (6, 11, "", 0), (7, 8, "next", 0),
        (7, 10, "done", 0.0), (8, 9, "T", 0), (8, 7, "F", 0.9), (9, 11, "", -0.1), (10, 11, "", 0),
    ],
    paths=[
        [1, 2, 3, 4, 5, 11], [1, 2, 3, 4, 6, 11], [1, 2, 7, 10, 11],
        [1, 2, 7, 8, 9, 11], [1, 2, 7, 8, 7, 8, 9, 11],
    ],
    entry=1, exit_node=11,
    meaning={
        1: "def get_shop_by_subdomain(subdomain)",
        2: "if db:",
        3: "query = db.collection('shops').where('subdomain','==',subdomain).limit(1); docs = query.stream()",
        4: "for doc in docs:",
        5: "return doc.to_dict()",
        6: "return None",
        7: "else: for shop in mock_db['shops']:",
        8: "if shop['subdomain'] == subdomain:",
        9: "return shop",
        10: "return None",
        11: "exit",
    },
    size=(7.0, 6.6),
)

# --------------------------------------------------------------------------------------
# 3. ProductController.update_product
# --------------------------------------------------------------------------------------
_g(
    "product_update", "ProductController.update_product", "ProductController", "update_product(handler, product_id)",
    "controllers/product_controller.py",
    nodes={
        1: (40, 4), 2: (40, 16), 3: (22, 30), 4: (22, 44), 5: (6, 62), 6: (30, 62), 7: (46, 44),
        8: (66, 30), 9: (66, 46), 10: (90, 62), 11: (58, 62), 12: (40, 84),
    },
    preds=[2, 3, 4, 8, 9],
    edges=[
        (1, 2, "", 0), (2, 3, "T", 0), (2, 8, "F", 0), (3, 4, "", 0), (3, 7, "exception", 0),
        (4, 5, "T", 0), (4, 6, "F", 0), (5, 12, "", 0.1), (6, 12, "", 0), (7, 12, "", 0.0),
        (8, 9, "next", 0), (8, 11, "done", 0), (9, 10, "T", 0), (9, 8, "F", 0.9),
        (10, 12, "", -0.1), (11, 12, "", 0),
    ],
    paths=[
        [1, 2, 3, 4, 5, 12], [1, 2, 3, 4, 6, 12], [1, 2, 3, 7, 12],
        [1, 2, 8, 11, 12], [1, 2, 8, 9, 10, 12], [1, 2, 8, 9, 8, 9, 10, 12],
    ],
    entry=1, exit_node=12,
    meaning={
        1: "def update_product: body = parse_request_body(handler)",
        2: "if db:",
        3: "try: doc_ref = db.collection('products').document(product_id)",
        4: "if not doc_ref.get().exists:",
        5: "send_json_response(404); return",
        6: "doc_ref.update(body); send_json_response(200)",
        7: "except Exception: send_json_response(500)",
        8: "else: for p in mock_db['products']:",
        9: "if p['id'] == product_id:",
        10: "p.update(body); send_json_response(200); return",
        11: "send_json_response(404, 'Product not found')",
        12: "exit",
    },
    size=(7.0, 7.4),
)

# --------------------------------------------------------------------------------------
# 4. ProductController.delete_product
# --------------------------------------------------------------------------------------
_g(
    "product_delete", "ProductController.delete_product", "ProductController", "delete_product(handler, product_id)",
    "controllers/product_controller.py",
    nodes={1: (40, 4), 2: (40, 16), 3: (22, 32), 4: (6, 50), 5: (62, 32), 6: (40, 66)},
    preds=[2, 3],
    edges=[
        (1, 2, "", 0), (2, 3, "T", 0), (2, 5, "F", 0), (3, 6, "", 0.0), (3, 4, "exception", 0),
        (4, 6, "", 0.0), (5, 6, "", 0),
    ],
    paths=[[1, 2, 3, 6], [1, 2, 3, 4, 6], [1, 2, 5, 6]],
    entry=1, exit_node=6,
    meaning={
        1: "def delete_product(handler, product_id)",
        2: "if db:",
        3: "try: db.collection('products').document(product_id).delete(); send 200",
        4: "except Exception: send_json_response(500)",
        5: "else: mock_db['products'] = [p for p in ... if p['id'] != product_id]; send 200",
        6: "exit",
    },
    size=(6.0, 4.4),
)

# --------------------------------------------------------------------------------------
# 5. AppRouter.do_GET
# --------------------------------------------------------------------------------------
_g(
    "router_get", "AppRouter.do_GET", "AppRouter", "do_GET(self)",
    "routes.py",
    nodes={
        1: (40, 4), 2: (40, 16), 3: (80, 16), 4: (40, 30), 5: (62, 42), 6: (84, 54), 7: (50, 56),
        8: (26, 46), 9: (50, 76), 10: (16, 62), 11: (30, 80), 12: (4, 80), 13: (60, 96),
    },
    preds=[2, 4, 5, 8, 10],
    edges=[
        (1, 2, "", 0), (2, 3, "T", 0), (2, 4, "F", 0), (3, 13, "", -0.45),
        (4, 5, "T", 0), (4, 8, "F", 0), (5, 6, "T", 0), (5, 7, "F", 0),
        (6, 13, "", 0.0), (7, 13, "", 0.0), (8, 9, "T", 0), (8, 10, "F", 0),
        (9, 13, "", 0.0), (10, 11, "T", 0), (10, 12, "F", 0), (11, 13, "", 0.0), (12, 13, "", 0.15),
    ],
    paths=[
        [1, 2, 3, 13], [1, 2, 4, 5, 6, 13], [1, 2, 4, 5, 7, 13],
        [1, 2, 4, 8, 9, 13], [1, 2, 4, 8, 10, 11, 13], [1, 2, 4, 8, 10, 12, 13],
    ],
    entry=1, exit_node=13,
    meaning={
        1: "def do_GET(self)",
        2: "if self.path == '/':",
        3: "html = get_dashboard_html(); send 200 text/html",
        4: "elif self.path.startswith('/s/'):  subdomain = ...; shop = get_shop_by_subdomain(subdomain)",
        5: "if shop:",
        6: "products = get_products_for_shop(...); html = render_storefront(...); send 200",
        7: "else: send_json_response(404, 'Store not found')",
        8: "elif self.path.startswith('/api/shops'):",
        9: "get_shops(self)",
        10: "elif self.path.startswith('/api/products'):",
        11: "get_products(self)",
        12: "else: send_json_response(404, 'Not Found')",
        13: "exit",
    },
    size=(7.0, 8.0),
)

# --------------------------------------------------------------------------------------
# 6. AppRouter.do_PUT
# --------------------------------------------------------------------------------------
_g(
    "router_put", "AppRouter.do_PUT", "AppRouter", "do_PUT(self)",
    "routes.py",
    nodes={1: (40, 4), 2: (40, 16), 3: (14, 30), 4: (50, 32), 5: (34, 50), 6: (68, 50), 7: (40, 68)},
    preds=[2, 4],
    edges=[
        (1, 2, "", 0), (2, 3, "T", 0), (2, 4, "F", 0), (3, 7, "", 0.2), (4, 5, "T", 0),
        (4, 6, "F", 0), (5, 7, "", 0), (6, 7, "", 0),
    ],
    paths=[[1, 2, 3, 7], [1, 2, 4, 5, 7], [1, 2, 4, 6, 7]],
    entry=1, exit_node=7,
    meaning={
        1: "def do_PUT(self)",
        2: "if self.path.startswith('/api/shops/'):",
        3: "shop_id = ...; update_shop(self, shop_id)",
        4: "elif self.path.startswith('/api/products/'):",
        5: "product_id = ...; update_product(self, product_id)",
        6: "else: send_json_response(404, 'Not Found')",
        7: "exit",
    },
    size=(6.0, 4.8),
)

ORDER = [
    ("ShopController", ["shop_create", "shop_subdomain"]),
    ("ProductController", ["product_update", "product_delete"]),
    ("AppRouter", ["router_get", "router_put"]),
]


# --------------------------------------------------------------------------------------
# Verification helpers
# --------------------------------------------------------------------------------------
def metrics(g):
    n = len(g["nodes"])
    e = len(g["edges"])
    out_deg = {}
    for u, v, *_ in g["edges"]:
        out_deg[u] = out_deg.get(u, 0) + 1
    p_auto = {u for u, d in out_deg.items() if d >= 2}
    return dict(N=n, E=e, P=len(g["preds"]), P_auto=len(p_auto), V_edge=e - n + 2, V_pred=len(g["preds"]) + 1,
                preds_match=(p_auto == g["preds"]))


def _rank(vectors):
    rows = [[Fraction(x) for x in r] for r in vectors]
    rank, col = 0, 0
    ncols = len(rows[0]) if rows else 0
    while rank < len(rows) and col < ncols:
        piv = next((i for i in range(rank, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            col += 1
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        rows[rank] = [x / rows[rank][col] for x in rows[rank]]
        for i in range(len(rows)):
            if i != rank and rows[i][col] != 0:
                f = rows[i][col]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[rank])]
        rank += 1
        col += 1
    return rank


def verify(g):
    m = metrics(g)
    edge_list = [(u, v) for u, v, *_ in g["edges"]]
    assert len(set(edge_list)) == len(edge_list), "duplicate edge"
    assert m["V_edge"] == m["V_pred"], f"{g['key']}: V mismatch {m}"
    assert m["preds_match"], f"{g['key']}: predicate nodes differ from out-degree>=2 nodes"
    vectors = []
    for p in g["paths"]:
        assert p[0] == g["entry"] and p[-1] == g["exit"], f"{g['key']}: bad endpoints {p}"
        vec = [0] * len(edge_list)
        for a, b in zip(p, p[1:]):
            assert (a, b) in edge_list, f"{g['key']}: edge {(a, b)} not in graph"
            vec[edge_list.index((a, b))] += 1
        vectors.append(vec)
    assert len(g["paths"]) == m["V_edge"], f"{g['key']}: need {m['V_edge']} paths"
    assert _rank(vectors) == m["V_edge"], f"{g['key']}: paths are not linearly independent"
    covered = {(a, b) for p in g["paths"] for a, b in zip(p, p[1:])}
    assert covered == set(edge_list), f"{g['key']}: edges not covered {set(edge_list) - covered}"
    return m


def verify_all():
    return {k: verify(g) for k, g in GRAPHS.items()}


if __name__ == "__main__":
    for k, m in verify_all().items():
        print(k, m)
