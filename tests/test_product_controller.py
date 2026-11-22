"""Unit tests for Feature 2: Product Catalog & Dual Pricing CRUD (controllers/product_controller.py)."""

import unittest
from unittest.mock import MagicMock, patch

from controllers import product_controller
from tests.test_helpers import make_mock_handler, get_json_response


class TestProductController(unittest.TestCase):
    """Covers create_product, get_products, get_products_for_shop, add_demo_products, update_product, delete_product."""

    def setUp(self):
        """Isolate each test with clean mock_db and disabled live Firestore."""
        self.fresh_mock_db = {"shops": [], "products": []}
        self.db_patch = patch.object(product_controller, "db", None)
        self.mock_db_patch = patch.object(product_controller, "mock_db", self.fresh_mock_db)
        self.db_patch.start()
        self.mock_db_patch.start()

    def tearDown(self):
        self.db_patch.stop()
        self.mock_db_patch.stop()

    # ------------------------------------------------------------------
    # create_product
    # ------------------------------------------------------------------
    def test_create_product_success_with_dual_pricing(self):
        """Creates product with regular + promotional price and full metadata."""
        payload = {
            "shop_id": "shop-1",
            "name": "Graphic Tee",
            "price": 380.0,
            "old_price": 450.0,
            "image_url": "data:image/png;base64,abc123",
            "badge": "sale",
            "brand": "ZeroBuild",
            "category": "T-Shirts",
        }
        handler = make_mock_handler(body=payload, path="/api/products")

        product_controller.create_product(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        product = data["product"]
        self.assertEqual(product["shop_id"], "shop-1")
        self.assertEqual(product["name"], "Graphic Tee")
        self.assertEqual(product["price"], 380.0)
        self.assertEqual(product["old_price"], 450.0)
        self.assertEqual(product["badge"], "sale")
        self.assertEqual(product["brand"], "ZeroBuild")
        self.assertEqual(product["category"], "T-Shirts")
        self.assertTrue(product["id"])
        self.assertEqual(len(self.fresh_mock_db["products"]), 1)

    def test_create_product_applies_default_optional_fields(self):
        """Optional fields fall back to sensible defaults when omitted."""
        handler = make_mock_handler(
            body={"shop_id": "shop-1", "name": "Basic Cap", "price": 250}
        )

        product_controller.create_product(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        product = data["product"]
        self.assertIsNone(product["old_price"])
        self.assertEqual(product["badge"], "")
        self.assertEqual(product["brand"], "")
        self.assertEqual(product["category"], "")
        self.assertTrue(product["image_url"].startswith("https://"))

    def test_create_product_allows_zero_price(self):
        """Edge case: price=0 (free promotional item) is accepted since price is not None."""
        handler = make_mock_handler(
            body={"shop_id": "shop-1", "name": "Free Sticker Pack", "price": 0}
        )

        product_controller.create_product(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        self.assertEqual(data["product"]["price"], 0)

    def test_create_product_missing_required_fields_returns_400(self):
        """Missing shop_id, name, or price must return HTTP 400."""
        cases = [
            ("empty", {}),
            ("missing shop_id", {"name": "Tee", "price": 100}),
            ("missing name", {"shop_id": "s1", "price": 100}),
            ("missing price", {"shop_id": "s1", "name": "Tee"}),
        ]

        for label, payload in cases:
            with self.subTest(case=label):
                handler = make_mock_handler(body=payload)
                product_controller.create_product(handler)
                status, data = get_json_response(handler)

                self.assertEqual(status, 400)
                self.assertIn("error", data)
                self.assertEqual(len(self.fresh_mock_db["products"]), 0)

    def test_create_product_firestore_success_and_error(self):
        """Firestore create writes document (201) and handles exceptions (500)."""
        fake_firestore = MagicMock()
        handler = make_mock_handler(
            body={"shop_id": "s1", "name": "Cloud Tee", "price": 500}
        )

        with patch.object(product_controller, "db", fake_firestore):
            product_controller.create_product(handler)
            status, data = get_json_response(handler)
            self.assertEqual(status, 201)
            self.assertEqual(data["message"], "Product added")
            fake_firestore.collection.assert_called_with("products")

        fake_firestore.collection().document().set.side_effect = Exception("Write failed")
        err_handler = make_mock_handler(
            body={"shop_id": "s1", "name": "Fail Tee", "price": 500}
        )
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.create_product(err_handler)
            status, data = get_json_response(err_handler)
            self.assertEqual(status, 500)
            self.assertIn("Write failed", data["error"])

    # ------------------------------------------------------------------
    # get_products & get_products_for_shop
    # ------------------------------------------------------------------
    def test_get_products_mock_db(self):
        """Returns all products in mock_db with HTTP 200."""
        self.fresh_mock_db["products"].append(
            {"id": "p1", "shop_id": "s1", "name": "Hoodie", "price": 990}
        )
        handler = make_mock_handler(path="/api/products")

        product_controller.get_products(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(len(data["products"]), 1)
        self.assertEqual(data["products"][0]["name"], "Hoodie")

    def test_get_products_firestore_success_and_error(self):
        """Streams Firestore products (200) and handles read errors (500)."""
        doc = MagicMock()
        doc.to_dict.return_value = {"id": "p1", "name": "Jeans", "price": 1200}
        fake_firestore = MagicMock()
        fake_firestore.collection().stream.return_value = [doc]

        handler = make_mock_handler()
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.get_products(handler)
            status, data = get_json_response(handler)
            self.assertEqual(status, 200)
            self.assertEqual(data["products"], [{"id": "p1", "name": "Jeans", "price": 1200}])

        fake_firestore.collection().stream.side_effect = Exception("Network error")
        err_handler = make_mock_handler()
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.get_products(err_handler)
            status, _ = get_json_response(err_handler)
            self.assertEqual(status, 500)

    def test_get_products_for_shop_enforces_tenant_isolation(self):
        """Products belonging to shop-B must never leak into shop-A's catalog."""
        self.fresh_mock_db["products"].extend(
            [
                {"id": "p1", "shop_id": "shop-A", "name": "A-Shirt", "price": 300},
                {"id": "p2", "shop_id": "shop-B", "name": "B-Shirt", "price": 400},
                {"id": "p3", "shop_id": "shop-A", "name": "A-Cap", "price": 200},
            ]
        )

        shop_a_products = product_controller.get_products_for_shop("shop-A")
        shop_c_products = product_controller.get_products_for_shop("shop-C")

        self.assertEqual(len(shop_a_products), 2)
        self.assertTrue(all(p["shop_id"] == "shop-A" for p in shop_a_products))
        self.assertEqual(shop_c_products, [])

    def test_get_products_for_shop_firestore(self):
        """Firestore query filters products strictly by shop_id."""
        doc = MagicMock()
        doc.to_dict.return_value = {"id": "p9", "shop_id": "shop-X", "name": "Jacket"}
        fake_firestore = MagicMock()
        fake_firestore.collection().where().stream.return_value = [doc]

        with patch.object(product_controller, "db", fake_firestore):
            result = product_controller.get_products_for_shop("shop-X")
            self.assertEqual(result, [{"id": "p9", "shop_id": "shop-X", "name": "Jacket"}])
            fake_firestore.collection().where.assert_called_with("shop_id", "==", "shop-X")

    # ------------------------------------------------------------------
    # add_demo_products
    # ------------------------------------------------------------------
    def test_add_demo_products_seeds_four_dual_priced_items(self):
        """Seeds 4 demo products with unique IDs and promotional dual pricing."""
        product_controller.add_demo_products("shop-demo")

        products = self.fresh_mock_db["products"]
        self.assertEqual(len(products), 4)
        ids = {p["id"] for p in products}
        self.assertEqual(len(ids), 4)
        for p in products:
            self.assertEqual(p["shop_id"], "shop-demo")
            self.assertEqual(p["price"], 380.00)
            self.assertEqual(p["old_price"], 450.00)
            self.assertEqual(p["badge"], "stolen")

    # ------------------------------------------------------------------
    # update_product
    # ------------------------------------------------------------------
    def test_update_product_success_and_not_found_mock_db(self):
        """Updates existing product fields (200) and returns 404 for unknown ID."""
        self.fresh_mock_db["products"].append(
            {"id": "prod-1", "shop_id": "s1", "name": "Old Tee", "price": 400}
        )

        handler = make_mock_handler(body={"name": "New Tee", "price": 350})
        product_controller.update_product(handler, "prod-1")
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(data["message"], "Product updated")
        self.assertEqual(self.fresh_mock_db["products"][0]["name"], "New Tee")
        self.assertEqual(self.fresh_mock_db["products"][0]["price"], 350)

        handler_404 = make_mock_handler(body={"price": 100})
        product_controller.update_product(handler_404, "unknown-id")
        status_404, data_404 = get_json_response(handler_404)
        self.assertEqual(status_404, 404)
        self.assertEqual(data_404["error"], "Product not found")

    def test_update_product_firestore_success_not_found_and_error(self):
        """Firestore update handles 200, 404, and 500 properly."""
        fake_firestore = MagicMock()
        doc_ref = MagicMock()
        doc_ref.get.return_value.exists = True
        fake_firestore.collection().document.return_value = doc_ref

        handler = make_mock_handler(body={"price": 299})
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.update_product(handler, "p1")
            status, _ = get_json_response(handler)
            self.assertEqual(status, 200)
            doc_ref.update.assert_called_once_with({"price": 299})

        doc_ref.get.return_value.exists = False
        handler_404 = make_mock_handler(body={"price": 299})
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.update_product(handler_404, "missing")
            status, _ = get_json_response(handler_404)
            self.assertEqual(status, 404)

        doc_ref.get.side_effect = Exception("Permission denied")
        handler_500 = make_mock_handler(body={"price": 299})
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.update_product(handler_500, "p1")
            status, _ = get_json_response(handler_500)
            self.assertEqual(status, 500)

    # ------------------------------------------------------------------
    # delete_product
    # ------------------------------------------------------------------
    def test_delete_product_success_mock_db(self):
        """Deletes only the targeted product and preserves other catalog items."""
        self.fresh_mock_db["products"].extend(
            [
                {"id": "p1", "shop_id": "s1", "name": "Keep Me", "price": 100},
                {"id": "p2", "shop_id": "s1", "name": "Delete Me", "price": 200},
            ]
        )

        handler = make_mock_handler(path="/api/products/p2")
        product_controller.delete_product(handler, "p2")
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(data["message"], "Product deleted")
        self.assertEqual(len(self.fresh_mock_db["products"]), 1)
        self.assertEqual(self.fresh_mock_db["products"][0]["id"], "p1")

    def test_delete_product_firestore_success_and_error(self):
        """Firestore delete removes document (200) and returns 500 on error."""
        fake_firestore = MagicMock()
        handler = make_mock_handler()

        with patch.object(product_controller, "db", fake_firestore):
            product_controller.delete_product(handler, "p1")
            status, data = get_json_response(handler)
            self.assertEqual(status, 200)
            self.assertEqual(data["message"], "Product deleted")
            fake_firestore.collection().document("p1").delete.assert_called_once()

        fake_firestore.collection().document().delete.side_effect = Exception("Delete failed")
        err_handler = make_mock_handler()
        with patch.object(product_controller, "db", fake_firestore):
            product_controller.delete_product(err_handler, "p1")
            status, _ = get_json_response(err_handler)
            self.assertEqual(status, 500)


if __name__ == "__main__":
    unittest.main()
