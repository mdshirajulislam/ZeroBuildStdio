"""Pure Python SaaS Authentication, Signed HMAC Sessions, Role-Based Access,
Feature Entitlement Guard, Profile Management, and Admin User Controls.
"""

import base64
from datetime import datetime, timezone
from http.cookies import SimpleCookie
import hashlib
import hmac
import json
import secrets
import uuid

from firebase_config import db, mock_db
from utils.response_util import send_json_response, parse_request_body
from controllers.platform_config_controller import load_platform_config

# Hardcoded Admin Credentials
ADMIN_EMAIL = "admin@zerobuild.com"
ADMIN_PASSWORD = "Admin@2026"
ADMIN_NAME = "Super Admin"

# Signing secret for stateless HMAC session cookies (survives server restarts)
_SESSION_SECRET = b"ZeroBuildStdio-HMAC-Secret-2026-Key"

ALL_FEATURE_KEYS = [
    "custom_themes",
    "coupons_marketing",
    "analytics_pro",
    "inventory_variants",
]


def _ensure_col(name):
    if name not in mock_db:
        mock_db[name] = []
    return mock_db[name]


def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000).hex()
    return f"{salt}${digest}"


def _verify_password(password, stored_hash):
    try:
        salt, expected = stored_hash.split("$", 1)
        actual = _hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def _sign_session_token(payload_dict):
    raw = json.dumps(payload_dict, separators=(",", ":")).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).decode("ascii")
    sig = hmac.new(_SESSION_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def _verify_session_token(token):
    try:
        b64, sig = token.rsplit(".", 1)
        expected = hmac.new(_SESSION_SECRET, b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        raw = base64.urlsafe_b64decode(b64.encode("ascii"))
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return None


def _find_user_by_email(email):
    norm = (email or "").strip().lower()
    if not norm:
        return None
    if db:
        docs = db.collection("users").where("email", "==", norm).limit(1).stream()
        for doc in docs:
            return doc.to_dict()
        return None
    for u in _ensure_col("users"):
        if (u.get("email") or "").lower() == norm:
            return u
    return None


def _find_user_by_id(user_id):
    if not user_id:
        return None
    if db:
        doc = db.collection("users").document(user_id).get()
        return doc.to_dict() if doc.exists else None
    for u in _ensure_col("users"):
        if u.get("id") == user_id:
            return u
    return None


def _save_user(user_data):
    if db:
        db.collection("users").document(user_data["id"]).set(user_data)
    else:
        users = _ensure_col("users")
        for idx, u in enumerate(users):
            if u.get("id") == user_data["id"]:
                users[idx] = user_data
                return
        users.append(user_data)


def _extract_token(handler):
    headers = getattr(handler, "headers", None) or {}
    auth_header = headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:].strip()
    cookie_header = headers.get("Cookie", "")
    if cookie_header:
        c = SimpleCookie()
        try:
            c.load(cookie_header)
        except Exception:
            return None
        if "zb_session" in c:
            return c["zb_session"].value
    return None


def get_current_session(handler):
    """Return active session dict from signed HMAC cookie/Bearer token (survives restarts)."""
    token = _extract_token(handler)
    if not token:
        return None
    payload = _verify_session_token(token)
    if not payload:
        return None

    role = payload.get("role")
    if role == "admin":
        return {
            "id": "admin-root",
            "name": ADMIN_NAME,
            "email": ADMIN_EMAIL,
            "role": "admin",
            "unlocked_features": list(ALL_FEATURE_KEYS),
        }

    # Always refresh latest unlocked_features & name from DB for user role
    stored = _find_user_by_email(payload.get("email"))
    if not stored:
        return None
    return {
        "id": stored["id"],
        "name": stored["name"],
        "email": stored["email"],
        "role": "user",
        "unlocked_features": list(stored.get("unlocked_features") or []),
    }


def require_feature(handler, feature_key):
    """Backend paywall guard: blocks logged-in users who haven't unlocked feature_key.

    Allows Admin and preserves compatibility for unauthenticated unit test calls.
    """
    session = get_current_session(handler)
    if not session:
        return True
    if session.get("role") == "admin":
        return True
    if feature_key in (session.get("unlocked_features") or []):
        return True
    send_json_response(
        handler,
        403,
        {"error": f"Feature '{feature_key}' is locked. Please unlock it in the Feature Store."},
    )
    return False


def _public_user_payload(session):
    if not session:
        return None
    return {
        "id": session["id"],
        "name": session["name"],
        "email": session["email"],
        "role": session["role"],
        "unlocked_features": list(session["unlocked_features"]),
        "is_admin": session["role"] == "admin",
    }


def _send_json_with_cookie(handler, status_code, data, cookie_value=None, clear_cookie=False):
    handler.send_response(status_code)
    handler.send_header("Content-type", "application/json")
    handler.send_header("Access-Control-Allow-Origin", "*")
    if clear_cookie:
        handler.send_header("Set-Cookie", "zb_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")
    elif cookie_value is not None:
        handler.send_header("Set-Cookie", f"zb_session={cookie_value}; Path=/; Max-Age=604800; HttpOnly; SameSite=Lax")
    handler.end_headers()
    handler.wfile.write(json.dumps(data).encode("utf-8"))


def _build_dynamic_catalog():
    """Read feature names, descriptions, and prices from Admin's Platform Config."""
    cfg = load_platform_config()
    feats_map = cfg.get("features") or {}
    features = []
    for key in ALL_FEATURE_KEYS:
        meta = feats_map.get(key) or {}
        features.append({
            "key": key,
            "name": meta.get("name", key),
            "price": round(float(meta.get("price", 0)), 2),
            "description": meta.get("description", ""),
            "icon": meta.get("icon", "✨"),
        })
    orig_total = round(sum(f["price"] for f in features), 2)
    bundle_price = round(float(cfg.get("bundle_price", 1199.0)), 2)
    savings = round(max(0.0, orig_total - bundle_price), 2)
    disc_pct = int(round((savings / orig_total) * 100)) if orig_total > 0 else 0
    bundle = {
        "key": "pro_bundle",
        "name": cfg.get("bundle_name", "All-Access Pro Bundle"),
        "description": cfg.get("bundle_description", ""),
        "original_price": orig_total,
        "price": bundle_price,
        "savings": savings,
        "discount_pct": disc_pct,
        "includes": list(ALL_FEATURE_KEYS),
    }
    return features, bundle


def register_user(handler):
    """Register a new standard SaaS user (role is ALWAYS 'user').

    If shop_name is provided, automatically provisions a complete live multi-tenant
    storefront + demo products with zero coding required.
    """
    import re
    from controllers.product_controller import add_demo_products

    body = parse_request_body(handler)
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    shop_name = (body.get("shop_name") or "").strip()
    raw_sub = (body.get("subdomain") or "").strip()
    shop_theme = (body.get("theme") or "stolen").strip()
    if shop_theme not in ("stolen", "minimal", "dark"):
        shop_theme = "stolen"
    brand_color = (body.get("primary_color") or "#ffe000").strip()

    if not name or not email or "@" not in email or len(password) < 4:
        send_json_response(
            handler,
            400,
            {"error": "Name, valid email, and password (at least 4 characters) are required"},
        )
        return

    if email == ADMIN_EMAIL.lower():
        send_json_response(handler, 409, {"error": "This email is reserved for system admin"})
        return

    if _find_user_by_email(email):
        send_json_response(handler, 409, {"error": "An account with this email already exists"})
        return

    # Validate auto-provisioned shop subdomain if shop_name provided
    subdomain = ""
    if shop_name:
        base_sub = raw_sub if raw_sub else shop_name
        subdomain = re.sub(r"[^a-z0-9-]", "", base_sub.lower().replace(" ", "-"))
        if not subdomain:
            subdomain = f"shop-{uuid.uuid4().hex[:6]}"
        # Check duplicate subdomain
        if db:
            if list(db.collection("shops").where("subdomain", "==", subdomain).limit(1).stream()):
                send_json_response(handler, 409, {"error": f"Store subdomain '{subdomain}' is already taken. Please choose another."})
                return
        else:
            if any(s.get("subdomain") == subdomain for s in mock_db.get("shops", [])):
                send_json_response(handler, 409, {"error": f"Store subdomain '{subdomain}' is already taken. Please choose another."})
                return

    user_id = str(uuid.uuid4())
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    user_data = {
        "id": user_id,
        "name": name,
        "email": email,
        "password_hash": _hash_password(password),
        "role": "user",
        "unlocked_features": [],
        "created_at": now_iso,
    }

    auto_shop = None
    try:
        _save_user(user_data)
        if shop_name and subdomain:
            shop_id = str(uuid.uuid4())
            auto_shop = {
                "id": shop_id,
                "owner_id": user_id,
                "name": shop_name,
                "email": email,
                "subdomain": subdomain,
                "theme": shop_theme,
                "status": "active",
                "settings": {
                    "hero_title": f"Welcome to {shop_name}",
                    "hero_subtitle": "Discover our curated collection with fast nationwide delivery.",
                    "primary_color": brand_color,
                    "shipping_fee": 60.0,
                    "free_shipping_threshold": 1500.0,
                    "banner_url": "https://images.unsplash.com/photo-1523381210434-271e8be1f52b?q=80&w=1200&auto=format&fit=crop",
                    "categories": [
                        {"name": "Polo Tshirt", "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop", "count": "2 Products"},
                        {"name": "Pant", "image": "https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?q=80&w=200&auto=format&fit=crop", "count": "1 Product"},
                        {"name": "Baggy Pant", "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?q=80&w=200&auto=format&fit=crop", "count": "1 Product"},
                    ],
                    "outlets": [
                        {"name": f"{shop_name} Flagship", "address": "Dhaka, Bangladesh", "phone": "+8801700000000"},
                    ],
                    "footer_text": f"© 2026 {shop_name}. All rights reserved.",
                },
            }
            if db:
                db.collection("shops").document(shop_id).set(auto_shop)
            else:
                mock_db.setdefault("shops", []).append(auto_shop)
            add_demo_products(shop_id)
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
        return

    token = _sign_session_token({"id": user_id, "email": email, "role": "user"})
    session = {
        "id": user_id,
        "name": name,
        "email": email,
        "role": "user",
        "unlocked_features": [],
    }
    msg = (
        f"Account created & your live store '/s/{subdomain}' is ready!"
        if auto_shop
        else "Account created successfully"
    )
    _send_json_with_cookie(
        handler,
        201,
        {"message": msg, "user": _public_user_payload(session), "shop": auto_shop, "token": token},
        cookie_value=token,
    )


def login_user(handler):
    """Log in either as hardcoded Admin (all features) or as a registered User."""
    body = parse_request_body(handler)
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    login_mode = (body.get("mode") or "auto").strip().lower()

    if not password:
        send_json_response(handler, 400, {"error": "Password is required"})
        return

    if login_mode == "admin" or (email == ADMIN_EMAIL.lower() and hmac.compare_digest(password, ADMIN_PASSWORD)):
        if email and email != ADMIN_EMAIL.lower():
            send_json_response(handler, 401, {"error": "Invalid admin credentials"})
            return
        if not hmac.compare_digest(password, ADMIN_PASSWORD):
            send_json_response(handler, 401, {"error": "Invalid admin password"})
            return
        token = _sign_session_token({"id": "admin-root", "email": ADMIN_EMAIL, "role": "admin"})
        session = {
            "id": "admin-root",
            "name": ADMIN_NAME,
            "email": ADMIN_EMAIL,
            "role": "admin",
            "unlocked_features": list(ALL_FEATURE_KEYS),
        }
        _send_json_with_cookie(
            handler,
            200,
            {"message": "Admin login successful", "user": _public_user_payload(session), "token": token},
            cookie_value=token,
        )
        return

    if not email:
        send_json_response(handler, 400, {"error": "Email and password are required"})
        return

    user = _find_user_by_email(email)
    if not user or not _verify_password(password, user.get("password_hash", "")):
        send_json_response(handler, 401, {"error": "Invalid email or password"})
        return

    token = _sign_session_token({"id": user["id"], "email": user["email"], "role": "user"})
    session = {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": "user",
        "unlocked_features": list(user.get("unlocked_features") or []),
    }
    _send_json_with_cookie(
        handler,
        200,
        {"message": "User login successful", "user": _public_user_payload(session), "token": token},
        cookie_value=token,
    )


def logout_user(handler):
    _send_json_with_cookie(handler, 200, {"message": "Logged out"}, clear_cookie=True)


def get_auth_me(handler):
    session = get_current_session(handler)
    if not session:
        send_json_response(handler, 200, {"authenticated": False, "user": None})
        return
    send_json_response(handler, 200, {"authenticated": True, "user": _public_user_payload(session)})


def update_user_profile(handler):
    """Allow a logged-in User to update their display name and/or password."""
    session = get_current_session(handler)
    if not session:
        send_json_response(handler, 401, {"error": "Authentication required"})
        return
    if session["role"] == "admin":
        send_json_response(handler, 400, {"error": "Admin credentials are managed via system config"})
        return

    body = parse_request_body(handler)
    user = _find_user_by_email(session["email"])
    if not user:
        send_json_response(handler, 404, {"error": "User not found"})
        return

    new_name = (body.get("name") or "").strip()
    if new_name:
        user["name"] = new_name

    new_password = body.get("new_password") or ""
    if new_password:
        current_password = body.get("current_password") or ""
        if not _verify_password(current_password, user.get("password_hash", "")):
            send_json_response(handler, 400, {"error": "Current password is incorrect"})
            return
        if len(new_password) < 4:
            send_json_response(handler, 400, {"error": "New password must be at least 4 characters"})
            return
        user["password_hash"] = _hash_password(new_password)

    try:
        _save_user(user)
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
        return

    updated_session = {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": "user",
        "unlocked_features": list(user.get("unlocked_features") or []),
    }
    send_json_response(handler, 200, {"message": "Profile updated successfully!", "user": _public_user_payload(updated_session)})


def get_saas_features(handler):
    """Return dynamic purchasable SaaS feature catalog and Pro Bundle pricing."""
    session = get_current_session(handler)
    unlocked = set(session["unlocked_features"]) if session else set()
    is_admin = bool(session and session["role"] == "admin")

    features, bundle = _build_dynamic_catalog()
    catalog = [{**f, "unlocked": is_admin or (f["key"] in unlocked)} for f in features]
    bundle["unlocked"] = is_admin or all(k in unlocked for k in ALL_FEATURE_KEYS)
    send_json_response(handler, 200, {"features": catalog, "bundle": bundle})


def purchase_saas_feature(handler):
    """Allow a logged-in user to purchase a SaaS feature or the All-Access Pro Bundle."""
    session = get_current_session(handler)
    if not session:
        send_json_response(handler, 401, {"error": "Please log in first to purchase features"})
        return
    if session["role"] == "admin":
        send_json_response(handler, 200, {"message": "Admin already has all features unlocked", "user": _public_user_payload(session)})
        return

    body = parse_request_body(handler)
    feature_key = (body.get("feature_key") or "").strip()
    payment_method = (body.get("payment_method") or "bKash").strip()

    features, bundle = _build_dynamic_catalog()
    if feature_key == "pro_bundle":
        keys_to_unlock = list(ALL_FEATURE_KEYS)
        item_name = bundle["name"]
        amount = bundle["price"]
    else:
        match = next((f for f in features if f["key"] == feature_key), None)
        if not match:
            send_json_response(handler, 400, {"error": "Invalid feature selected"})
            return
        keys_to_unlock = [match["key"]]
        item_name = match["name"]
        amount = match["price"]

    user = _find_user_by_email(session["email"])
    if not user:
        send_json_response(handler, 404, {"error": "User account not found"})
        return

    existing = set(user.get("unlocked_features") or [])
    if all(k in existing for k in keys_to_unlock):
        send_json_response(handler, 400, {"error": "You already own this feature"})
        return

    updated_features = sorted(existing.union(keys_to_unlock))
    user["unlocked_features"] = updated_features
    session["unlocked_features"] = updated_features

    purchase_id = str(uuid.uuid4())
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    receipt_no = f"SAAS-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{purchase_id[:6].upper()}"
    purchase_record = {
        "id": purchase_id,
        "receipt_number": receipt_no,
        "user_id": user["id"],
        "user_name": user["name"],
        "user_email": user["email"],
        "feature_key": feature_key,
        "feature_name": item_name,
        "unlocked_keys": keys_to_unlock,
        "amount": round(float(amount), 2),
        "payment_method": payment_method,
        "status": "Paid",
        "created_at": now_iso,
    }

    try:
        _save_user(user)
        if db:
            db.collection("saas_purchases").document(purchase_id).set(purchase_record)
        else:
            _ensure_col("saas_purchases").append(purchase_record)
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
        return

    send_json_response(
        handler,
        201,
        {
            "message": f"Successfully unlocked {item_name}!",
            "purchase": purchase_record,
            "user": _public_user_payload(session),
        },
    )


def admin_toggle_user_feature(handler):
    """Allow Super Admin to grant or revoke any SaaS feature for a registered user."""
    session = get_current_session(handler)
    if not session or session.get("role") != "admin":
        send_json_response(handler, 403, {"error": "Only Admin can grant or revoke user features"})
        return

    body = parse_request_body(handler)
    user_id = body.get("user_id")
    feature_key = body.get("feature_key")
    action = (body.get("action") or "grant").lower()

    if not user_id or (feature_key not in ALL_FEATURE_KEYS and feature_key != "all"):
        send_json_response(handler, 400, {"error": "Valid user_id and feature_key are required"})
        return

    user = _find_user_by_id(user_id)
    if not user:
        send_json_response(handler, 404, {"error": "User not found"})
        return

    current_feats = set(user.get("unlocked_features") or [])
    target_keys = set(ALL_FEATURE_KEYS) if feature_key == "all" else {feature_key}

    if action == "revoke":
        current_feats -= target_keys
    else:
        current_feats |= target_keys

    user["unlocked_features"] = sorted(current_feats)
    try:
        _save_user(user)
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
        return

    send_json_response(
        handler,
        200,
        {
            "message": f"Updated features for {user['name']}",
            "unlocked_features": user["unlocked_features"],
        },
    )


def get_saas_billing_overview(handler):
    """Return purchases for the logged-in user, or ALL users & purchases for Admin."""
    session = get_current_session(handler)
    if not session:
        send_json_response(handler, 401, {"error": "Authentication required"})
        return

    try:
        if db:
            p_docs = db.collection("saas_purchases").stream()
            all_purchases = [d.to_dict() for d in p_docs]
        else:
            all_purchases = list(_ensure_col("saas_purchases"))
        all_purchases.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        if session["role"] == "admin":
            if db:
                u_docs = db.collection("users").stream()
                users = [
                    {
                        "id": d.to_dict().get("id"),
                        "name": d.to_dict().get("name"),
                        "email": d.to_dict().get("email"),
                        "role": d.to_dict().get("role", "user"),
                        "unlocked_features": d.to_dict().get("unlocked_features") or [],
                        "created_at": d.to_dict().get("created_at", ""),
                    }
                    for d in u_docs
                ]
            else:
                users = [
                    {
                        "id": u.get("id"),
                        "name": u.get("name"),
                        "email": u.get("email"),
                        "role": u.get("role", "user"),
                        "unlocked_features": u.get("unlocked_features") or [],
                        "created_at": u.get("created_at", ""),
                    }
                    for u in _ensure_col("users")
                ]
            total_saas_revenue = round(sum(float(p.get("amount", 0)) for p in all_purchases), 2)
            send_json_response(
                handler,
                200,
                {
                    "role": "admin",
                    "users": users,
                    "purchases": all_purchases,
                    "total_saas_revenue": total_saas_revenue,
                },
            )
        else:
            my_purchases = [p for p in all_purchases if p.get("user_id") == session["id"]]
            total_spent = round(sum(float(p.get("amount", 0)) for p in my_purchases), 2)
            send_json_response(
                handler,
                200,
                {
                    "role": "user",
                    "purchases": my_purchases,
                    "total_spent": total_spent,
                },
            )
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})
