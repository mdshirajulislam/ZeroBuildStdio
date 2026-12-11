"""Order management, cart calculation, coupon evaluation, stock adjustment, and analytics controller."""

from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs
import uuid

from firebase_config import db, mock_db
from utils.response_util import send_json_response, parse_request_body
from utils.calculator import (
    calculate_cart_totals,
    calculate_shop_analytics,
    DEFAULT_SHIPPING_FEE,
    FREE_SHIPPING_THRESHOLD,
)
from utils.svg_charts import build_analytics_charts
from controllers.product_controller import get_products_for_shop
from controllers.store_extras_controller import find_coupon_by_code

VALID_ORDER_STATUSES = ("Pending", "Confirmed", "Shipped", "Delivered", "Cancelled")


def _ensure_mock_orders():
    if "orders" not in mock_db:
        mock_db["orders"] = []
    return mock_db["orders"]


def _get_query_params(handler):
    path = getattr(handler, "path", "") or ""
    parsed = urlparse(path)
    return parse_qs(parsed.query)


def _get_shop_by_id(shop_id):
    if not shop_id:
        return None
    if db:
        doc = db.collection("shops").document(shop_id).get()
        return doc.to_dict() if doc.exists else None
    for s in mock_db.get("shops", []):
        if s.get("id") == shop_id:
            return s
    return None


def _get_shop_shipping_rules(shop_id, body=None):
    body = body or {}
    shop = _get_shop_by_id(shop_id) if shop_id else None
    settings = (shop or {}).get("settings") or {}
    shipping_rate = body.get("shipping_rate")
    if shipping_rate is None:
        shipping_rate = settings.get("shipping_fee", DEFAULT_SHIPPING_FEE)
    free_threshold = body.get("free_shipping_threshold")
    if free_threshold is None:
        free_threshold = settings.get("free_shipping_threshold", FREE_SHIPPING_THRESHOLD)
    return float(shipping_rate), float(free_threshold)


def _get_product_by_id(product_id):
    if not product_id:
        return None
    if db:
        doc = db.collection("products").document(product_id).get()
        return doc.to_dict() if doc.exists else None
    for p in mock_db.get("products", []):
        if p.get("id") == product_id:
            return p
    return None


def _adjust_product_stock(product_id, delta):
    """Adjust product stock by delta (negative to decrement, positive to restore)."""
    if not product_id or delta == 0:
        return
    if db:
        doc_ref = db.collection("products").document(product_id)
        doc = doc_ref.get()
        if doc.exists:
            data = doc.to_dict()
            current_stock = int(data.get("stock", 10))
            new_stock = max(0, current_stock + delta)
            doc_ref.update({"stock": new_stock})
    else:
        for p in mock_db.get("products", []):
            if p.get("id") == product_id:
                current_stock = int(p.get("stock", 10))
                p["stock"] = max(0, current_stock + delta)
                break


class OrderController:
    """Handles cart calculations, coupon discounts, checkout, tracking, status updates, and analytics."""

    @staticmethod
    def calculate_cart(handler):
        body = parse_request_body(handler)
        items = body.get("items", [])
        shop_id = body.get("shop_id")
        coupon_code = (body.get("coupon_code") or "").strip()

        shipping_rate, free_threshold = _get_shop_shipping_rules(shop_id, body)
        coupon = find_coupon_by_code(shop_id, coupon_code) if coupon_code else None

        totals = calculate_cart_totals(
            items,
            shipping_rate=shipping_rate,
            free_shipping_threshold=free_threshold,
            coupon=coupon,
        )
        if coupon_code and not coupon:
            totals["coupon_error"] = f"Coupon '{coupon_code.upper()}' not found."
        send_json_response(handler, 200, totals)

    @staticmethod
    def create_order(handler):
        body = parse_request_body(handler)
        shop_id = body.get("shop_id")
        customer_name = (body.get("customer_name") or "").strip()
        customer_phone = (body.get("customer_phone") or "").strip()
        customer_address = (body.get("customer_address") or "").strip()
        customer_notes = (body.get("customer_notes") or "").strip()
        coupon_code = (body.get("coupon_code") or "").strip()
        raw_items = body.get("items") or []

        if not shop_id or not customer_name or not customer_phone or not customer_address:
            send_json_response(
                handler,
                400,
                {"error": "shop_id, customer_name, customer_phone, and customer_address are required"},
            )
            return

        if not isinstance(raw_items, list) or len(raw_items) == 0:
            send_json_response(handler, 400, {"error": "Order must contain at least one item"})
            return

        verified_items = []
        stock_decrements = []
        for entry in raw_items:
            qty = int(entry.get("quantity", 1))
            if qty <= 0:
                send_json_response(handler, 400, {"error": "Item quantity must be at least 1"})
                return

            pid = entry.get("product_id") or entry.get("id")
            variant = (entry.get("variant") or "").strip()
            stored = _get_product_by_id(pid) if pid else None

            if stored:
                available_stock = int(stored.get("stock", 10))
                if available_stock < qty:
                    send_json_response(
                        handler,
                        400,
                        {
                            "error": f"Insufficient stock for {stored.get('name', 'product')} (available: {available_stock})"
                        },
                    )
                    return
                verified_items.append({
                    "product_id": stored.get("id"),
                    "name": stored.get("name"),
                    "variant": variant,
                    "price": stored.get("price"),
                    "old_price": stored.get("old_price"),
                    "quantity": qty,
                    "image_url": stored.get("image_url", ""),
                })
                stock_decrements.append((stored.get("id"), -qty))
            else:
                verified_items.append({
                    "product_id": pid or "",
                    "name": entry.get("name", "Product"),
                    "variant": variant,
                    "price": entry.get("price", 0),
                    "old_price": entry.get("old_price"),
                    "quantity": qty,
                    "image_url": entry.get("image_url", ""),
                })

        shipping_rate, free_threshold = _get_shop_shipping_rules(shop_id, body)
        coupon = find_coupon_by_code(shop_id, coupon_code) if coupon_code else None
        totals = calculate_cart_totals(
            verified_items,
            shipping_rate=shipping_rate,
            free_shipping_threshold=free_threshold,
            coupon=coupon,
        )

        order_id = str(uuid.uuid4())
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        order_number = f"ZB-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{order_id[:6].upper()}"

        order_data = {
            "id": order_id,
            "order_number": order_number,
            "shop_id": shop_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "customer_address": customer_address,
            "customer_notes": customer_notes,
            "items": totals["items"],
            "item_count": totals["item_count"],
            "subtotal": totals["subtotal"],
            "original_total": totals["original_total"],
            "coupon_code": totals["coupon_code"],
            "coupon_discount": totals["coupon_discount"],
            "total_savings": totals["total_savings"],
            "shipping": totals["shipping"],
            "grand_total": totals["grand_total"],
            "status": "Pending",
            "created_at": now_iso,
        }

        if db:
            try:
                db.collection("orders").document(order_id).set(order_data)
                for pid, delta in stock_decrements:
                    _adjust_product_stock(pid, delta)
                send_json_response(handler, 201, {"message": "Order placed successfully", "order": order_data})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            _ensure_mock_orders().append(order_data)
            for pid, delta in stock_decrements:
                _adjust_product_stock(pid, delta)
            send_json_response(handler, 201, {"message": "Order placed successfully", "order": order_data})

    @staticmethod
    def get_orders_for_shop(shop_id=None, order_number=None):
        if db:
            orders_ref = db.collection("orders")
            if order_number:
                docs = orders_ref.where("order_number", "==", order_number).stream()
            elif shop_id:
                docs = orders_ref.where("shop_id", "==", shop_id).stream()
            else:
                docs = orders_ref.stream()
            orders = [doc.to_dict() for doc in docs]
        else:
            orders = list(_ensure_mock_orders())
            if shop_id:
                orders = [o for o in orders if o.get("shop_id") == shop_id]
            if order_number:
                orders = [o for o in orders if (o.get("order_number") or "").upper() == order_number.upper()]
        orders.sort(key=lambda o: o.get("created_at", ""), reverse=True)
        return orders

    @staticmethod
    def get_orders(handler):
        params = _get_query_params(handler)
        shop_id = params.get("shop_id", [None])[0]
        order_number = params.get("order_number", [None])[0]

        try:
            orders = OrderController.get_orders_for_shop(shop_id=shop_id, order_number=order_number)
            send_json_response(handler, 200, {"orders": orders})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})

    @staticmethod
    def update_order_status(handler, order_id):
        body = parse_request_body(handler)
        new_status = body.get("status")
        if new_status not in VALID_ORDER_STATUSES:
            send_json_response(
                handler,
                400,
                {"error": f"Invalid status. Must be one of: {', '.join(VALID_ORDER_STATUSES)}"},
            )
            return

        if db:
            try:
                doc_ref = db.collection("orders").document(order_id)
                doc = doc_ref.get()
                if not doc.exists:
                    send_json_response(handler, 404, {"error": "Order not found"})
                    return
                order_data = doc.to_dict()
                old_status = order_data.get("status", "Pending")
                order_data["status"] = new_status
                doc_ref.update({"status": new_status})

                if old_status != "Cancelled" and new_status == "Cancelled":
                    for item in order_data.get("items", []):
                        _adjust_product_stock(item.get("product_id"), int(item.get("quantity", 0)))
                elif old_status == "Cancelled" and new_status != "Cancelled":
                    for item in order_data.get("items", []):
                        _adjust_product_stock(item.get("product_id"), -int(item.get("quantity", 0)))

                send_json_response(handler, 200, {"message": "Order status updated", "order": order_data})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            for order in _ensure_mock_orders():
                if order.get("id") == order_id:
                    old_status = order.get("status", "Pending")
                    order["status"] = new_status
                    if old_status != "Cancelled" and new_status == "Cancelled":
                        for item in order.get("items", []):
                            _adjust_product_stock(item.get("product_id"), int(item.get("quantity", 0)))
                    elif old_status == "Cancelled" and new_status != "Cancelled":
                        for item in order.get("items", []):
                            _adjust_product_stock(item.get("product_id"), -int(item.get("quantity", 0)))
                    send_json_response(handler, 200, {"message": "Order status updated", "order": order})
                    return
            send_json_response(handler, 404, {"error": "Order not found"})

    @staticmethod
    def get_analytics(handler):
        params = _get_query_params(handler)
        shop_id = params.get("shop_id", [None])[0]
        try:
            if shop_id:
                products = get_products_for_shop(shop_id)
                orders = OrderController.get_orders_for_shop(shop_id=shop_id)
            else:
                if db:
                    products = [doc.to_dict() for doc in db.collection("products").stream()]
                else:
                    products = list(mock_db.get("products", []))
                orders = OrderController.get_orders_for_shop()

            analytics = calculate_shop_analytics(products, orders)
            charts = build_analytics_charts(analytics)
            send_json_response(handler, 200, {"analytics": analytics, "charts": charts})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})


calculate_cart = OrderController.calculate_cart
create_order = OrderController.create_order
get_orders = OrderController.get_orders
get_orders_for_shop = OrderController.get_orders_for_shop
update_order_status = OrderController.update_order_status
get_analytics = OrderController.get_analytics
