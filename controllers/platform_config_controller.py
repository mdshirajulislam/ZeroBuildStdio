"""Pure Python White-Label Platform Configuration CMS.

Allows the Super Admin to customize ALL user-facing text, colors, feature pack
names/prices/descriptions, announcement banner, and maintenance page copy.
"""

import copy
from firebase_config import db, mock_db
from utils.response_util import send_json_response, parse_request_body

DEFAULT_PLATFORM_CONFIG = {
    "platform_name": "ZeroBuildStdio",
    "login_heading": "⚡ ZeroBuildStdio SaaS",
    "platform_tagline": "Sign in as a User to build & unlock features, or sign in as Admin for full access.",
    "dashboard_heading": "Dashboard & Analytics",
    "feature_store_heading": "SaaS Feature Store & Billing",
    "feature_store_subtitle": "Unlock powerful pro modules to grow your online store.",
    "announcement_banner": "",
    "primary_color": "#7c3aed",
    "accent_color": "#ffe000",
    "sidebar_bg": "#ffffff",
    "page_bg": "#f8fafc",
    "auth_bg_start": "#0f172a",
    "auth_bg_end": "#581c87",
    "bundle_name": "All-Access Pro Bundle",
    "bundle_description": "Unlock all 4 pro modules at once — Themes, Coupons, SVG Analytics/Invoices/CSV & Variants/Shipping.",
    "bundle_price": 1199.0,
    "maintenance_title": "Store Temporarily Closed",
    "maintenance_message": "We are currently updating our store. Please check back again soon!",
    "features": {
        "custom_themes": {
            "name": "Multi-Theme & Live Customizer",
            "price": 499.0,
            "description": "Unlock Minimalist White & Dark Tech themes, custom brand colors, banner, categories & outlets editor.",
            "icon": "🎨",
        },
        "coupons_marketing": {
            "name": "Coupons & Newsletter Marketing",
            "price": 399.0,
            "description": "Unlock promo codes (% / fixed discounts) and persisted newsletter subscriber management.",
            "icon": "🎟️",
        },
        "analytics_pro": {
            "name": "SVG Analytics, Invoices & CSV Export",
            "price": 599.0,
            "description": "Unlock pure-Python SVG revenue/order charts, printable customer invoices, and CSV exports.",
            "icon": "📊",
        },
        "inventory_variants": {
            "name": "Variants & Custom Shipping Rules",
            "price": 299.0,
            "description": "Unlock product sizes/variants, 1-click quick stock +/- controls, and custom shipping fees.",
            "icon": "📦",
        },
    },
}


def _deep_merge_config(stored):
    cfg = copy.deepcopy(DEFAULT_PLATFORM_CONFIG)
    if not isinstance(stored, dict):
        return cfg
    for k, v in stored.items():
        if k == "features" and isinstance(v, dict):
            for fk, fv in v.items():
                if fk in cfg["features"] and isinstance(fv, dict):
                    cfg["features"][fk].update(fv)
        elif k in cfg:
            cfg[k] = v
    return cfg


def load_platform_config():
    """Return merged platform configuration (Firestore or mock_db fallback)."""
    if db:
        try:
            doc = db.collection("platform_config").document("main").get()
            if doc.exists:
                return _deep_merge_config(doc.to_dict())
        except Exception:
            pass
        return copy.deepcopy(DEFAULT_PLATFORM_CONFIG)
    return _deep_merge_config(mock_db.get("platform_config"))


def save_platform_config(new_cfg):
    merged = _deep_merge_config(new_cfg)
    if db:
        db.collection("platform_config").document("main").set(merged)
    else:
        mock_db["platform_config"] = merged
    return merged


def get_platform_config_endpoint(handler):
    send_json_response(handler, 200, {"config": load_platform_config()})


def update_platform_config_endpoint(handler):
    from controllers.auth_controller import get_current_session

    session = get_current_session(handler)
    if not session or session.get("role") != "admin":
        send_json_response(handler, 403, {"error": "Only Admin can modify platform settings"})
        return

    body = parse_request_body(handler)
    if body.get("reset") is True:
        try:
            saved = save_platform_config(copy.deepcopy(DEFAULT_PLATFORM_CONFIG))
            send_json_response(handler, 200, {"message": "Platform settings reset to defaults", "config": saved})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})
        return

    current = load_platform_config()
    for key in (
        "platform_name", "login_heading", "platform_tagline", "dashboard_heading",
        "feature_store_heading", "feature_store_subtitle", "announcement_banner",
        "primary_color", "accent_color", "sidebar_bg", "page_bg",
        "auth_bg_start", "auth_bg_end", "bundle_name", "bundle_description",
        "maintenance_title", "maintenance_message",
    ):
        if key in body and body[key] is not None:
            current[key] = str(body[key])

    if "bundle_price" in body and body["bundle_price"] not in (None, ""):
        try:
            current["bundle_price"] = round(max(0.0, float(body["bundle_price"])), 2)
        except (TypeError, ValueError):
            pass

    if isinstance(body.get("features"), dict):
        for fk, fdata in body["features"].items():
            if fk in current["features"] and isinstance(fdata, dict):
                if "name" in fdata:
                    current["features"][fk]["name"] = str(fdata["name"])
                if "description" in fdata:
                    current["features"][fk]["description"] = str(fdata["description"])
                if "price" in fdata and fdata["price"] not in (None, ""):
                    try:
                        current["features"][fk]["price"] = round(max(0.0, float(fdata["price"])), 2)
                    except (TypeError, ValueError):
                        pass

    try:
        saved = save_platform_config(current)
        send_json_response(handler, 200, {"message": "Platform configuration saved!", "config": saved})
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
