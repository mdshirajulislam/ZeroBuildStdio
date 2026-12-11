from utils.response_util import send_json_response, parse_request_body
from firebase_config import db, mock_db
import re
import uuid
from controllers.product_controller import add_demo_products


class ShopController:
    """Multi-tenant shop management controller (CRUD & subdomain resolution)."""

    @staticmethod
    def create_shop(handler):
        body = parse_request_body(handler)
        shop_name = body.get("name")
        owner_email = body.get("email")
        raw_subdomain = body.get("subdomain")
        theme = body.get("theme", "stolen")

        if not shop_name or not owner_email or not raw_subdomain:
            send_json_response(handler, 400, {"error": "Shop name, email, and subdomain are required"})
            return

        subdomain = re.sub(r"[^a-z0-9-]", "", str(raw_subdomain).strip().lower())
        if not subdomain:
            send_json_response(handler, 400, {"error": "Subdomain must contain letters or numbers"})
            return

        # Reject duplicate subdomain cleanly
        if db:
            existing = list(db.collection("shops").where("subdomain", "==", subdomain).limit(1).stream())
            if existing:
                send_json_response(handler, 409, {"error": f"Subdomain '{subdomain}' is already taken"})
                return
        else:
            if any(s.get("subdomain") == subdomain for s in mock_db["shops"]):
                send_json_response(handler, 409, {"error": f"Subdomain '{subdomain}' is already taken"})
                return

        from controllers.auth_controller import get_current_session
        session = get_current_session(handler)

        shop_id = str(uuid.uuid4())
        shop_data = {
            "id": shop_id,
            "owner_id": session["id"] if session else "",
            "name": shop_name,
            "email": owner_email,
            "subdomain": subdomain,
            "theme": theme,
            "status": "active",
            "settings": {
                "hero_title": f"Welcome to {shop_name}",
                "hero_subtitle": "The best place to buy amazing products.",
                "primary_color": "#ffe000",
                "shipping_fee": 60.0,
                "free_shipping_threshold": 1500.0,
                "banner_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?q=80&w=1200&auto=format&fit=crop",
                "categories": [
                    {"name": "Polo Tshirt", "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop", "count": "12 Products"},
                    {"name": "Pant", "image": "https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?q=80&w=200&auto=format&fit=crop", "count": "23 Products"},
                    {"name": "Baggy Pant", "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?q=80&w=200&auto=format&fit=crop", "count": "7 Products"}
                ],
                "outlets": [
                    {"name": "Outlet 1", "address": "X Block, Halishahar, Chattogram", "phone": "+88018123456"},
                    {"name": "Outlet 2", "address": "GEC, Chattogram", "phone": "+88018123456"}
                ],
                "footer_text": f"© 2026 {shop_name}. All rights reserved."
            }
        }

        if db:
            try:
                db.collection("shops").document(shop_id).set(shop_data)
                add_demo_products(shop_id)
                send_json_response(handler, 201, {"message": "Shop created successfully", "shop": shop_data})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            mock_db["shops"].append(shop_data)
            add_demo_products(shop_id)
            send_json_response(handler, 201, {"message": "Mock Shop created.", "shop": shop_data})

    @staticmethod
    def get_shops(handler):
        from controllers.auth_controller import get_current_session
        session = get_current_session(handler)

        if db:
            try:
                shops_ref = db.collection("shops")
                docs = shops_ref.stream()
                shops = [doc.to_dict() for doc in docs]
                if session and session.get("role") == "user":
                    uid = session.get("id")
                    uemail = (session.get("email") or "").lower()
                    shops = [
                        s for s in shops
                        if s.get("owner_id") == uid or (s.get("email") or "").lower() == uemail
                    ]
                send_json_response(handler, 200, {"shops": shops})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            shops = list(mock_db["shops"])
            if session and session.get("role") == "user":
                uid = session.get("id")
                uemail = (session.get("email") or "").lower()
                shops = [
                    s for s in shops
                    if s.get("owner_id") == uid or (s.get("email") or "").lower() == uemail
                ]
            send_json_response(handler, 200, {"shops": shops})

    @staticmethod
    def update_shop(handler, shop_id):
        from controllers.auth_controller import get_current_session
        session = get_current_session(handler)
        body = parse_request_body(handler)

        if db:
            try:
                shop_ref = db.collection("shops").document(shop_id)
                shop_doc = shop_ref.get()
                if not shop_doc.exists:
                    send_json_response(handler, 404, {"error": "Shop not found"})
                    return

                shop_data = shop_doc.to_dict()
                if session and session.get("role") == "user":
                    if shop_data.get("owner_id") != session.get("id") and (shop_data.get("email") or "").lower() != (session.get("email") or "").lower():
                        send_json_response(handler, 403, {"error": "You can only edit your own shop"})
                        return
                shop_data.update(body)
                shop_ref.set(shop_data)
                send_json_response(handler, 200, {"message": "Shop updated", "shop": shop_data})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            for shop in mock_db["shops"]:
                if shop["id"] == shop_id:
                    if session and session.get("role") == "user":
                        if shop.get("owner_id") != session.get("id") and (shop.get("email") or "").lower() != (session.get("email") or "").lower():
                            send_json_response(handler, 403, {"error": "You can only edit your own shop"})
                            return
                    shop.update(body)
                    send_json_response(handler, 200, {"message": "Shop updated", "shop": shop})
                    return
            send_json_response(handler, 404, {"error": "Shop not found"})

    @staticmethod
    def get_shop_by_subdomain(subdomain):
        if db:
            shops_ref = db.collection("shops")
            query = shops_ref.where("subdomain", "==", subdomain).limit(1)
            docs = query.stream()
            for doc in docs:
                return doc.to_dict()
            return None
        else:
            for shop in mock_db["shops"]:
                if shop["subdomain"] == subdomain:
                    return shop
            return None


# Module-level function aliases for backward compatibility
create_shop = ShopController.create_shop
get_shops = ShopController.get_shops
update_shop = ShopController.update_shop
get_shop_by_subdomain = ShopController.get_shop_by_subdomain
