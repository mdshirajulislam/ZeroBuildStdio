"""White Box (CFG / Cyclomatic Complexity / Independent Path) tests for three project classes.

One test per independent path.  The path ids (P1..Pn), node numbers and test-case ids
(TC1..TCn) match the figures and tables in docs/White_Box_Testing_CFG_Report.pdf.

  ShopController.create_shop             V(G) = 6   (6 paths)
  ShopController.get_shop_by_subdomain   V(G) = 5   (5 paths)
  ProductController.update_product       V(G) = 6   (6 paths)
  ProductController.delete_product       V(G) = 3   (3 paths)
  AppRouter.do_GET                       V(G) = 6   (6 paths)
  AppRouter.do_PUT                       V(G) = 3   (3 paths)
"""

import io
import json
import unittest
from unittest.mock import MagicMock, patch

import routes
from controllers import product_controller, shop_controller
from controllers.product_controller import ProductController
from controllers.shop_controller import ShopController
from tests.test_helpers import make_mock_handler, get_json_response


class _DbIsolation(unittest.TestCase):
    """Run each test against a private in-memory mock_db with Firestore disabled."""

    def setUp(self):
        self.mock_db = {"shops": [], "products": []}
        self._patches = [
            patch.object(shop_controller, "db", None),
            patch.object(shop_controller, "mock_db", self.mock_db),
            patch.object(product_controller, "db", None),
            patch.object(product_controller, "mock_db", self.mock_db),
        ]
        for p in self._patches:
            p.start()

    def tearDown(self):
        for p in self._patches:
            p.stop()


# ======================================================================================
# CLASS 1 - ShopController.create_shop   (N=11, E=15, P=5, V=6)
# ======================================================================================
class TestShopControllerCreateShop(_DbIsolation):

    def test_tc1_p1_missing_name(self):
        """P1: 1-2-5-11"""
        h = make_mock_handler(body={"email": "owner@zerobuild.com", "subdomain": "alpha"})
        ShopController.create_shop(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], "Shop name, email, and subdomain are required")
        self.assertEqual(self.mock_db["shops"], [])

    def test_tc2_p2_missing_email(self):
        """P2: 1-2-3-5-11"""
        h = make_mock_handler(body={"name": "Alpha Store", "subdomain": "alpha"})
        ShopController.create_shop(h)
        status, _ = get_json_response(h)
        self.assertEqual(status, 400)
        self.assertEqual(self.mock_db["shops"], [])

    def test_tc3_p3_missing_subdomain(self):
        """P3: 1-2-3-4-5-11"""
        h = make_mock_handler(body={"name": "Alpha Store", "email": "owner@zerobuild.com"})
        ShopController.create_shop(h)
        status, _ = get_json_response(h)
        self.assertEqual(status, 400)
        self.assertEqual(self.mock_db["shops"], [])

    def test_tc4_p4_firestore_success(self):
        """P4: 1-2-3-4-6-7-8-11"""
        fake_db = MagicMock()
        h = make_mock_handler(body={"name": "Alpha Store", "email": "owner@zerobuild.com", "subdomain": "alpha"})
        with patch.object(shop_controller, "db", fake_db), \
                patch.object(shop_controller, "add_demo_products") as seed:
            ShopController.create_shop(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 201)
        self.assertEqual(data["message"], "Shop created successfully")
        fake_db.collection.assert_called_with("shops")
        seed.assert_called_once_with(data["shop"]["id"])

    def test_tc5_p5_firestore_exception(self):
        """P5: 1-2-3-4-6-7-8-9-11"""
        fake_db = MagicMock()
        fake_db.collection().document().set.side_effect = RuntimeError("Firestore unavailable")
        h = make_mock_handler(body={"name": "Alpha Store", "email": "owner@zerobuild.com", "subdomain": "alpha"})
        with patch.object(shop_controller, "db", fake_db):
            ShopController.create_shop(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 500)
        self.assertEqual(data["error"], "Firestore unavailable")

    def test_tc6_p6_mock_db_success(self):
        """P6: 1-2-3-4-6-7-10-11"""
        h = make_mock_handler(body={"name": "Alpha Store", "email": "owner@zerobuild.com", "subdomain": "alpha"})
        ShopController.create_shop(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 201)
        self.assertEqual(data["message"], "Mock Shop created.")
        self.assertEqual(len(self.mock_db["shops"]), 1)
        self.assertEqual(len(self.mock_db["products"]), 4)  # demo products seeded


# ======================================================================================
# CLASS 1 - ShopController.get_shop_by_subdomain   (N=11, E=14, P=4, V=5)
# ======================================================================================
class TestShopControllerGetShopBySubdomain(_DbIsolation):

    @staticmethod
    def _fake_firestore(docs):
        fake_db = MagicMock()
        fake_db.collection().where().limit().stream.return_value = docs
        return fake_db

    def test_tc1_p1_firestore_found(self):
        """P1: 1-2-3-4-5-11"""
        doc = MagicMock()
        doc.to_dict.return_value = {"id": "s-1", "subdomain": "alpha"}
        with patch.object(shop_controller, "db", self._fake_firestore([doc])):
            result = ShopController.get_shop_by_subdomain("alpha")
        self.assertEqual(result, {"id": "s-1", "subdomain": "alpha"})

    def test_tc2_p2_firestore_not_found(self):
        """P2: 1-2-3-4-6-11"""
        with patch.object(shop_controller, "db", self._fake_firestore([])):
            self.assertIsNone(ShopController.get_shop_by_subdomain("ghost"))

    def test_tc3_p3_mock_db_empty(self):
        """P3: 1-2-7-10-11"""
        self.assertIsNone(ShopController.get_shop_by_subdomain("alpha"))

    def test_tc4_p4_mock_db_first_shop_matches(self):
        """P4: 1-2-7-8-9-11"""
        self.mock_db["shops"].append({"id": "s-1", "subdomain": "alpha"})
        self.assertEqual(ShopController.get_shop_by_subdomain("alpha")["id"], "s-1")

    def test_tc5_p5_mock_db_match_after_loop_back_edge(self):
        """P5: 1-2-7-8-7-8-9-11  (loop back-edge 8->7 taken once)"""
        self.mock_db["shops"].extend([
            {"id": "s-1", "subdomain": "alpha"},
            {"id": "s-2", "subdomain": "beta"},
        ])
        self.assertEqual(ShopController.get_shop_by_subdomain("beta")["id"], "s-2")


# ======================================================================================
# CLASS 2 - ProductController.update_product   (N=12, E=16, P=5, V=6)
# ======================================================================================
class TestProductControllerUpdateProduct(_DbIsolation):

    def test_tc1_p1_firestore_product_missing(self):
        """P1: 1-2-3-4-5-12"""
        fake_db = MagicMock()
        fake_db.collection().document().get.return_value.exists = False
        h = make_mock_handler(body={"price": 499})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["error"]), (404, "Product not found"))

    def test_tc2_p2_firestore_update_ok(self):
        """P2: 1-2-3-4-6-12"""
        fake_db = MagicMock()
        doc_ref = MagicMock()
        doc_ref.get.return_value.exists = True
        fake_db.collection().document.return_value = doc_ref
        h = make_mock_handler(body={"price": 499})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["message"]), (200, "Product updated"))
        doc_ref.update.assert_called_once_with({"price": 499})

    def test_tc3_p3_firestore_exception(self):
        """P3: 1-2-3-7-12"""
        fake_db = MagicMock()
        fake_db.collection().document().get.side_effect = RuntimeError("permission denied")
        h = make_mock_handler(body={"price": 499})
        with patch.object(product_controller, "db", fake_db):
            ProductController.update_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["error"]), (500, "permission denied"))

    def test_tc4_p4_mock_db_empty(self):
        """P4: 1-2-8-11-12"""
        h = make_mock_handler(body={"price": 499})
        ProductController.update_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["error"]), (404, "Product not found"))

    def test_tc5_p5_mock_db_first_product_matches(self):
        """P5: 1-2-8-9-10-12"""
        self.mock_db["products"].append({"id": "p-1", "price": 380})
        h = make_mock_handler(body={"price": 499})
        ProductController.update_product(h, "p-1")
        status, _ = get_json_response(h)
        self.assertEqual(status, 200)
        self.assertEqual(self.mock_db["products"][0]["price"], 499)

    def test_tc6_p6_mock_db_match_after_loop_back_edge(self):
        """P6: 1-2-8-9-8-9-10-12  (loop back-edge 9->8 taken once)"""
        self.mock_db["products"].extend([{"id": "p-1", "price": 100}, {"id": "p-2", "price": 200}])
        h = make_mock_handler(body={"price": 250})
        ProductController.update_product(h, "p-2")
        status, _ = get_json_response(h)
        self.assertEqual(status, 200)
        self.assertEqual([p["price"] for p in self.mock_db["products"]], [100, 250])


# ======================================================================================
# CLASS 2 - ProductController.delete_product   (N=6, E=7, P=2, V=3)
# ======================================================================================
class TestProductControllerDeleteProduct(_DbIsolation):

    def test_tc1_p1_firestore_delete_ok(self):
        """P1: 1-2-3-6"""
        fake_db = MagicMock()
        h = make_mock_handler()
        with patch.object(product_controller, "db", fake_db):
            ProductController.delete_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["message"]), (200, "Product deleted"))
        fake_db.collection().document.assert_called_with("p-1")

    def test_tc2_p2_firestore_exception(self):
        """P2: 1-2-3-4-6"""
        fake_db = MagicMock()
        fake_db.collection().document().delete.side_effect = RuntimeError("delete failed")
        h = make_mock_handler()
        with patch.object(product_controller, "db", fake_db):
            ProductController.delete_product(h, "p-1")
        status, data = get_json_response(h)
        self.assertEqual((status, data["error"]), (500, "delete failed"))

    def test_tc3_p3_mock_db_delete(self):
        """P3: 1-2-5-6"""
        self.mock_db["products"].extend([{"id": "p-1"}, {"id": "p-2"}])
        h = make_mock_handler()
        ProductController.delete_product(h, "p-1")
        status, _ = get_json_response(h)
        self.assertEqual(status, 200)
        self.assertEqual(self.mock_db["products"], [{"id": "p-2"}])


# ======================================================================================
# CLASS 3 - AppRouter.do_GET   (N=13, E=17, P=5, V=6)   and   do_PUT  (N=7, E=8, P=2, V=3)
# ======================================================================================
def make_router(path):
    router = object.__new__(routes.AppRouter)
    router.path = path
    router.wfile = io.BytesIO()
    router.rfile = io.BytesIO(b"")
    router.headers = {"Content-Length": "0"}
    router.sent_status = None
    router.sent_headers = {}
    router.send_response = MagicMock(side_effect=lambda code, msg=None: setattr(router, "sent_status", code))
    router.send_header = MagicMock(side_effect=lambda k, v: router.sent_headers.__setitem__(k, v))
    router.end_headers = MagicMock()
    return router


class TestAppRouterDoGet(unittest.TestCase):

    def test_tc1_p1_root_dashboard(self):
        """P1: 1-2-3-13"""
        r = make_router("/")
        with patch("dashboard_renderer.get_dashboard_html", return_value="<html>Admin</html>"):
            r.do_GET()
        self.assertEqual(r.sent_status, 200)
        self.assertEqual(r.wfile.getvalue(), b"<html>Admin</html>")

    def test_tc2_p2_storefront_found(self):
        """P2: 1-2-4-5-6-13"""
        r = make_router("/s/alpha")
        shop = {"id": "s-1", "name": "Alpha Store", "subdomain": "alpha"}
        with patch.object(routes, "get_shop_by_subdomain", return_value=shop), \
                patch("controllers.product_controller.get_products_for_shop", return_value=[]) as prods, \
                patch.object(routes, "render_storefront", return_value="<html>Alpha</html>"):
            r.do_GET()
        prods.assert_called_once_with("s-1")
        self.assertEqual(r.sent_status, 200)
        self.assertEqual(r.wfile.getvalue(), b"<html>Alpha</html>")

    def test_tc3_p3_storefront_not_found(self):
        """P3: 1-2-4-5-7-13"""
        r = make_router("/s/ghost")
        with patch.object(routes, "get_shop_by_subdomain", return_value=None):
            r.do_GET()
        status, data = get_json_response(r)
        self.assertEqual((status, data["error"]), (404, "Store not found"))

    def test_tc4_p4_api_shops(self):
        """P4: 1-2-4-8-9-13"""
        r = make_router("/api/shops")
        with patch.object(routes, "get_shops") as handler:
            r.do_GET()
        handler.assert_called_once_with(r)

    def test_tc5_p5_api_products(self):
        """P5: 1-2-4-8-10-11-13"""
        r = make_router("/api/products")
        with patch.object(routes, "get_products") as handler:
            r.do_GET()
        handler.assert_called_once_with(r)

    def test_tc6_p6_unknown_route(self):
        """P6: 1-2-4-8-10-12-13"""
        r = make_router("/unknown")
        r.do_GET()
        status, data = get_json_response(r)
        self.assertEqual((status, data["error"]), (404, "Not Found"))


class TestAppRouterDoPut(unittest.TestCase):

    def test_tc1_p1_update_shop_route(self):
        """P1: 1-2-3-7"""
        r = make_router("/api/shops/shop-42")
        with patch.object(routes, "update_shop") as handler:
            r.do_PUT()
        handler.assert_called_once_with(r, "shop-42")

    def test_tc2_p2_update_product_route(self):
        """P2: 1-2-4-5-7"""
        r = make_router("/api/products/prod-9")
        with patch("controllers.product_controller.update_product") as handler:
            r.do_PUT()
        handler.assert_called_once_with(r, "prod-9")

    def test_tc3_p3_unknown_route(self):
        """P3: 1-2-4-6-7"""
        r = make_router("/api/orders/1")
        r.do_PUT()
        status, data = get_json_response(r)
        self.assertEqual((status, data["error"]), (404, "Not Found"))


if __name__ == "__main__":
    unittest.main()
