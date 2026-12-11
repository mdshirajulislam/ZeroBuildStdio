"""Unit tests for Python calculator engine, OrderController, search/sort, and multi-theme SSR."""

import unittest
from unittest.mock import patch

from controllers import order_controller, product_controller
from controllers.order_controller import OrderController
from storefront_renderer import render_storefront
from utils.calculator import (
    calculate_discount_percent,
    calculate_item_savings,
    calculate_cart_totals,
    calculate_shop_analytics,
    filter_and_sort_products,
)
from tests.test_helpers import make_mock_handler, get_json_response


class TestCalculatorEngine(unittest.TestCase):
    """Verifies all monetary, discount, shipping, and analytics calculations in Python."""

    def test_discount_percent_and_savings(self):
        self.assertEqual(calculate_discount_percent(380, 450), 16)
        self.assertEqual(calculate_discount_percent(500, 1000), 50)
        self.assertEqual(calculate_discount_percent(500, 500), 0)
        self.assertEqual(calculate_discount_percent(500, None), 0)
        self.assertEqual(calculate_item_savings(380, 450, 3), 210.0)

    def test_cart_totals_below_free_shipping_threshold(self):
        items = [
            {"id": "p1", "name": "Tee", "price": 380.0, "old_price": 450.0, "quantity": 2},
            {"id": "p2", "name": "Cap", "price": 199.95, "old_price": None, "quantity": 1},
        ]
        result = calculate_cart_totals(items)
        self.assertEqual(result["item_count"], 3)
        self.assertEqual(result["subtotal"], 959.95)
        self.assertEqual(result["original_total"], 1099.95)
        self.assertEqual(result["total_savings"], 140.0)
        self.assertEqual(result["shipping"], 60.0)
        self.assertEqual(result["grand_total"], 1019.95)
        self.assertEqual(result["amount_for_free_shipping"], 540.05)

    def test_cart_totals_free_shipping_unlocked(self):
        items = [
            {"id": "p1", "name": "Hoodie", "price": 750.0, "old_price": 900.0, "quantity": 2},
        ]
        result = calculate_cart_totals(items)
        self.assertEqual(result["subtotal"], 1500.0)
        self.assertEqual(result["shipping"], 0.0)
        self.assertEqual(result["grand_total"], 1500.0)
        self.assertEqual(result["total_savings"], 300.0)
        self.assertEqual(result["amount_for_free_shipping"], 0.0)

    def test_cart_totals_empty_and_decimal_precision(self):
        empty = calculate_cart_totals([])
        self.assertEqual(empty["subtotal"], 0.0)
        self.assertEqual(empty["shipping"], 0.0)
        self.assertEqual(empty["grand_total"], 0.0)

        # Classic IEEE-754 trap: 0.1 + 0.2 == 0.30000000000000004
        precise = calculate_cart_totals([
            {"id": "a", "price": 0.1, "quantity": 1},
            {"id": "b", "price": 0.2, "quantity": 1},
        ])
        self.assertEqual(precise["subtotal"], 0.3)
        self.assertEqual(precise["grand_total"], 60.3)

    def test_filter_and_sort_products(self):
        products = [
            {"name": "Alpha Tee", "price": 500, "old_price": 600, "category": "Polo Tshirt"},
            {"name": "Beta Pant", "price": 1200, "old_price": 2000, "category": "Pant"},
            {"name": "Gamma Tee", "price": 300, "old_price": None, "category": "Polo Tshirt"},
        ]
        by_cat = filter_and_sort_products(products, category="Polo Tshirt")
        self.assertEqual([p["name"] for p in by_cat], ["Alpha Tee", "Gamma Tee"])

        by_query = filter_and_sort_products(products, query="beta")
        self.assertEqual([p["name"] for p in by_query], ["Beta Pant"])

        asc = filter_and_sort_products(products, sort="price_asc")
        self.assertEqual([p["price"] for p in asc], [300, 500, 1200])

        desc = filter_and_sort_products(products, sort="price_desc")
        self.assertEqual([p["price"] for p in desc], [1200, 500, 300])

        by_disc = filter_and_sort_products(products, sort="discount_desc")
        self.assertEqual(by_disc[0]["name"], "Beta Pant")  # 40% off

    def test_shop_analytics_accuracy(self):
        products = [
            {"id": "1", "price": 400, "stock": 10},  # 4000
            {"id": "2", "price": 250, "stock": 3},   # 750 (low stock)
            {"id": "3", "price": 900, "stock": 0},   # 0 (out of stock)
        ]
        orders = [
            {"status": "Delivered", "grand_total": 860.0, "item_count": 2},
            {"status": "Pending", "grand_total": 500.0, "item_count": 1},
            {"status": "Cancelled", "grand_total": 999.0, "item_count": 5},
        ]
        a = calculate_shop_analytics(products, orders)
        self.assertEqual(a["total_products"], 3)
        self.assertEqual(a["in_stock_products"], 2)
        self.assertEqual(a["low_stock_products"], 1)
        self.assertEqual(a["out_of_stock_products"], 1)
        self.assertEqual(a["total_inventory_units"], 13)
        self.assertEqual(a["total_inventory_value"], 4750.0)
        self.assertEqual(a["total_orders"], 3)
        self.assertEqual(a["active_orders"], 2)
        self.assertEqual(a["total_revenue"], 1360.0)
        self.assertEqual(a["delivered_revenue"], 860.0)
        self.assertEqual(a["average_order_value"], 680.0)
        self.assertEqual(a["total_items_sold"], 3)


class TestOrderControllerAndStock(unittest.TestCase):
    """Tests OrderController checkout, stock decrement/restore, tracking, and analytics."""

    def setUp(self):
        self.mock_db = {
            "shops": [{"id": "s1", "name": "Demo", "subdomain": "demo"}],
            "products": [
                {"id": "p1", "shop_id": "s1", "name": "Graphic Tee", "price": 380.0, "old_price": 450.0, "stock": 5}
            ],
            "orders": [],
        }
        self._patches = [
            patch.object(order_controller, "db", None),
            patch.object(order_controller, "mock_db", self.mock_db),
            patch.object(product_controller, "db", None),
            patch.object(product_controller, "mock_db", self.mock_db),
        ]
        for p in self._patches:
            p.start()

    def tearDown(self):
        for p in self._patches:
            p.stop()

    def test_create_order_decrements_stock_and_calculates_totals(self):
        h = make_mock_handler(body={
            "shop_id": "s1",
            "customer_name": "Shirajul",
            "customer_phone": "01700000000",
            "customer_address": "Mirpur, Dhaka",
            "items": [{"product_id": "p1", "quantity": 2}],
        })
        OrderController.create_order(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 201)
        order = data["order"]
        self.assertEqual(order["subtotal"], 760.0)
        self.assertEqual(order["shipping"], 60.0)
        self.assertEqual(order["grand_total"], 820.0)
        self.assertEqual(order["total_savings"], 140.0)
        self.assertEqual(self.mock_db["products"][0]["stock"], 3)

    def test_create_order_rejects_insufficient_stock(self):
        h = make_mock_handler(body={
            "shop_id": "s1",
            "customer_name": "Shirajul",
            "customer_phone": "01700000000",
            "customer_address": "Dhaka",
            "items": [{"product_id": "p1", "quantity": 9}],
        })
        OrderController.create_order(h)
        status, data = get_json_response(h)
        self.assertEqual(status, 400)
        self.assertIn("Insufficient stock", data["error"])
        self.assertEqual(self.mock_db["products"][0]["stock"], 5)

    def test_cancel_order_restores_stock(self):
        h_create = make_mock_handler(body={
            "shop_id": "s1",
            "customer_name": "A",
            "customer_phone": "017",
            "customer_address": "Dhaka",
            "items": [{"product_id": "p1", "quantity": 2}],
        })
        OrderController.create_order(h_create)
        _, created = get_json_response(h_create)
        oid = created["order"]["id"]
        self.assertEqual(self.mock_db["products"][0]["stock"], 3)

        h_cancel = make_mock_handler(body={"status": "Cancelled"})
        OrderController.update_order_status(h_cancel, oid)
        status, updated = get_json_response(h_cancel)
        self.assertEqual(status, 200)
        self.assertEqual(updated["order"]["status"], "Cancelled")
        self.assertEqual(self.mock_db["products"][0]["stock"], 5)

    def test_multi_theme_storefront_rendering(self):
        for theme_name in ("stolen", "minimal", "dark"):
            shop = {
                "id": "s1",
                "name": "ZeroBuild Shop",
                "subdomain": "zb",
                "email": "hello@zb.com",
                "theme": theme_name,
                "settings": {},
            }
            products = [{"id": "p1", "name": "Item", "price": 500, "old_price": 625, "stock": 0}]
            html = render_storefront(shop, products)
            self.assertIn("ZeroBuild Shop", html)
            self.assertIn("hello@zb.com", html)
            self.assertIn("Out of Stock", html)
            self.assertIn("-20%", html)


if __name__ == "__main__":
    unittest.main()
