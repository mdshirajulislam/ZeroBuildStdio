"""Unit tests for Feature 3: Dynamic SSR Storefront Renderer, Response Utils & REST Router."""

import io
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import routes
from storefront_renderer import render_storefront
from utils.response_util import send_json_response, parse_request_body
from tests.test_helpers import make_mock_handler, get_json_response


class TestStorefrontRenderer(unittest.TestCase):
    """Covers render_storefront in storefront_renderer.py."""

    def test_render_stolen_theme_full_storefront(self):
        """Renders full HTML with custom branding, categories, outlets, and dual-priced products."""
        shop = {
            "name": "ZeroBuild Fashion",
            "theme": "stolen",
            "settings": {
                "primary_color": "#ff5500",
                "banner_url": "https://example.com/banner.jpg",
                "footer_text": "© 2026 ZeroBuild Fashion",
                "categories": [
                    {"name": "Hoodies", "image": "https://example.com/cat.jpg", "count": "10 Products"}
                ],
                "outlets": [
                    {"name": "Dhaka Flagship", "address": "Mirpur 2, Dhaka", "phone": "+8801700000000"}
                ],
            },
        }
        products = [
            {
                "name": "Oversized Hoodie",
                "price": 1200,
                "old_price": 1500,
                "image_url": "https://example.com/hoodie.jpg",
                "badge": "HOT",
            }
        ]

        html = render_storefront(shop, products)

        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("<title>ZeroBuild Fashion</title>", html)
        self.assertIn("--primary: #ff5500", html)
        self.assertIn("https://example.com/banner.jpg", html)
        self.assertIn("Hoodies", html)
        self.assertIn("Dhaka Flagship", html)
        self.assertIn("Mirpur 2, Dhaka", html)
        self.assertIn("Oversized Hoodie", html)
        self.assertIn("৳1200.00", html)
        self.assertIn('<span class="old-price">৳1500.00</span>', html)
        self.assertIn('<div class="badge">HOT</div>', html)
        self.assertIn("© 2026 ZeroBuild Fashion", html)

    def test_render_stolen_theme_empty_products_fallback(self):
        """Displays empty-state message when a shop has no products."""
        shop = {"name": "Empty Shop", "theme": "stolen", "settings": {}}

        html = render_storefront(shop, [])

        self.assertIn("No products available right now.", html)

    def test_render_stolen_theme_omits_optional_old_price_and_badge(self):
        """Products without old_price or badge should not render those HTML elements."""
        shop = {"name": "Plain Shop", "theme": "stolen", "settings": {}}
        products = [
            {"name": "Plain Tee", "price": 500, "image_url": "https://example.com/tee.jpg"}
        ]

        html = render_storefront(shop, products)

        self.assertIn("৳500.00", html)
        self.assertNotIn('<span class="old-price">', html)
        self.assertNotIn('<div class="badge">', html)

    def test_render_generic_fallback_theme(self):
        """Non-'stolen' themes render the generic fallback layout with Buy Now buttons."""
        shop = {"name": "Classic Store", "theme": "classic", "settings": {}}
        products = [
            {"name": "Classic Watch", "price": 2500, "image_url": "https://example.com/watch.jpg"}
        ]

        html = render_storefront(shop, products)

        self.assertIn("<h1>Classic Store</h1>", html)
        self.assertIn("Classic Watch", html)
        self.assertIn("Buy Now", html)


class TestResponseUtil(unittest.TestCase):
    """Covers send_json_response and parse_request_body in utils/response_util.py."""

    def test_send_json_response_sets_status_header_and_body(self):
        handler = make_mock_handler()

        send_json_response(handler, 201, {"ok": True, "count": 3})
        status, data = get_json_response(handler)

        self.assertEqual(status, 201)
        self.assertEqual(handler.sent_headers.get("Content-type"), "application/json")
        self.assertEqual(data, {"ok": True, "count": 3})
        handler.end_headers.assert_called_once()

    def test_parse_request_body_valid_json(self):
        handler = make_mock_handler(body={"name": "Test", "price": 99})
        parsed = parse_request_body(handler)
        self.assertEqual(parsed, {"name": "Test", "price": 99})

    def test_parse_request_body_empty_returns_empty_dict(self):
        handler = make_mock_handler(body=None)
        self.assertEqual(parse_request_body(handler), {})


class TestAppRouter(unittest.TestCase):
    """Covers AppRouter HTTP dispatch (GET, POST, PUT, DELETE) and serve_static_file."""

    def _make_router(self, path="/", body=None):
        """Instantiate AppRouter without binding a real network socket."""
        router = object.__new__(routes.AppRouter)
        router.path = path
        router.wfile = io.BytesIO()
        router.sent_status = None
        router.sent_headers = {}

        if body is not None:
            raw = json.dumps(body).encode("utf-8")
            router.headers = {"Content-Length": str(len(raw))}
            router.rfile = io.BytesIO(raw)
        else:
            router.headers = {"Content-Length": "0"}
            router.rfile = io.BytesIO(b"")

        router.send_response = MagicMock(
            side_effect=lambda code, msg=None: setattr(router, "sent_status", code)
        )
        router.send_header = MagicMock(
            side_effect=lambda k, v: router.sent_headers.__setitem__(k, v)
        )
        router.end_headers = MagicMock()
        return router

    def test_get_root_renders_admin_dashboard(self):
        router = self._make_router(path="/")
        with patch("dashboard_renderer.get_dashboard_html", return_value="<html>Dashboard</html>"):
            router.do_GET()

        self.assertEqual(router.sent_status, 200)
        self.assertEqual(router.sent_headers["Content-type"], "text/html; charset=utf-8")
        self.assertEqual(router.wfile.getvalue().decode("utf-8"), "<html>Dashboard</html>")

    def test_get_storefront_existing_subdomain_returns_200_html(self):
        router = self._make_router(path="/s/myshop")
        fake_shop = {"id": "shop-1", "name": "My Shop", "subdomain": "myshop"}
        fake_products = [{"name": "Item 1", "price": 100}]

        with patch.object(routes, "get_shop_by_subdomain", return_value=fake_shop) as mock_shop, \
             patch("controllers.product_controller.get_products_for_shop", return_value=fake_products) as mock_prods, \
             patch.object(routes, "render_storefront", return_value="<html>Storefront</html>") as mock_render:
            router.do_GET()

            mock_shop.assert_called_once_with("myshop")
            mock_prods.assert_called_once_with("shop-1")
            mock_render.assert_called_once_with(fake_shop, fake_products)
            self.assertEqual(router.sent_status, 200)
            self.assertIn("Storefront", router.wfile.getvalue().decode("utf-8"))

    def test_get_storefront_unknown_subdomain_returns_404(self):
        router = self._make_router(path="/s/doesnotexist")

        with patch.object(routes, "get_shop_by_subdomain", return_value=None):
            router.do_GET()

        status, data = get_json_response(router)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Store not found")

    def test_get_api_endpoints_and_404_fallback(self):
        r_shops = self._make_router(path="/api/shops")
        with patch.object(routes, "get_shops") as mock_get_shops:
            r_shops.do_GET()
            mock_get_shops.assert_called_once_with(r_shops)

        r_prods = self._make_router(path="/api/products")
        with patch.object(routes, "get_products") as mock_get_prods:
            r_prods.do_GET()
            mock_get_prods.assert_called_once_with(r_prods)

        r_404 = self._make_router(path="/api/unknown")
        r_404.do_GET()
        status, data = get_json_response(r_404)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "Not Found")

    def test_post_routes_dispatch_and_404(self):
        r_shops = self._make_router(path="/api/shops")
        with patch.object(routes, "create_shop") as mock_create_shop:
            r_shops.do_POST()
            mock_create_shop.assert_called_once_with(r_shops)

        r_prods = self._make_router(path="/api/products")
        with patch.object(routes, "create_product") as mock_create_prod:
            r_prods.do_POST()
            mock_create_prod.assert_called_once_with(r_prods)

        r_404 = self._make_router(path="/api/other")
        r_404.do_POST()
        status, _ = get_json_response(r_404)
        self.assertEqual(status, 404)

    def test_put_routes_dispatch_and_404(self):
        r_shop = self._make_router(path="/api/shops/shop-42")
        with patch.object(routes, "update_shop") as mock_update_shop:
            r_shop.do_PUT()
            mock_update_shop.assert_called_once_with(r_shop, "shop-42")

        r_prod = self._make_router(path="/api/products/prod-99")
        with patch("controllers.product_controller.update_product") as mock_update_prod:
            r_prod.do_PUT()
            mock_update_prod.assert_called_once_with(r_prod, "prod-99")

        r_404 = self._make_router(path="/invalid")
        r_404.do_PUT()
        status, _ = get_json_response(r_404)
        self.assertEqual(status, 404)

    def test_delete_routes_dispatch_and_404(self):
        r_prod = self._make_router(path="/api/products/prod-77")
        with patch("controllers.product_controller.delete_product") as mock_delete_prod:
            r_prod.do_DELETE()
            mock_delete_prod.assert_called_once_with(r_prod, "prod-77")

        r_404 = self._make_router(path="/api/shops/1")
        r_404.do_DELETE()
        status, _ = get_json_response(r_404)
        self.assertEqual(status, 404)

    def test_serve_static_file_found_and_not_found(self):
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"body { color: red; }")
            tmp_path = tmp.name

        try:
            handler = make_mock_handler()
            routes.serve_static_file(handler, tmp_path, "text/css")
            self.assertEqual(handler.sent_status, 200)
            self.assertEqual(handler.sent_headers["Content-type"], "text/css")
            self.assertEqual(handler.wfile.getvalue(), b"body { color: red; }")
        finally:
            os.remove(tmp_path)

        missing_handler = make_mock_handler()
        routes.serve_static_file(missing_handler, "non_existent_file_xyz.css", "text/css")
        status, data = get_json_response(missing_handler)
        self.assertEqual(status, 404)
        self.assertEqual(data["error"], "File Not Found")


if __name__ == "__main__":
    unittest.main()
