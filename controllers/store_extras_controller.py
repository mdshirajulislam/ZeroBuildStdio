"""Python controller for Coupons, Product Reviews, Newsletter Subscribers,
Printable Order Invoices, and Pure-Python CSV Exports.
"""

import csv
import html as html_lib
import io
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs

from firebase_config import db, mock_db
from utils.response_util import send_json_response, parse_request_body
from utils.calculator import calculate_product_rating


def _ensure_collection(name):
    if name not in mock_db:
        mock_db[name] = []
    return mock_db[name]


def _query_params(handler):
    path = getattr(handler, "path", "") or ""
    return parse_qs(urlparse(path).query)


def _esc(val):
    return html_lib.escape(str(val or ""), quote=True)


# ==============================================================================
# COUPONS
# ==============================================================================
def find_coupon_by_code(shop_id, code):
    """Look up a coupon by code (case-insensitive) for a given shop."""
    norm = (code or "").strip().upper()
    if not norm:
        return None
    if db:
        docs = db.collection("coupons").where("code", "==", norm).stream()
        for doc in docs:
            c = doc.to_dict()
            if not shop_id or c.get("shop_id") == shop_id:
                return c
        return None
    for c in _ensure_collection("coupons"):
        if (c.get("code") or "").upper() == norm and (not shop_id or c.get("shop_id") == shop_id):
            return c
    return None


def get_coupons(handler):
    shop_id = _query_params(handler).get("shop_id", [None])[0]
    try:
        if db:
            ref = db.collection("coupons")
            docs = ref.where("shop_id", "==", shop_id).stream() if shop_id else ref.stream()
            coupons = [d.to_dict() for d in docs]
        else:
            coupons = list(_ensure_collection("coupons"))
            if shop_id:
                coupons = [c for c in coupons if c.get("shop_id") == shop_id]
        send_json_response(handler, 200, {"coupons": coupons})
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})


def create_coupon(handler):
    from controllers.auth_controller import require_feature
    if not require_feature(handler, "coupons_marketing"):
        return
    body = parse_request_body(handler)
    shop_id = body.get("shop_id")
    code = (body.get("code") or "").strip().upper()
    ctype = (body.get("type") or "percent").strip().lower()
    raw_val = body.get("value")
    raw_min = body.get("min_order", 0)

    if not shop_id or not code or raw_val in (None, ""):
        send_json_response(handler, 400, {"error": "shop_id, code, and value are required"})
        return
    if ctype not in ("percent", "fixed"):
        send_json_response(handler, 400, {"error": "Coupon type must be 'percent' or 'fixed'"})
        return
    try:
        val = float(raw_val)
        min_order = max(0.0, float(raw_min or 0))
    except (TypeError, ValueError):
        send_json_response(handler, 400, {"error": "Coupon value and min_order must be numbers"})
        return
    if val <= 0 or (ctype == "percent" and val > 100):
        send_json_response(handler, 400, {"error": "Invalid coupon discount value"})
        return
    if find_coupon_by_code(shop_id, code):
        send_json_response(handler, 409, {"error": f"Coupon code '{code}' already exists"})
        return

    coupon_id = str(uuid.uuid4())
    coupon_data = {
        "id": coupon_id,
        "shop_id": shop_id,
        "code": code,
        "type": ctype,
        "value": round(val, 2),
        "min_order": round(min_order, 2),
        "active": True,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    if db:
        try:
            db.collection("coupons").document(coupon_id).set(coupon_data)
            send_json_response(handler, 201, {"message": "Coupon created", "coupon": coupon_data})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})
    else:
        _ensure_collection("coupons").append(coupon_data)
        send_json_response(handler, 201, {"message": "Coupon created", "coupon": coupon_data})


def delete_coupon(handler, coupon_id):
    from controllers.auth_controller import require_feature
    if not require_feature(handler, "coupons_marketing"):
        return
    if db:
        try:
            db.collection("coupons").document(coupon_id).delete()
            send_json_response(handler, 200, {"message": "Coupon deleted"})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})
    else:
        mock_db["coupons"] = [c for c in _ensure_collection("coupons") if c.get("id") != coupon_id]
        send_json_response(handler, 200, {"message": "Coupon deleted"})


# ==============================================================================
# PRODUCT REVIEWS & DYNAMIC RATINGS
# ==============================================================================
def get_reviews_list(shop_id=None, product_id=None):
    if db:
        ref = db.collection("reviews")
        if product_id:
            docs = ref.where("product_id", "==", product_id).stream()
        elif shop_id:
            docs = ref.where("shop_id", "==", shop_id).stream()
        else:
            docs = ref.stream()
        reviews = [d.to_dict() for d in docs]
    else:
        reviews = list(_ensure_collection("reviews"))
        if product_id:
            reviews = [r for r in reviews if r.get("product_id") == product_id]
        elif shop_id:
            reviews = [r for r in reviews if r.get("shop_id") == shop_id]
    reviews.sort(key=lambda r: r.get("created_at", ""), reverse=True)
    return reviews


def get_reviews(handler):
    params = _query_params(handler)
    product_id = params.get("product_id", [None])[0]
    shop_id = params.get("shop_id", [None])[0]
    try:
        reviews = get_reviews_list(shop_id=shop_id, product_id=product_id)
        summary = calculate_product_rating(reviews)
        send_json_response(handler, 200, {"reviews": reviews, "summary": summary})
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})


def create_review(handler):
    body = parse_request_body(handler)
    shop_id = body.get("shop_id")
    product_id = body.get("product_id")
    customer_name = (body.get("customer_name") or "").strip()
    comment = (body.get("comment") or "").strip()
    try:
        rating = int(body.get("rating", 5))
    except (TypeError, ValueError):
        rating = 0

    if not shop_id or not product_id or not customer_name or rating < 1 or rating > 5:
        send_json_response(
            handler,
            400,
            {"error": "shop_id, product_id, customer_name, and rating (1-5) are required"},
        )
        return

    review_id = str(uuid.uuid4())
    review_data = {
        "id": review_id,
        "shop_id": shop_id,
        "product_id": product_id,
        "customer_name": customer_name,
        "rating": rating,
        "comment": comment,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    if db:
        try:
            db.collection("reviews").document(review_id).set(review_data)
            send_json_response(handler, 201, {"message": "Review submitted", "review": review_data})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})
    else:
        _ensure_collection("reviews").append(review_data)
        send_json_response(handler, 201, {"message": "Review submitted", "review": review_data})


# ==============================================================================
# NEWSLETTER SUBSCRIBERS
# ==============================================================================
def get_subscribers(handler):
    from controllers.auth_controller import require_feature
    if not require_feature(handler, "coupons_marketing"):
        return
    shop_id = _query_params(handler).get("shop_id", [None])[0]
    try:
        if db:
            ref = db.collection("subscribers")
            docs = ref.where("shop_id", "==", shop_id).stream() if shop_id else ref.stream()
            subs = [d.to_dict() for d in docs]
        else:
            subs = list(_ensure_collection("subscribers"))
            if shop_id:
                subs = [s for s in subs if s.get("shop_id") == shop_id]
        subs.sort(key=lambda s: s.get("created_at", ""), reverse=True)
        send_json_response(handler, 200, {"subscribers": subs})
    except Exception as e:
        send_json_response(handler, 500, {"error": str(e)})


def create_subscriber(handler):
    body = parse_request_body(handler)
    shop_id = body.get("shop_id")
    email = (body.get("email") or "").strip().lower()
    if not shop_id or not email or "@" not in email:
        send_json_response(handler, 400, {"error": "Valid shop_id and email are required"})
        return

    sub_id = str(uuid.uuid4())
    sub_data = {
        "id": sub_id,
        "shop_id": shop_id,
        "email": email,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
    if db:
        try:
            existing = list(
                db.collection("subscribers")
                .where("shop_id", "==", shop_id)
                .where("email", "==", email)
                .limit(1)
                .stream()
            )
            if existing:
                send_json_response(handler, 200, {"message": "Already subscribed", "subscriber": existing[0].to_dict()})
                return
            db.collection("subscribers").document(sub_id).set(sub_data)
            send_json_response(handler, 201, {"message": "Subscribed successfully", "subscriber": sub_data})
        except Exception as e:
            send_json_response(handler, 500, {"error": str(e)})
    else:
        for s in _ensure_collection("subscribers"):
            if s.get("shop_id") == shop_id and s.get("email") == email:
                send_json_response(handler, 200, {"message": "Already subscribed", "subscriber": s})
                return
        _ensure_collection("subscribers").append(sub_data)
        send_json_response(handler, 201, {"message": "Subscribed successfully", "subscriber": sub_data})


# ==============================================================================
# PRINTABLE ORDER INVOICE (PURE PYTHON SSR)
# ==============================================================================
def render_order_invoice_page(handler, order_id):
    order = None
    if db:
        doc = db.collection("orders").document(order_id).get()
        order = doc.to_dict() if doc.exists else None
    else:
        for o in _ensure_collection("orders"):
            if o.get("id") == order_id:
                order = o
                break

    if not order:
        send_json_response(handler, 404, {"error": "Order not found"})
        return

    shop_name = "ZeroBuildStdio Store"
    shop_email = ""
    shop_subdomain = ""
    shop_address = ""
    shop_phone = ""
    brand_accent = "#7c3aed"
    shop_id = order.get("shop_id")
    sdata = None
    if shop_id:
        if db:
            sdoc = db.collection("shops").document(shop_id).get()
            if sdoc.exists:
                sdata = sdoc.to_dict()
        else:
            for s in mock_db.get("shops", []):
                if s.get("id") == shop_id:
                    sdata = s
                    break
    if sdata:
        shop_name = sdata.get("name", shop_name)
        shop_email = sdata.get("email", "")
        shop_subdomain = sdata.get("subdomain", "")
        st = sdata.get("settings") or {}
        if st.get("primary_color"):
            brand_accent = st.get("primary_color")
        outlets = st.get("outlets") or []
        if outlets and isinstance(outlets[0], dict):
            shop_address = outlets[0].get("address", "")
            shop_phone = outlets[0].get("phone", "")

    status = order.get("status", "Pending")
    status_styles = {
        "Pending": ("#fef3c7", "#92400e", "#f59e0b"),
        "Confirmed": ("#dbeafe", "#1e40af", "#3b82f6"),
        "Shipped": ("#ede9fe", "#5b21b6", "#8b5cf6"),
        "Delivered": ("#dcfce7", "#166534", "#10b981"),
        "Cancelled": ("#fee2e2", "#991b1b", "#ef4444"),
    }
    st_bg, st_fg, st_dot = status_styles.get(status, ("#f1f5f9", "#334155", "#64748b"))

    rows_html = ""
    for idx, item in enumerate(order.get("items", []), start=1):
        variant_pill = (
            f"<span class='variant-pill'>{_esc(item.get('variant'))}</span>"
            if item.get("variant")
            else ""
        )
        img_url = item.get("image_url") or ""
        thumb_html = (
            f"<img src='{_esc(img_url)}' class='item-thumb' alt='' onerror=\"this.style.display='none'\">"
            if img_url
            else "<div class='item-thumb-placeholder'>📦</div>"
        )
        unit_price = float(item.get("price", 0))
        old_price = item.get("old_price")
        unit_html = f"৳{unit_price:.2f}"
        if old_price not in (None, "") and float(old_price) > unit_price:
            unit_html = (
                f"<span class='old-unit'>৳{float(old_price):.2f}</span> "
                f"<strong>৳{unit_price:.2f}</strong>"
            )
        rows_html += (
            f"<tr>"
            f"<td style='color:#94a3b8;font-weight:600;width:36px;'>{idx:02d}</td>"
            f"<td><div class='item-cell'>{thumb_html}<div><div class='item-name'>{_esc(item.get('name'))}</div>{variant_pill}</div></div></td>"
            f"<td class='num'>{unit_html}</td>"
            f"<td class='num' style='text-align:center;'>{int(item.get('quantity', 1))}</td>"
            f"<td class='num' style='font-weight:700;color:#0f172a;'>৳{float(item.get('line_total', 0)):.2f}</td>"
            f"</tr>"
        )

    subtotal_val = float(order.get("subtotal", 0))
    coupon_disc = float(order.get("coupon_discount") or 0)
    total_savings = float(order.get("total_savings") or 0)
    shipping_val = float(order.get("shipping", 0))
    grand_total = float(order.get("grand_total", 0))
    item_count = int(order.get("item_count") or sum(int(i.get("quantity", 1)) for i in order.get("items", [])))

    savings_row = ""
    if total_savings > 0:
        savings_row = (
            f"<div class='sum-row' style='color:#16a34a;'>"
            f"<span>Total Savings</span><span class='num'>-৳{total_savings:.2f}</span></div>"
        )

    coupon_row = ""
    if coupon_disc > 0:
        coupon_row = (
            f"<div class='sum-row' style='color:#7c3aed;'>"
            f"<span>Promo Coupon ({_esc(order.get('coupon_code'))})</span>"
            f"<span class='num'>-৳{coupon_disc:.2f}</span></div>"
        )

    shipping_txt = "<span style='color:#16a34a;font-weight:700;'>FREE</span>" if shipping_val == 0 else f"৳{shipping_val:.2f}"
    shop_initial = _esc((shop_name.strip()[:1] or "Z").upper())
    notes_html = (
        f"<div class='note-box'><strong>Delivery Instructions:</strong> {_esc(order.get('customer_notes'))}</div>"
        if order.get("customer_notes")
        else ""
    )

    params = _query_params(handler)
    is_embed = params.get("embed", ["0"])[0] == "1"
    toolbar_html = "" if is_embed else f"""  <div class="toolbar no-print">
    <div class="toolbar-left">🧾 Official Invoice • <span style="font-family:monospace;color:#0f172a;">{_esc(order.get('order_number'))}</span></div>
    <div class="toolbar-actions">
      <button type="button" class="btn-print" onclick="window.print()">🖨️ Print / Save PDF</button>
      <button type="button" class="btn-close" onclick="window.close()">Close</button>
    </div>
  </div>"""
    body_pad = "16px 12px 24px" if is_embed else "24px 16px 48px"

    invoice_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Invoice {_esc(order.get('order_number'))} — {_esc(shop_name)}</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  @page {{ size: A4; margin: 12mm; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; background: #eef2f6; color: #0f172a; padding: {body_pad}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  .toolbar {{ max-width: 820px; margin: 0 auto 16px; display: flex; justify-content: space-between; align-items: center; background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px 18px; box-shadow: 0 2px 8px rgba(15,23,42,0.05); }}
  .toolbar-left {{ font-size: 13px; color: #475569; font-weight: 600; }}
  .toolbar-actions {{ display: flex; gap: 10px; }}
  .btn-print {{ background: #0f172a; color: #fff; border: none; padding: 9px 18px; border-radius: 8px; font-weight: 600; font-size: 13px; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }}
  .btn-print:hover {{ background: #1e293b; }}
  .btn-close {{ background: #fff; color: #334155; border: 1px solid #cbd5e1; padding: 9px 16px; border-radius: 8px; font-weight: 600; font-size: 13px; cursor: pointer; }}
  .btn-close:hover {{ background: #f8fafc; }}

  .sheet {{ max-width: 820px; margin: 0 auto; background: #fff; border-radius: 16px; overflow: hidden; box-shadow: 0 12px 36px rgba(15,23,42,0.1); border: 1px solid #e2e8f0; }}
  .accent-strip {{ height: 6px; background: {_esc(brand_accent)}; }}
  .inv-header {{ background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); color: #fff; padding: 30px 36px; display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; flex-wrap: wrap; }}
  .brand-block {{ display: flex; gap: 14px; align-items: flex-start; }}
  .brand-monogram {{ width: 46px; height: 46px; border-radius: 12px; background: {_esc(brand_accent)}; color: #0f172a; font-size: 22px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .brand-name {{ font-size: 22px; font-weight: 800; letter-spacing: -0.4px; margin-bottom: 4px; }}
  .brand-meta {{ font-size: 12px; color: #cbd5e1; line-height: 1.55; }}

  .inv-title-block {{ text-align: right; }}
  .inv-word {{ font-size: 26px; font-weight: 800; letter-spacing: 2px; color: #fff; line-height: 1; margin-bottom: 8px; }}
  .inv-number {{ font-family: monospace; font-size: 14px; font-weight: 700; color: #e2e8f0; margin-bottom: 6px; }}
  .inv-date {{ font-size: 12px; color: #94a3b8; margin-bottom: 10px; }}
  .status-pill {{ display: inline-flex; align-items: center; gap: 6px; background: {st_bg}; color: {st_fg}; font-size: 11.5px; font-weight: 700; padding: 4px 12px; border-radius: 999px; }}
  .status-dot {{ width: 7px; height: 7px; border-radius: 50%; background: {st_dot}; }}

  .inv-body {{ padding: 30px 36px 34px; }}
  .meta-grid {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 20px; margin-bottom: 26px; }}
  .info-card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px 18px; }}
  .info-card-label {{ font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.7px; color: #64748b; margin-bottom: 8px; }}
  .cust-name {{ font-size: 15px; font-weight: 700; color: #0f172a; margin-bottom: 4px; }}
  .info-line {{ font-size: 12.5px; color: #475569; line-height: 1.55; }}
  .kv-row {{ display: flex; justify-content: space-between; font-size: 12.5px; padding: 4px 0; border-bottom: 1px dashed #e2e8f0; }}
  .kv-row:last-child {{ border-bottom: none; }}
  .kv-row span:first-child {{ color: #64748b; }}
  .kv-row strong {{ color: #0f172a; }}
  .note-box {{ margin-top: 10px; padding: 8px 10px; background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; font-size: 12px; color: #92400e; }}

  table {{ width: 100%; border-collapse: separate; border-spacing: 0; margin-bottom: 24px; }}
  thead th {{ background: #f1f5f9; color: #475569; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; padding: 11px 12px; text-align: left; border-top: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; }}
  thead th:first-child {{ border-top-left-radius: 8px; border-bottom-left-radius: 8px; }}
  thead th:last-child {{ border-top-right-radius: 8px; border-bottom-right-radius: 8px; }}
  tbody td {{ padding: 13px 12px; border-bottom: 1px solid #f1f5f9; font-size: 13px; vertical-align: middle; }}
  .item-cell {{ display: flex; align-items: center; gap: 12px; }}
  .item-thumb {{ width: 42px; height: 42px; border-radius: 8px; object-fit: cover; border: 1px solid #e2e8f0; flex-shrink: 0; }}
  .item-thumb-placeholder {{ width: 42px; height: 42px; border-radius: 8px; background: #f1f5f9; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; }}
  .item-name {{ font-weight: 600; color: #0f172a; }}
  .variant-pill {{ display: inline-block; margin-top: 3px; font-size: 10.5px; font-weight: 600; background: #ede9fe; color: #5b21b6; padding: 2px 7px; border-radius: 999px; }}
  .old-unit {{ text-decoration: line-through; color: #94a3b8; font-size: 11.5px; margin-right: 4px; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}

  .bottom-grid {{ display: grid; grid-template-columns: 1.1fr 1fr; gap: 24px; align-items: start; }}
  .terms-box {{ font-size: 12px; color: #64748b; line-height: 1.6; }}
  .terms-box h4 {{ font-size: 12px; font-weight: 700; color: #0f172a; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }}
  .summary-box {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 16px 18px; }}
  .sum-row {{ display: flex; justify-content: space-between; font-size: 13px; color: #475569; padding: 6px 0; }}
  .grand-bar {{ margin-top: 10px; background: #0f172a; color: #fff; border-radius: 10px; padding: 13px 16px; display: flex; justify-content: space-between; align-items: center; font-size: 16px; font-weight: 800; }}

  .inv-footer {{ margin-top: 32px; padding-top: 18px; border-top: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: flex-end; font-size: 11.5px; color: #94a3b8; }}
  .sig-box {{ text-align: center; width: 170px; }}
  .sig-line {{ border-top: 1px solid #cbd5e1; margin-bottom: 5px; }}

  @media (max-width: 680px) {{
    .meta-grid, .bottom-grid {{ grid-template-columns: 1fr; }}
    .inv-title-block {{ text-align: left; }}
    .inv-header, .inv-body {{ padding: 22px 20px; }}
  }}
  @media print {{
    body {{ background: #fff; padding: 0; }}
    .no-print {{ display: none !important; }}
    .sheet {{ box-shadow: none; border: none; border-radius: 0; max-width: 100%; }}
  }}
</style>
</head>
<body>
{toolbar_html}

  <div class="sheet">
    <div class="accent-strip"></div>
    <div class="inv-header">
      <div class="brand-block">
        <div class="brand-monogram">{shop_initial}</div>
        <div>
          <div class="brand-name">{_esc(shop_name)}</div>
          <div class="brand-meta">
            {f"✉️ {_esc(shop_email)}<br>" if shop_email else ""}
            {f"📍 {_esc(shop_address)}<br>" if shop_address else ""}
            {f"📞 {_esc(shop_phone)}" if shop_phone else (f"🌐 /s/{_esc(shop_subdomain)}" if shop_subdomain else "")}
          </div>
        </div>
      </div>
      <div class="inv-title-block">
        <div class="inv-word">INVOICE</div>
        <div class="inv-number">{_esc(order.get('order_number'))}</div>
        <div class="inv-date">Issued: {_esc(order.get('created_at'))}</div>
        <span class="status-pill"><span class="status-dot"></span>{_esc(status)}</span>
      </div>
    </div>

    <div class="inv-body">
      <div class="meta-grid">
        <div class="info-card">
          <div class="info-card-label">Billed &amp; Shipped To</div>
          <div class="cust-name">{_esc(order.get('customer_name'))}</div>
          <div class="info-line">📞 {_esc(order.get('customer_phone'))}</div>
          <div class="info-line">📍 {_esc(order.get('customer_address'))}</div>
          {notes_html}
        </div>
        <div class="info-card">
          <div class="info-card-label">Order Summary</div>
          <div class="kv-row"><span>Invoice No.</span><strong style="font-family:monospace;">{_esc(order.get('order_number'))}</strong></div>
          <div class="kv-row"><span>Payment Method</span><strong>Cash on Delivery</strong></div>
          <div class="kv-row"><span>Total Items</span><strong>{item_count} item(s)</strong></div>
          <div class="kv-row"><span>Amount Payable</span><strong>৳{grand_total:.2f}</strong></div>
        </div>
      </div>

      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Product Description</th>
            <th class="num">Unit Price</th>
            <th class="num" style="text-align:center;">Qty</th>
            <th class="num">Line Total</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>

      <div class="bottom-grid">
        <div class="terms-box">
          <h4>Thank You For Your Order!</h4>
          <p>Please keep this invoice for warranty, return, or exchange requests. You can track your delivery status anytime on our storefront using Order No. <strong>{_esc(order.get('order_number'))}</strong>.</p>
        </div>
        <div class="summary-box">
          <div class="sum-row"><span>Subtotal</span><span class="num">৳{subtotal_val:.2f}</span></div>
          {savings_row}
          {coupon_row}
          <div class="sum-row"><span>Shipping Fee</span><span class="num">{shipping_txt}</span></div>
          <div class="grand-bar">
            <span>Grand Total</span>
            <span class="num">৳{grand_total:.2f}</span>
          </div>
        </div>
      </div>

      <div class="inv-footer">
        <div>
          <strong style="color:#475569;">{_esc(shop_name)}</strong> • Generated electronically by ZeroBuildStdio SaaS
        </div>
        <div class="sig-box">
          <div class="sig-line"></div>
          Authorized Signature
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""

    handler.send_response(200)
    handler.send_header("Content-type", "text/html; charset=utf-8")
    handler.end_headers()
    handler.wfile.write(invoice_html.encode("utf-8"))


# ==============================================================================
# PURE PYTHON CSV EXPORTS
# ==============================================================================
def _send_csv(handler, filename, headers, rows):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)
    payload = buf.getvalue().encode("utf-8-sig")
    handler.send_response(200)
    handler.send_header("Content-type", "text/csv; charset=utf-8")
    handler.send_header("Content-Disposition", f'attachment; filename="{filename}"')
    handler.end_headers()
    handler.wfile.write(payload)


def export_orders_csv(handler):
    from controllers.auth_controller import require_feature
    if not require_feature(handler, "analytics_pro"):
        return
    from controllers.order_controller import get_orders_for_shop
    shop_id = _query_params(handler).get("shop_id", [None])[0]
    orders = get_orders_for_shop(shop_id=shop_id)
    headers = [
        "Order Number", "Date", "Status", "Customer Name", "Phone", "Address",
        "Item Count", "Subtotal", "Coupon Code", "Coupon Discount", "Shipping", "Grand Total",
    ]
    rows = [
        [
            o.get("order_number", ""), o.get("created_at", ""), o.get("status", ""),
            o.get("customer_name", ""), o.get("customer_phone", ""), o.get("customer_address", ""),
            o.get("item_count", 0), o.get("subtotal", 0), o.get("coupon_code", ""),
            o.get("coupon_discount", 0), o.get("shipping", 0), o.get("grand_total", 0),
        ]
        for o in orders
    ]
    _send_csv(handler, "zerobuild_orders.csv", headers, rows)


def export_products_csv(handler):
    from controllers.auth_controller import require_feature
    if not require_feature(handler, "analytics_pro"):
        return
    from controllers.product_controller import get_products_for_shop
    shop_id = _query_params(handler).get("shop_id", [None])[0]
    if shop_id:
        products = get_products_for_shop(shop_id)
    elif db:
        products = [d.to_dict() for d in db.collection("products").stream()]
    else:
        products = list(mock_db.get("products", []))

    headers = ["ID", "Name", "Brand", "Category", "Price", "Old Price", "Stock", "Variants", "Badge"]
    rows = [
        [
            p.get("id", ""), p.get("name", ""), p.get("brand", ""), p.get("category", ""),
            p.get("price", 0), p.get("old_price", ""), p.get("stock", 10),
            ", ".join(p.get("variants") or []), p.get("badge", ""),
        ]
        for p in products
    ]
    _send_csv(handler, "zerobuild_products.csv", headers, rows)
