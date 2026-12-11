from urllib.parse import urlparse, parse_qs
from utils.response_util import send_json_response, parse_request_body
from firebase_config import db, mock_db
import uuid


class ProductController:
    """Product catalog & dual-pricing CRUD controller with tenant isolation."""

    @staticmethod
    def create_product(handler):
        body = parse_request_body(handler)
        shop_id = body.get("shop_id")
        name = body.get("name")
        price = body.get("price")
        old_price = body.get("old_price", None)
        image_url = body.get("image_url", "https://images.unsplash.com/photo-1556821840-3a63f95609a7?q=80&w=600&auto=format&fit=crop")
        badge = body.get("badge", "")
        brand = body.get("brand", "")
        category = body.get("category", "")
        description = body.get("description", "")
        raw_variants = body.get("variants", [])
        if isinstance(raw_variants, str):
            variants = [v.strip() for v in raw_variants.split(",") if v.strip()]
        elif isinstance(raw_variants, list):
            variants = [str(v).strip() for v in raw_variants if str(v).strip()]
        else:
            variants = []

        raw_stock = body.get("stock", 10)
        try:
            stock = max(0, int(raw_stock)) if raw_stock not in (None, "") else 10
        except (TypeError, ValueError):
            stock = 10

        if not shop_id or not name or price is None:
            send_json_response(handler, 400, {"error": "shop_id, name, and price required"})
            return

        try:
            if float(price) < 0:
                send_json_response(handler, 400, {"error": "Price cannot be negative"})
                return
            if old_price not in (None, "") and float(old_price) < 0:
                send_json_response(handler, 400, {"error": "Old price cannot be negative"})
                return
        except (TypeError, ValueError):
            send_json_response(handler, 400, {"error": "Price must be a valid number"})
            return

        product_id = str(uuid.uuid4())
        product_data = {
            "id": product_id,
            "shop_id": shop_id,
            "name": name,
            "price": price,
            "old_price": old_price,
            "image_url": image_url,
            "badge": badge,
            "brand": brand,
            "category": category,
            "description": description,
            "stock": stock,
            "variants": variants
        }

        if db:
            try:
                db.collection("products").document(product_id).set(product_data)
                send_json_response(handler, 201, {"message": "Product added", "product": product_data})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            mock_db["products"].append(product_data)
            send_json_response(handler, 201, {"message": "Mock Product added", "product": product_data})

    @staticmethod
    def get_products(handler):
        path = getattr(handler, "path", "") or ""
        shop_id = parse_qs(urlparse(path).query).get("shop_id", [None])[0] if "?" in path else None

        if db:
            try:
                products_ref = db.collection("products")
                if shop_id:
                    docs = products_ref.where("shop_id", "==", shop_id).stream()
                else:
                    docs = products_ref.stream()
                products = [doc.to_dict() for doc in docs]
                send_json_response(handler, 200, {"products": products})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            products = mock_db["products"]
            if shop_id:
                products = [p for p in products if p.get("shop_id") == shop_id]
            send_json_response(handler, 200, {"products": products})

    @staticmethod
    def get_products_for_shop(shop_id):
        if db:
            products_ref = db.collection("products")
            query = products_ref.where("shop_id", "==", shop_id)
            docs = query.stream()
            return [doc.to_dict() for doc in docs]
        else:
            return [p for p in mock_db["products"] if p["shop_id"] == shop_id]

    @staticmethod
    def add_demo_products(shop_id):
        demos = [
            {
                "id": str(uuid.uuid4()), "shop_id": shop_id, "name": "Earth Element - Graphic Tee", "price": 380.00, "old_price": 450.00,
                "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=600&auto=format&fit=crop", "badge": "stolen",
                "category": "Polo Tshirt", "brand": "ZeroBuild", "stock": 15, "variants": ["S", "M", "L", "XL"], "description": "100% combed cotton breathable graphic t-shirt."
            },
            {
                "id": str(uuid.uuid4()), "shop_id": shop_id, "name": "SPIDERMAN - Superhero Tshirt", "price": 380.00, "old_price": 450.00,
                "image_url": "https://images.unsplash.com/photo-1562157873-818bc0726f68?q=80&w=600&auto=format&fit=crop", "badge": "stolen",
                "category": "Polo Tshirt", "brand": "ZeroBuild", "stock": 12, "variants": ["M", "L", "XL"], "description": "Bold superhero edition streetwear tee with durable print."
            },
            {
                "id": str(uuid.uuid4()), "shop_id": shop_id, "name": "Naruto- Anime Tshirt", "price": 380.00, "old_price": 450.00,
                "image_url": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?q=80&w=600&auto=format&fit=crop", "badge": "stolen",
                "category": "Pant", "brand": "ZeroBuild", "stock": 8, "variants": ["S", "M", "L"], "description": "Limited edition anime drop crafted for everyday comfort."
            },
            {
                "id": str(uuid.uuid4()), "shop_id": shop_id, "name": "BANGLADESH Printed TSHIRT", "price": 380.00, "old_price": 450.00,
                "image_url": "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?q=80&w=600&auto=format&fit=crop", "badge": "stolen",
                "category": "Baggy Pant", "brand": "ZeroBuild", "stock": 20, "variants": ["S", "M", "L", "XL"], "description": "Signature pride edition tee with soft-touch fabric."
            }
        ]
        if db:
            for p in demos:
                db.collection("products").document(p["id"]).set(p)
        else:
            mock_db["products"].extend(demos)

    @staticmethod
    def update_product(handler, product_id):
        body = parse_request_body(handler)
        if db:
            try:
                doc_ref = db.collection("products").document(product_id)
                if not doc_ref.get().exists:
                    send_json_response(handler, 404, {"error": "Product not found"})
                    return
                doc_ref.update(body)
                send_json_response(handler, 200, {"message": "Product updated"})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            for p in mock_db["products"]:
                if p["id"] == product_id:
                    p.update(body)
                    send_json_response(handler, 200, {"message": "Product updated"})
                    return
            send_json_response(handler, 404, {"error": "Product not found"})

    @staticmethod
    def adjust_stock(handler, product_id):
        from controllers.auth_controller import require_feature
        if not require_feature(handler, "inventory_variants"):
            return
        body = parse_request_body(handler)
        try:
            delta = int(body.get("delta", 0))
        except (TypeError, ValueError):
            send_json_response(handler, 400, {"error": "delta must be an integer"})
            return

        if db:
            try:
                doc_ref = db.collection("products").document(product_id)
                doc = doc_ref.get()
                if not doc.exists:
                    send_json_response(handler, 404, {"error": "Product not found"})
                    return
                current = int(doc.to_dict().get("stock", 10))
                new_stock = max(0, current + delta)
                doc_ref.update({"stock": new_stock})
                send_json_response(handler, 200, {"message": "Stock updated", "stock": new_stock})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            for p in mock_db["products"]:
                if p["id"] == product_id:
                    current = int(p.get("stock", 10))
                    p["stock"] = max(0, current + delta)
                    send_json_response(handler, 200, {"message": "Stock updated", "stock": p["stock"]})
                    return
            send_json_response(handler, 404, {"error": "Product not found"})

    @staticmethod
    def delete_product(handler, product_id):
        if db:
            try:
                db.collection("products").document(product_id).delete()
                send_json_response(handler, 200, {"message": "Product deleted"})
            except Exception as e:
                send_json_response(handler, 500, {"error": str(e)})
        else:
            mock_db["products"] = [p for p in mock_db["products"] if p["id"] != product_id]
            send_json_response(handler, 200, {"message": "Product deleted"})


# Module-level function aliases for backward compatibility
create_product = ProductController.create_product
get_products = ProductController.get_products
get_products_for_shop = ProductController.get_products_for_shop
add_demo_products = ProductController.add_demo_products
update_product = ProductController.update_product
adjust_stock = ProductController.adjust_stock
delete_product = ProductController.delete_product
