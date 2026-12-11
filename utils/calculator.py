"""Pure Python calculation, filtering, rating, and analytics engine for ZeroBuildStdio."""

DEFAULT_SHIPPING_FEE = 60.0
FREE_SHIPPING_THRESHOLD = 1500.0


def _to_float(value, default=0.0):
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value, default=0):
    try:
        if value is None or value == "":
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def calculate_discount_percent(price, old_price):
    """Return integer discount percentage (0..99) when old_price > price."""
    p = _to_float(price, 0.0)
    op = _to_float(old_price, 0.0)
    if op <= 0 or op <= p or p < 0:
        return 0
    return int(round(((op - p) / op) * 100))


def calculate_item_savings(price, old_price, quantity=1):
    """Return total savings for a line item rounded to 2 decimal places."""
    p = _to_float(price, 0.0)
    op = _to_float(old_price, 0.0)
    qty = max(0, _to_int(quantity, 0))
    if op <= p or qty == 0:
        return 0.0
    return round((op - p) * qty, 2)


def evaluate_coupon_discount(subtotal, coupon):
    """Calculate coupon discount amount in Python and return (discount, error_message)."""
    if not coupon:
        return 0.0, None
    if coupon.get("active", True) is False:
        return 0.0, "This coupon is currently inactive."

    min_order = max(0.0, _to_float(coupon.get("min_order"), 0.0))
    if subtotal < min_order:
        return 0.0, f"Minimum order of ৳{min_order:.2f} required for this coupon."

    ctype = (coupon.get("type") or "percent").lower()
    value = max(0.0, _to_float(coupon.get("value"), 0.0))

    if ctype == "fixed":
        discount = round(min(subtotal, value), 2)
    else:
        pct = min(100.0, value)
        discount = round(min(subtotal, subtotal * (pct / 100.0)), 2)

    return discount, None


def calculate_cart_totals(
    items,
    shipping_rate=DEFAULT_SHIPPING_FEE,
    free_shipping_threshold=FREE_SHIPPING_THRESHOLD,
    coupon=None,
):
    """Calculate exact cart/order totals in Python with 2-decimal precision."""
    normalized_items = []
    subtotal = 0.0
    original_total = 0.0
    item_count = 0

    for raw in items or []:
        qty = _to_int(raw.get("quantity", 1), 1)
        if qty <= 0:
            continue
        unit_price = round(max(0.0, _to_float(raw.get("price"), 0.0)), 2)
        raw_old = raw.get("old_price")
        old_price = round(_to_float(raw_old, 0.0), 2) if raw_old not in (None, "") else None
        if old_price is not None and old_price <= unit_price:
            old_price = None

        line_total = round(unit_price * qty, 2)
        orig_unit = old_price if old_price is not None else unit_price
        orig_line = round(orig_unit * qty, 2)
        line_savings = round(orig_line - line_total, 2)

        subtotal = round(subtotal + line_total, 2)
        original_total = round(original_total + orig_line, 2)
        item_count += qty

        normalized_items.append({
            "product_id": raw.get("product_id") or raw.get("id", ""),
            "name": raw.get("name", "Product"),
            "variant": (raw.get("variant") or "").strip(),
            "price": unit_price,
            "old_price": old_price,
            "quantity": qty,
            "line_total": line_total,
            "line_savings": line_savings,
            "image_url": raw.get("image_url", ""),
        })

    coupon_discount, coupon_error = evaluate_coupon_discount(subtotal, coupon) if item_count > 0 else (0.0, None)
    discounted_subtotal = round(max(0.0, subtotal - coupon_discount), 2)
    total_savings = round(max(0.0, (original_total - subtotal) + coupon_discount), 2)

    free_thresh = max(0.0, _to_float(free_shipping_threshold, FREE_SHIPPING_THRESHOLD))
    if item_count == 0 or discounted_subtotal == 0.0:
        shipping = 0.0
    elif free_thresh > 0 and discounted_subtotal >= free_thresh:
        shipping = 0.0
    else:
        shipping = round(max(0.0, _to_float(shipping_rate, DEFAULT_SHIPPING_FEE)), 2)

    grand_total = round(discounted_subtotal + shipping, 2)
    amount_for_free_shipping = (
        round(max(0.0, free_thresh - discounted_subtotal), 2)
        if item_count > 0 and free_thresh > 0
        else round(free_thresh, 2)
    )

    return {
        "items": normalized_items,
        "item_count": item_count,
        "subtotal": subtotal,
        "original_total": original_total,
        "coupon_code": (coupon.get("code") if coupon and not coupon_error else ""),
        "coupon_discount": coupon_discount,
        "coupon_error": coupon_error,
        "discounted_subtotal": discounted_subtotal,
        "total_savings": total_savings,
        "shipping": shipping,
        "free_shipping_threshold": round(free_thresh, 2),
        "amount_for_free_shipping": amount_for_free_shipping,
        "grand_total": grand_total,
    }


def calculate_product_rating(reviews):
    """Compute average rating (1..5) and review count in Python."""
    reviews = reviews or []
    if not reviews:
        return {"average": 0.0, "count": 0}
    total = sum(min(5, max(1, _to_int(r.get("rating", 5), 5))) for r in reviews)
    return {
        "average": round(total / len(reviews), 1),
        "count": len(reviews),
    }


def filter_and_sort_products(products, query="", category="", sort="default"):
    """Filter products by search query/category and sort them in pure Python."""
    q = (query or "").strip().lower()
    cat = (category or "").strip().lower()

    filtered = []
    for p in products or []:
        if cat:
            p_cat = (p.get("category") or "").strip().lower()
            p_name = (p.get("name") or "").strip().lower()
            if p_cat != cat and cat not in p_name:
                continue
        if q:
            haystack = " ".join([
                str(p.get("name") or ""),
                str(p.get("category") or ""),
                str(p.get("brand") or ""),
                str(p.get("description") or ""),
                str(p.get("badge") or ""),
            ]).lower()
            if q not in haystack:
                continue
        filtered.append(p)

    if sort == "price_asc":
        filtered.sort(key=lambda x: _to_float(x.get("price"), 0.0))
    elif sort == "price_desc":
        filtered.sort(key=lambda x: _to_float(x.get("price"), 0.0), reverse=True)
    elif sort == "discount_desc":
        filtered.sort(
            key=lambda x: calculate_discount_percent(x.get("price"), x.get("old_price")),
            reverse=True,
        )
    elif sort == "name_asc":
        filtered.sort(key=lambda x: str(x.get("name") or "").lower())

    return filtered


def calculate_shop_analytics(products, orders):
    """Compute accurate inventory and sales KPIs for a shop in Python."""
    products = products or []
    orders = orders or []

    total_products = len(products)
    in_stock_products = 0
    low_stock_products = 0
    out_of_stock_products = 0
    total_inventory_units = 0
    total_inventory_value = 0.0

    for p in products:
        stock = max(0, _to_int(p.get("stock", 10), 10))
        price = max(0.0, _to_float(p.get("price"), 0.0))
        total_inventory_units += stock
        total_inventory_value = round(total_inventory_value + (price * stock), 2)
        if stock == 0:
            out_of_stock_products += 1
        elif stock <= 5:
            low_stock_products += 1
            in_stock_products += 1
        else:
            in_stock_products += 1

    status_counts = {
        "Pending": 0,
        "Confirmed": 0,
        "Shipped": 0,
        "Delivered": 0,
        "Cancelled": 0,
    }
    total_revenue = 0.0
    delivered_revenue = 0.0
    total_items_sold = 0
    active_orders = 0

    for o in orders:
        status = o.get("status", "Pending")
        if status in status_counts:
            status_counts[status] += 1
        grand_total = round(max(0.0, _to_float(o.get("grand_total"), 0.0)), 2)
        if status != "Cancelled":
            total_revenue = round(total_revenue + grand_total, 2)
            active_orders += 1
            total_items_sold += _to_int(
                o.get("item_count"),
                sum(_to_int(i.get("quantity"), 0) for i in o.get("items", [])),
            )
        if status == "Delivered":
            delivered_revenue = round(delivered_revenue + grand_total, 2)

    avg_order_value = round(total_revenue / active_orders, 2) if active_orders > 0 else 0.0

    return {
        "total_products": total_products,
        "in_stock_products": in_stock_products,
        "low_stock_products": low_stock_products,
        "out_of_stock_products": out_of_stock_products,
        "total_inventory_units": total_inventory_units,
        "total_inventory_value": total_inventory_value,
        "total_orders": len(orders),
        "active_orders": active_orders,
        "pending_orders": status_counts["Pending"],
        "confirmed_orders": status_counts["Confirmed"],
        "shipped_orders": status_counts["Shipped"],
        "delivered_orders": status_counts["Delivered"],
        "cancelled_orders": status_counts["Cancelled"],
        "total_revenue": total_revenue,
        "delivered_revenue": delivered_revenue,
        "total_items_sold": total_items_sold,
        "average_order_value": avg_order_value,
    }
