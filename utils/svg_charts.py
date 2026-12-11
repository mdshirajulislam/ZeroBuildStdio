"""Pure Python SVG Chart Generator (zero external libraries) for Admin Dashboard."""

import html as html_lib


def _esc(s):
    return html_lib.escape(str(s or ""), quote=True)


def render_bar_chart_svg(title, bars, value_prefix="", width=460, height=220):
    """Render a clean, responsive SVG vertical bar chart in pure Python.

    Args:
        title: Chart heading.
        bars: list of tuples (label, value, hex_color).
        value_prefix: optional prefix like '৳'.
    """
    bars = bars or []
    max_val = max((float(v) for _, v, _ in bars), default=0.0)
    scale_max = max_val if max_val > 0 else 1.0

    pad_left = 24
    pad_right = 24
    pad_top = 42
    pad_bottom = 42
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom

    count = max(1, len(bars))
    slot_w = plot_w / count
    bar_w = min(46, slot_w * 0.56)

    elements = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{_esc(title)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="10" fill="#ffffff" />',
        f'<text x="{pad_left}" y="24" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#0f172a">{_esc(title)}</text>',
        f'<line x1="{pad_left}" y1="{pad_top + plot_h}" x2="{width - pad_right}" y2="{pad_top + plot_h}" stroke="#e2e8f0" stroke-width="1" />',
    ]

    for idx, (label, val, color) in enumerate(bars):
        v = float(val or 0)
        bar_h = (v / scale_max) * (plot_h - 14) if v > 0 else 3
        cx = pad_left + idx * slot_w + slot_w / 2.0
        x = cx - bar_w / 2.0
        y = pad_top + plot_h - bar_h
        val_txt = f"{value_prefix}{v:.0f}" if v == int(v) else f"{value_prefix}{v:.2f}"
        elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="6" fill="{_esc(color)}" />'
        )
        elements.append(
            f'<text x="{cx:.1f}" y="{max(pad_top, y - 6):.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" font-weight="700" fill="#334155">{_esc(val_txt)}</text>'
        )
        elements.append(
            f'<text x="{cx:.1f}" y="{pad_top + plot_h + 18:.1f}" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="#64748b">{_esc(label)}</text>'
        )

    elements.append("</svg>")
    return "".join(elements)


def build_analytics_charts(analytics):
    """Build Order Status & Revenue/Stock SVG charts from analytics dictionary."""
    order_bars = [
        ("Pending", analytics.get("pending_orders", 0), "#f59e0b"),
        ("Confirmed", analytics.get("confirmed_orders", 0), "#3b82f6"),
        ("Shipped", analytics.get("shipped_orders", 0), "#8b5cf6"),
        ("Delivered", analytics.get("delivered_orders", 0), "#10b981"),
        ("Cancelled", analytics.get("cancelled_orders", 0), "#ef4444"),
    ]
    inventory_bars = [
        ("Revenue", analytics.get("total_revenue", 0), "#7c3aed"),
        ("Delivered", analytics.get("delivered_revenue", 0), "#10b981"),
        ("Avg Order", analytics.get("average_order_value", 0), "#0ea5e9"),
        ("Stock Val", analytics.get("total_inventory_value", 0), "#f59e0b"),
    ]
    return {
        "order_status_svg": render_bar_chart_svg("Orders by Status", order_bars),
        "revenue_breakdown_svg": render_bar_chart_svg("Financial Overview (৳)", inventory_bars, value_prefix="৳"),
    }
