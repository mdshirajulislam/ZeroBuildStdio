"""Unit tests for Feature 1: Multi-Tenant Shop Management (controllers/shop_controller.py)."""

import unittest
from unittest.mock import MagicMock, patch

from controllers import shop_controller, product_controller
from tests.test_helpers import make_mock_handler, get_json_response


class TestShopController(unittest.TestCase):
    """Covers create_shop, get_shops, update_shop, and get_shop_by_subdomain."""

    def setUp(self):
        """Isolate each test with fresh in-memory storage and disabled live Firestore."""
        self.fresh_mock_db = {"shops": [], "products": []}

        self.shop_db_patch = patch.object(shop_controller, "db", None)
        self.shop_mock_patch = patch.object(shop_controller, "mock_db", self.fresh_mock_db)
        self.prod_db_patch = patch.object(product_controller, "db", None)
        self.prod_mock_patch = patch.object(product_controller, "mock_db", self.fresh_mock_db)

        self.shop_db_patch.start()
        self.shop_mock_patch.start()
        self.prod_db_patch.start()
        self.prod_mock_patch.start()

    def tearDown(self):
        self.shop_db_patch.stop()
        self.shop_mock_patch.stop()
        self.prod_db_patch.stop()
        self.prod_mock_patch.stop()

    # ------------------------------------------------------------------
    # create_shop
    # ------------------------------------------------------------------
    def test_create_shop_success_mock_db(self):
        """Valid shop payload creates shop with default settings and 4 demo products."""
        payload = {
            "name": "Urban Wear",
            "email": "owner@urbanwear.com",
            "subdomain": "urbanwear",
        }
        handler = make_mock_handler(body=payload, path="/api/shops")

        shop_controller.create_shop(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        self.assertIn("shop", data)
        shop = data["shop"]
        self.assertEqual(shop["name"], "Urban Wear")
        self.assertEqual(shop["email"], "owner@urbanwear.com")
        self.assertEqual(shop["subdomain"], "urbanwear")
        self.assertEqual(shop["theme"], "stolen")
        self.assertEqual(shop["status"], "active")
        self.assertEqual(shop["settings"]["hero_title"], "Welcome to Urban Wear")
        self.assertEqual(shop["settings"]["primary_color"], "#ffe000")
        self.assertEqual(len(shop["settings"]["categories"]), 3)
        self.assertEqual(len(shop["settings"]["outlets"]), 2)

        # Persisted in mock_db and seeded with 4 demo products
        self.assertEqual(len(self.fresh_mock_db["shops"]), 1)
        seeded_products = [
            p for p in self.fresh_mock_db["products"] if p["shop_id"] == shop["id"]
        ]
        self.assertEqual(len(seeded_products), 4)

    def test_create_shop_preserves_custom_theme(self):
        """Custom theme passed in payload overrides the default 'stolen' theme."""
        handler = make_mock_handler(
            body={
                "name": "Minimalist Store",
                "email": "hi@minimal.io",
                "subdomain": "minimal",
                "theme": "modern-light",
            }
        )

        shop_controller.create_shop(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        self.assertEqual(data["shop"]["theme"], "modern-light")

    def test_create_shop_missing_required_fields_returns_400(self):
        """Missing name, email, or subdomain must return HTTP 400 and not persist."""
        invalid_payloads = [
            ("empty body", {}),
            ("missing name", {"email": "a@b.com", "subdomain": "shop1"}),
            ("missing email", {"name": "Shop1", "subdomain": "shop1"}),
            ("missing subdomain", {"name": "Shop1", "email": "a@b.com"}),
        ]

        for label, payload in invalid_payloads:
            with self.subTest(case=label):
                handler = make_mock_handler(body=payload)
                shop_controller.create_shop(handler)
                status, data = get_json_response(handler)

                self.assertEqual(status, 400)
                self.assertIn("error", data)
                self.assertEqual(len(self.fresh_mock_db["shops"]), 0)

    def test_create_shop_firestore_success(self):
        """Firestore mode writes shop document, seeds demo products, and returns 201."""
        fake_firestore = MagicMock()
        handler = make_mock_handler(
            body={"name": "Cloud Shop", "email": "c@shop.com", "subdomain": "cloudshop"}
        )

        with patch.object(shop_controller, "db", fake_firestore), patch.object(
            shop_controller, "add_demo_products"
        ) as mock_seed:
            shop_controller.create_shop(handler)
            status, data = get_json_response(handler)

            self.assertEqual(status, 201)
            self.assertEqual(data["message"], "Shop created successfully")
            fake_firestore.collection.assert_called_with("shops")
            fake_firestore.collection().document().set.assert_called_once()
            mock_seed.assert_called_once_with(data["shop"]["id"])

    def test_create_shop_firestore_exception_returns_500(self):
        """Firestore write errors are caught and returned as HTTP 500."""
        fake_firestore = MagicMock()
        fake_firestore.collection().document().set.side_effect = RuntimeError("Firestore down")
        handler = make_mock_handler(
            body={"name": "Fail Shop", "email": "f@shop.com", "subdomain": "failshop"}
        )

        with patch.object(shop_controller, "db", fake_firestore):
            shop_controller.create_shop(handler)
            status, data = get_json_response(handler)

            self.assertEqual(status, 500)
            self.assertIn("Firestore down", data["error"])

    # ------------------------------------------------------------------
    # get_shops
    # ------------------------------------------------------------------
    def test_get_shops_mock_db(self):
        """Returns all shops stored in mock_db with HTTP 200."""
        self.fresh_mock_db["shops"].append({"id": "s1", "name": "Alpha", "subdomain": "alpha"})
        handler = make_mock_handler(path="/api/shops")

        shop_controller.get_shops(handler)
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(len(data["shops"]), 1)
        self.assertEqual(data["shops"][0]["subdomain"], "alpha")

    def test_get_shops_firestore_success_and_error(self):
        """Streams Firestore shop documents on success and returns 500 on error."""
        doc = MagicMock()
        doc.to_dict.return_value = {"id": "s2", "name": "Beta", "subdomain": "beta"}
        fake_firestore = MagicMock()
        fake_firestore.collection().stream.return_value = [doc]

        handler = make_mock_handler(path="/api/shops")
        with patch.object(shop_controller, "db", fake_firestore):
            shop_controller.get_shops(handler)
            status, data = get_json_response(handler)

            self.assertEqual(status, 200)
            self.assertEqual(data["shops"], [{"id": "s2", "name": "Beta", "subdomain": "beta"}])

        fake_firestore.collection().stream.side_effect = Exception("Read timeout")
        err_handler = make_mock_handler(path="/api/shops")
        with patch.object(shop_controller, "db", fake_firestore):
            shop_controller.get_shops(err_handler)
            status, data = get_json_response(err_handler)

            self.assertEqual(status, 500)
            self.assertIn("Read timeout", data["error"])

    # ------------------------------------------------------------------
    # update_shop
    # ------------------------------------------------------------------
    def test_update_shop_success_mock_db(self):
        """Updates an existing shop's attributes and returns HTTP 200."""
        self.fresh_mock_db["shops"].append(
            {"id": "shop-101", "name": "Old Name", "subdomain": "old", "theme": "stolen"}
        )
        handler = make_mock_handler(
            body={"name": "New Name", "theme": "dark"}, path="/api/shops/shop-101"
        )

        shop_controller.update_shop(handler, "shop-101")
        status, data = get_json_response(handler)

        self.assertEqual(status, 200)
        self.assertEqual(data["shop"]["name"], "New Name")
        self.assertEqual(data["shop"]["theme"], "dark")
        self.assertEqual(self.fresh_mock_db["shops"][0]["name"], "New Name")

    def test_update_shop_not_found_mock_db(self):
        """Updating a non-existent shop ID returns HTTP 404."""
        handler = make_mock_handler(body={"name": "Ghost"}, path="/api/shops/missing-id")

        shop_controller.update_shop(handler, "missing-id")
        status, data = get_json_response(handler)

        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Shop not found")

    def test_update_shop_firestore_success_and_not_found(self):
        """Firestore update returns 200 when document exists and 404 when missing."""
        fake_firestore = MagicMock()
        existing_doc = MagicMock()
        existing_doc.exists = True
        existing_doc.to_dict.return_value = {"id": "s1", "name": "Before"}
        fake_firestore.collection().document().get.return_value = existing_doc

        handler = make_mock_handler(body={"name": "After"})
        with patch.object(shop_controller, "db", fake_firestore):
            shop_controller.update_shop(handler, "s1")
            status, data = get_json_response(handler)
            self.assertEqual(status, 200)
            self.assertEqual(data["shop"]["name"], "After")

        missing_doc = MagicMock()
        missing_doc.exists = False
        fake_firestore.collection().document().get.return_value = missing_doc
        handler_404 = make_mock_handler(body={"name": "After"})
        with patch.object(shop_controller, "db", fake_firestore):
            shop_controller.update_shop(handler_404, "missing")
            status, data = get_json_response(handler_404)
            self.assertEqual(status, 404)

    # ------------------------------------------------------------------
    # get_shop_by_subdomain
    # ------------------------------------------------------------------
    def test_get_shop_by_subdomain_mock_db(self):
        """Resolves matching tenant by subdomain and returns None for unknown subdomains."""
        self.fresh_mock_db["shops"].extend(
            [
                {"id": "1", "name": "Shop One", "subdomain": "shopone"},
                {"id": "2", "name": "Shop Two", "subdomain": "shoptwo"},
            ]
        )

        found = shop_controller.get_shop_by_subdomain("shoptwo")
        not_found = shop_controller.get_shop_by_subdomain("nonexistent")

        self.assertIsNotNone(found)
        self.assertEqual(found["id"], "2")
        self.assertIsNone(not_found)

    def test_get_shop_by_subdomain_firestore(self):
        """Queries Firestore by subdomain with limit(1) and returns dict or None."""
        doc = MagicMock()
        doc.to_dict.return_value = {"id": "fs-1", "subdomain": "myshop"}
        fake_firestore = MagicMock()
        fake_firestore.collection().where().limit().stream.return_value = [doc]

        with patch.object(shop_controller, "db", fake_firestore):
            result = shop_controller.get_shop_by_subdomain("myshop")
            self.assertEqual(result, {"id": "fs-1", "subdomain": "myshop"})

        fake_firestore.collection().where().limit().stream.return_value = []
        with patch.object(shop_controller, "db", fake_firestore):
            self.assertIsNone(shop_controller.get_shop_by_subdomain("unknown"))


if __name__ == "__main__":
    unittest.main()
