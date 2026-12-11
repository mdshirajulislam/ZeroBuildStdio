from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import os
from controllers.shop_controller import create_shop, get_shops, update_shop, get_shop_by_subdomain
from controllers.product_controller import create_product, get_products, adjust_stock
from controllers.order_controller import create_order, get_orders, update_order_status, calculate_cart, get_analytics
from controllers.store_extras_controller import (
    get_coupons,
    create_coupon,
    delete_coupon,
    get_reviews,
    create_review,
    get_subscribers,
    create_subscriber,
    render_order_invoice_page,
    export_orders_csv,
    export_products_csv,
)
from controllers.auth_controller import (
    register_user,
    login_user,
    logout_user,
    get_auth_me,
    update_user_profile,
    get_saas_features,
    purchase_saas_feature,
    admin_toggle_user_feature,
    get_saas_billing_overview,
)
from controllers.platform_config_controller import (
    load_platform_config,
    get_platform_config_endpoint,
    update_platform_config_endpoint,
)
from utils.response_util import send_json_response
from storefront_renderer import render_storefront

def serve_static_file(handler, filepath, content_type):
    if os.path.exists(filepath):
        handler.send_response(200)
        handler.send_header('Content-type', content_type)
        handler.end_headers()
        with open(filepath, 'rb') as f:
            handler.wfile.write(f.read())
    else:
        send_json_response(handler, 404, {"error": "File Not Found"})

class AppRouter(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        clean_path = parsed.path
        query_params = parse_qs(parsed.query)

        if clean_path == '/':
            from dashboard_renderer import get_dashboard_html
            html = get_dashboard_html()
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        elif clean_path.startswith('/s/') and clean_path.endswith('/manifest.json'):
            subdomain = clean_path.split('/s/')[1].split('/')[0]
            shop = get_shop_by_subdomain(subdomain)
            if shop:
                st = shop.get("settings") or {}
                manifest = {
                    "name": shop.get("name", "ZeroBuild Store"),
                    "short_name": (shop.get("name", "Store"))[:16],
                    "start_url": f"/s/{subdomain}",
                    "display": "standalone",
                    "background_color": "#ffffff",
                    "theme_color": st.get("primary_color", "#ffe000"),
                }
                send_json_response(self, 200, manifest)
            else:
                send_json_response(self, 404, {"error": "Store not found"})
        elif clean_path.startswith('/s/'):
            # e.g., /s/myshop or /s/myshop?q=tee&category=Polo+Tshirt&sort=price_asc
            subdomain = clean_path.split('/s/')[1].split('/')[0]
            shop = get_shop_by_subdomain(subdomain)
            if shop:
                if shop.get("status") == "inactive":
                    cfg = load_platform_config()
                    m_title = cfg.get("maintenance_title", "Store Temporarily Closed")
                    m_msg = cfg.get("maintenance_message", "Please check back soon.")
                    m_color = cfg.get("primary_color", "#7c3aed")
                    maint_html = (
                        f"<!DOCTYPE html><html><head><meta charset='UTF-8'><title>{shop.get('name', 'Store')}</title>"
                        f"<style>body{{font-family:Inter,Arial,sans-serif;background:#0f172a;color:#fff;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;text-align:center;}}"
                        f".box{{max-width:480px;background:#1e293b;padding:36px;border-radius:16px;border-top:4px solid {m_color};}}</style></head>"
                        f"<body><div class='box'><div style='font-size:44px;margin-bottom:10px;'>🛠️</div><h1>{shop.get('name', 'Store')}</h1>"
                        f"<h2 style='color:{m_color};margin:8px 0 12px;'>{m_title}</h2><p style='color:#cbd5e1;'>{m_msg}</p></div></body></html>"
                    )
                    self.send_response(503)
                    self.send_header('Content-type', 'text/html; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(maint_html.encode('utf-8'))
                    return
                from controllers.product_controller import get_products_for_shop
                products = get_products_for_shop(shop.get("id"))
                q = query_params.get("q", [""])[0]
                category = query_params.get("category", [""])[0]
                sort = query_params.get("sort", ["default"])[0]
                if q or category or (sort and sort != "default"):
                    html = render_storefront(shop, products, query=q, category=category, sort=sort)
                else:
                    html = render_storefront(shop, products)
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html.encode('utf-8'))
            else:
                send_json_response(self, 404, {"error": "Store not found"})
        elif clean_path.startswith('/api/shops'):
            get_shops(self)
        elif clean_path.startswith('/api/products'):
            get_products(self)
        elif clean_path.startswith('/api/orders'):
            get_orders(self)
        elif clean_path.startswith('/api/analytics'):
            get_analytics(self)
        elif clean_path.startswith('/api/coupons'):
            get_coupons(self)
        elif clean_path.startswith('/api/reviews'):
            get_reviews(self)
        elif clean_path.startswith('/api/subscribers'):
            get_subscribers(self)
        elif clean_path == '/api/export/orders':
            export_orders_csv(self)
        elif clean_path == '/api/export/products':
            export_products_csv(self)
        elif clean_path.startswith('/invoice/'):
            order_id = clean_path.split('/invoice/')[1].split('/')[0]
            render_order_invoice_page(self, order_id)
        elif clean_path == '/api/auth/me':
            get_auth_me(self)
        elif clean_path == '/api/saas/features':
            get_saas_features(self)
        elif clean_path == '/api/saas/billing':
            get_saas_billing_overview(self)
        elif clean_path == '/api/platform/config':
            get_platform_config_endpoint(self)
        else:
            send_json_response(self, 404, {"error": "Not Found"})

    def do_POST(self):
        clean_path = urlparse(self.path).path
        if clean_path == '/api/shops':
            create_shop(self)
        elif clean_path == '/api/products':
            create_product(self)
        elif clean_path.startswith('/api/products/') and clean_path.endswith('/stock'):
            product_id = clean_path.split('/api/products/')[1].rsplit('/stock', 1)[0]
            adjust_stock(self, product_id)
        elif clean_path == '/api/orders':
            create_order(self)
        elif clean_path.startswith('/api/orders/') and clean_path.endswith('/status'):
            order_id = clean_path.split('/api/orders/')[1].rsplit('/status', 1)[0]
            update_order_status(self, order_id)
        elif clean_path == '/api/calculate-cart':
            calculate_cart(self)
        elif clean_path == '/api/coupons':
            create_coupon(self)
        elif clean_path == '/api/reviews':
            create_review(self)
        elif clean_path == '/api/subscribers':
            create_subscriber(self)
        elif clean_path == '/api/auth/register':
            register_user(self)
        elif clean_path == '/api/auth/login':
            login_user(self)
        elif clean_path == '/api/auth/logout':
            logout_user(self)
        elif clean_path == '/api/saas/purchase':
            purchase_saas_feature(self)
        elif clean_path == '/api/auth/profile':
            update_user_profile(self)
        elif clean_path == '/api/saas/admin/user-features':
            admin_toggle_user_feature(self)
        elif clean_path == '/api/platform/config':
            update_platform_config_endpoint(self)
        else:
            send_json_response(self, 404, {"error": "Not Found"})
            
    def do_PUT(self):
        clean_path = urlparse(self.path).path
        if clean_path.startswith('/api/shops/'):
            shop_id = clean_path.split('/api/shops/')[1]
            update_shop(self, shop_id)
        elif clean_path.startswith('/api/products/'):
            product_id = clean_path.split('/api/products/')[1]
            from controllers.product_controller import update_product
            update_product(self, product_id)
        else:
            send_json_response(self, 404, {"error": "Not Found"})

    def do_DELETE(self):
        clean_path = urlparse(self.path).path
        if clean_path.startswith('/api/products/'):
            product_id = clean_path.split('/api/products/')[1]
            from controllers.product_controller import delete_product
            delete_product(self, product_id)
        elif clean_path.startswith('/api/coupons/'):
            coupon_id = clean_path.split('/api/coupons/')[1]
            delete_coupon(self, coupon_id)
        else:
            send_json_response(self, 404, {"error": "Not Found"})
