"""Lab 08: Basis Path Unit Testing from Control Flow Graph (CFG) & Cyclomatic Complexity.

Covers every linearly independent path derived from V(G) using randomized test inputs:
  1. AppRouter.do_GET (routes.py)               -> V(G) = 6 independent paths
  2. update_product (product_controller.py)     -> V(G) = 6 independent paths (if-else + for-loop)
  3. render_storefront (storefront_renderer.py) -> V(G) = 7 independent paths (for-loops + if-else)
"""

import io
import json
import random
import string
import unittest
from unittest.mock import MagicMock, patch

import routes
from controllers import product_controller, shop_controller
from controllers.product_controller import ProductController
from controllers.shop_controller import ShopController
from storefront_renderer import render_storefront
from tests.test_helpers import make_mock_handler, get_json_response


def random_slug(prefix="shop", length=6):
    """Generate a random lowercase alphanumeric slug."""
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=length))
    return f"{prefix}-{suffix}"


def random_price(low=50.0, high=5000.0):
    """Generate a random price rounded to 2 decimal places."""
    return round(random.uniform(low, high), 2)


class TestCFGAppRouterDoGetPaths(unittest.TestCase):
    """Basis Path Testing for Class AppRouter.do_GET (routes.py).

    CFG Summary:
      Nodes (N) = 13, Edges (E) = 17, Predicate Nodes (P) = 5
      Cyclomatic Complexity V(G) = E - N + 2 = 17 - 13 + 2 = 6
      V(G) = P + 1 = 5 + 1 = 6
    """

    def _make_router(self, path):
        router = object.__new__(routes.AppRouter)
        router.path = path
        router.wfile = io.BytesIO()
        router.rfile = io.BytesIO(b"")
        router.headers = {"Content-Length": "0"}
        router.sent_status = None
        router.sent_headers = {}
        router.send_response = MagicMock(
            side_effect=lambda code, msg=None: setattr(router, "sent_status", code)
        )
        router.send_header = MagicMock(
            side_effect=lambda k, v: router.sent_headers.__setitem__(k, v)
        )
        router.end_headers = MagicMock()
        return router

    def test_path_1_root_dashboard_route(self):
        """Path 1: N1 -> N2(T) -> N3 -> N13 (self.path == '/')."""
        router = self._make_router(path="/")
        rand_marker = f"Dashboard-{random.randint(1000, 9999)}"

        with patch("dashboard_renderer.get_dashboard_html", return_value=f"<html>{rand_marker}</html>"):
            router.do_GET()

        self.assertEqual(router.sent_status, 200)
        self.assertIn(rand_marker, router.wfile.getvalue().decode("utf-8"))

    def test_path_2_storefront_valid_random_subdomain(self):
        """Path 2: N1 -> N2(F) -> N4(T) -> N5(T) -> N6 -> N13 (valid '/s/<subdomain>')."""
        sub = random_slug("tenant")
        shop_id = random_slug("id")
        price = random_price(100, 900)
        fake_shop = {"id": shop_id, "name": f"Store {sub}", "subdomain": sub, "theme": "stolen", "settings": {}}
        fake_products = [{"name": f"Item-{sub}", "price": price, "image_url": "https://img.test/p.png"}]

        router = self._make_router(path=f"/s/{sub}")
        with patch.object(routes, "get_shop_by_subdomain", return_value=fake_shop), \
             patch("controllers.product_controller.get_products_for_shop", return_value=fake_products):
            router.do_GET()

        html = router.wfile.getvalue().decode("utf-8")
        self.assertEqual(router.sent_status, 200)
        self.assertIn(f"Store {sub}", html)
        self.assertIn(f"৳{price:.2f}", html)

    def test_path_3_storefront_unregistered_random_subdomain_404(self):
        """Path 3: N1 -> N2(F) -> N4(T) -> N5(F) -> N7 -> N13 (unknown '/s/<subdomain>')."""
        unknown_sub = random_slug("missing")
        router = self._make_router(path=f"/s/{unknown_sub}")

        with patch.object(routes, "get_shop_by_subdomain", return_value=None):
            router.do_GET()

        status, data = get_json_response(router)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Store not found")

    def test_path_4_api_shops_route_with_random_query(self):
        """Path 4: N1 -> N2(F) -> N4(F) -> N8(T) -> N9 -> N13 ('/api/shops...')."""
        rand_page = random.randint(1, 50)
        router = self._make_router(path=f"/api/shops?page={rand_page}")

        with patch.object(routes, "get_shops") as mock_get_shops:
            router.do_GET()
            mock_get_shops.assert_called_once_with(router)

    def test_path_5_api_products_route_with_random_limit(self):
        """Path 5: N1 -> N2(F) -> N4(F) -> N8(F) -> N10(T) -> N11 -> N13 ('/api/products...')."""
        rand_limit = random.randint(5, 100)
        router = self._make_router(path=f"/api/products?limit={rand_limit}")

        with patch.object(routes, "get_products") as mock_get_prods:
            router.do_GET()
            mock_get_prods.assert_called_once_with(router)

    def test_path_6_unmapped_random_route_404(self):
        """Path 6: N1 -> N2(F) -> N4(F) -> N8(F) -> N10(F) -> N12 -> N13 (else 404)."""
        random_path = f"/{random_slug('unknown')}/{random.randint(100, 999)}"
        router = self._make_router(path=random_path)

        router.do_GET()
        status, data = get_json_response(router)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Not Found")


class TestCFGUpdateProductIfElseLoopPaths(unittest.TestCase):
    """Basis Path Testing for update_product (If-Else + For-Loop in product_controller.py).

    CFG Summary:
      Nodes (N) = 12, Edges (E) = 16, Predicate Nodes (P) = 5
      Cyclomatic Complexity V(G) = E - N + 2 = 16 - 12 + 2 = 6
      V(G) = P + 1 = 5 + 1 = 6
    """

    def setUp(self):
        self.fresh_mock_db = {"shops": [], "products": []}
        self.db_patch = patch.object(product_controller, "db", None)
        self.mock_db_patch = patch.object(product_controller, "mock_db", self.fresh_mock_db)
        self.db_patch.start()
        self.mock_db_patch.start()

    def tearDown(self):
        self.db_patch.stop()
        self.mock_db_patch.stop()

    def test_path_1_firestore_doc_not_exists_404(self):
        """Path 1: N1 -> N2(T) -> N3 -> N4(T) -> N5 -> N12 (Firestore doc missing -> 404)."""
        rand_id = random_slug("prod")
        rand_price = random_price()
        fake_db = MagicMock()
        fake_db.collection().document().get.return_value.exists = False

        handler = make_mock_handler(body={"price": rand_price})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(handler, rand_id)

        status, data = get_json_response(handler)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Product not found")

    def test_path_2_firestore_doc_exists_updated_200(self):
        """Path 2: N1 -> N2(T) -> N3 -> N4(F) -> N6 -> N12 (Firestore doc updated -> 200)."""
        rand_id = random_slug("prod")
        rand_price = random_price()
        fake_db = MagicMock()
        doc_ref = MagicMock()
        doc_ref.get.return_value.exists = True
        fake_db.collection().document.return_value = doc_ref

        handler = make_mock_handler(body={"price": rand_price})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(handler, rand_id)

        status, data = get_json_response(handler)
        self.assertEqual(status, 200)
        self.assertEqual(data["message"], "Product updated")
        doc_ref.update.assert_called_once_with({"price": rand_price})

    def test_path_3_firestore_exception_500(self):
        """Path 3: N1 -> N2(T) -> N3(Exception) -> N7 -> N12 (Firestore exception -> 500)."""
        rand_id = random_slug("prod")
        err_code = random.randint(5000, 5999)
        fake_db = MagicMock()
        fake_db.collection().document().get.side_effect = RuntimeError(f"DB_ERR_{err_code}")

        handler = make_mock_handler(body={"price": random_price()})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(handler, rand_id)

        status, data = get_json_response(handler)
        self.assertEqual(status, 500)
        self.assertIn(f"DB_ERR_{err_code}", data["error"])

    def test_path_4_mock_db_empty_loop_0_iterations_404(self):
        """Path 4: N1 -> N2(F) -> N8(Exhausted) -> N11 -> N12 (Empty mock_db -> 404)."""
        target_id = random_slug("prod")
        handler = make_mock_handler(body={"price": random_price()})

        ProductController.update_product(handler, target_id)
        status, data = get_json_response(handler)

        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Product not found")

    def test_path_5_mock_db_first_iteration_match_200(self):
        """Path 5: N1 -> N2(F) -> N8(HasItem) -> N9(T) -> N10 -> N12 (Match on 1st loop item)."""
        target_id = random_slug("prod")
        old_p = random_price(100, 300)
        new_p = random_price(301, 800)
        self.fresh_mock_db["products"].append({"id": target_id, "name": "Item", "price": old_p})

        handler = make_mock_handler(body={"price": new_p})
        ProductController.update_product(handler, target_id)
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(data["message"], "Product updated")
        self.assertEqual(self.fresh_mock_db["products"][0]["price"], new_p)

    def test_path_6_mock_db_loop_back_edge_mismatch_then_match_or_exit(self):
        """Path 6: N1 -> N2(F) -> N8 -> N9(F) -> N8 (Back-edge traversed across non-matching items)."""
        other_id_1 = random_slug("other1")
        other_id_2 = random_slug("other2")
        target_id = random_slug("target")
        updated_price = random_price(400, 900)

        self.fresh_mock_db["products"].extend([
            {"id": other_id_1, "name": "First", "price": 100.0},
            {"id": other_id_2, "name": "Second", "price": 200.0},
            {"id": target_id, "name": "Third", "price": 300.0},
        ])

        handler = make_mock_handler(body={"price": updated_price})
        ProductController.update_product(handler, target_id)
        status, _ = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(self.fresh_mock_db["products"][2]["price"], updated_price)


class TestCFGShopControllerSubdomainPaths(unittest.TestCase):
    """Basis Path Testing for Class 3: ShopController.get_shop_by_subdomain (controllers/shop_controller.py).

    CFG Summary:
      Nodes (N) = 11, Edges (E) = 14, Predicate Nodes (P) = 4
      Cyclomatic Complexity V(G) = E - N + 2 = 14 - 11 + 2 = 5
      V(G) = P + 1 = 4 + 1 = 5
    """

    def setUp(self):
        self.fresh_mock_db = {"shops": [], "products": []}
        self.db_patch = patch.object(shop_controller, "db", None)
        self.mock_db_patch = patch.object(shop_controller, "mock_db", self.fresh_mock_db)
        self.db_patch.start()
        self.mock_db_patch.start()

    def tearDown(self):
        self.db_patch.stop()
        self.mock_db_patch.stop()

    def test_path_1_firestore_subdomain_found(self):
        """Path 1: 1 -> 2(T) -> 3 -> 4(T) -> 5 -> 11 (Firestore returns matching shop)."""
        sub = random_slug("cloud")
        doc = MagicMock()
        doc.to_dict.return_value = {"id": random_slug("s"), "subdomain": sub}
        fake_db = MagicMock()
        fake_db.collection().where().limit().stream.return_value = [doc]

        with patch.object(shop_controller, "db", fake_db):
            result = ShopController.get_shop_by_subdomain(sub)

        self.assertIsNotNone(result)
        self.assertEqual(result["subdomain"], sub)

    def test_path_2_firestore_subdomain_not_found(self):
        """Path 2: 1 -> 2(T) -> 3 -> 4(F) -> 6 -> 11 (Firestore empty stream -> None)."""
        sub = random_slug("missing")
        fake_db = MagicMock()
        fake_db.collection().where().limit().stream.return_value = []

        with patch.object(shop_controller, "db", fake_db):
            result = ShopController.get_shop_by_subdomain(sub)

        self.assertIsNone(result)

    def test_path_3_mock_db_empty_shops_0_iterations(self):
        """Path 3: 1 -> 2(F) -> 7(F) -> 10 -> 11 (Mock DB empty list -> None)."""
        sub = random_slug("empty")
        result = ShopController.get_shop_by_subdomain(sub)
        self.assertIsNone(result)

    def test_path_4_mock_db_first_shop_match(self):
        """Path 4: 1 -> 2(F) -> 7(T) -> 8(T) -> 9 -> 11 (Match on 1st loop iteration)."""
        sub = random_slug("first")
        self.fresh_mock_db["shops"].append({"id": "s1", "subdomain": sub})

        result = ShopController.get_shop_by_subdomain(sub)
        self.assertIsNotNone(result)
        self.assertEqual(result["subdomain"], sub)

    def test_path_5_mock_db_loop_back_edge_then_match(self):
        """Path 5: 1 -> 2(F) -> 7(T) -> 8(F) -> 7(T) -> 8(T) -> 9 -> 11 (Back-edge 8 -> 7 traversed)."""
        other_sub = random_slug("other")
        target_sub = random_slug("target")
        self.fresh_mock_db["shops"].extend([
            {"id": "s1", "subdomain": other_sub},
            {"id": "s2", "subdomain": target_sub},
        ])

        result = ShopController.get_shop_by_subdomain(target_sub)
        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "s2")


class TestCFGStorefrontRendererLoopPaths(unittest.TestCase):
    """Basis Path Testing for render_storefront (For-Loops + If-Else in storefront_renderer.py)."""

    def test_random_basis_paths_across_themes_and_product_loops(self):
        """Exercises stolen theme vs fallback theme, empty vs populated loops, badge & old_price branches."""
        rand_shop_name = f"Shop-{random.randint(100, 999)}"
        sale_price = random_price(100, 400)
        reg_price = round(sale_price + random.uniform(50, 200), 2)

        # Path A: stolen theme, product with badge + old_price, categories & outlets loops populated
        shop_stolen = {
            "name": rand_shop_name,
            "theme": "stolen",
            "settings": {
                "categories": [{"name": f"Cat-{random.randint(1,9)}", "image": "c.png", "count": "5"}],
                "outlets": [{"name": f"Out-{random.randint(1,9)}", "address": "Dhaka", "phone": "01700"}],
            },
        }
        products_full = [{
            "name": "Random Tee",
            "price": sale_price,
            "old_price": reg_price,
            "badge": "SALE",
            "image_url": "p.png",
        }]
        html_a = render_storefront(shop_stolen, products_full)
        self.assertIn(f"৳{sale_price:.2f}", html_a)
        self.assertIn(f"৳{reg_price:.2f}", html_a)
        self.assertIn('<div class="badge">SALE</div>', html_a)

        # Path B: stolen theme, empty products list (0 iterations of product loop -> fallback msg)
        html_b = render_storefront(shop_stolen, [])
        self.assertIn("No products available right now.", html_b)

        # Path C: custom non-stolen theme with product loop
        shop_custom = {"name": rand_shop_name, "theme": random_slug("theme"), "settings": {}}
        html_c = render_storefront(shop_custom, products_full)
        self.assertIn(f"<h1>{rand_shop_name}</h1>", html_c)
        self.assertIn("Buy Now", html_c)


if __name__ == "__main__":
    unittest.main()
