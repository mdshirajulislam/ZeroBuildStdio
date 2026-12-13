package com.zerobuild.studio;

import org.json.JSONArray;
import org.json.JSONObject;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public class StorefrontRenderer {

    public static String esc(String s) {
        if (s == null) return "";
        return s.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&quot;")
                .replace("'", "&#x27;");
    }

    private static String urlEnc(String s) {
        try {
            return URLEncoder.encode(s == null ? "" : s, StandardCharsets.UTF_8.name());
        } catch (Exception e) {
            return "";
        }
    }

    public static String renderBarChartSvg(String title, String[] labels, double[] values, String[] colors, String prefix) {
        double max = 0.0;
        for (double v : values) if (v > max) max = v;
        double scaleMax = max > 0 ? max : 1.0;
        int w = 460, h = 220, padL = 24, padR = 24, padT = 42, padB = 42;
        int plotW = w - padL - padR, plotH = h - padT - padB;
        int count = Math.max(1, labels.length);
        double slotW = (double) plotW / count;
        double barW = Math.min(46.0, slotW * 0.56);

        StringBuilder sb = new StringBuilder();
        sb.append("<svg viewBox=\"0 0 ").append(w).append(" ").append(h)
          .append("\" width=\"100%\" height=\"").append(h)
          .append("\" xmlns=\"http://www.w3.org/2000/svg\">")
          .append("<rect x=\"0\" y=\"0\" width=\"").append(w).append("\" height=\"").append(h).append("\" rx=\"10\" fill=\"#ffffff\" />")
          .append("<text x=\"").append(padL).append("\" y=\"24\" font-family=\"Inter,sans-serif\" font-size=\"13\" font-weight=\"700\" fill=\"#0f172a\">")
          .append(esc(title)).append("</text>")
          .append("<line x1=\"").append(padL).append("\" y1=\"").append(padT + plotH)
          .append("\" x2=\"").append(w - padR).append("\" y2=\"").append(padT + plotH)
          .append("\" stroke=\"#e2e8f0\" stroke-width=\"1\" />");

        for (int i = 0; i < labels.length; i++) {
            double v = values[i];
            double barH = v > 0 ? (v / scaleMax) * (plotH - 14) : 3.0;
            double cx = padL + i * slotW + slotW / 2.0;
            double x = cx - barW / 2.0;
            double y = padT + plotH - barH;
            String valTxt = (v == Math.floor(v))
                    ? prefix + String.format(Locale.US, "%.0f", v)
                    : prefix + String.format(Locale.US, "%.2f", v);
            sb.append(String.format(Locale.US,
                    "<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" rx=\"6\" fill=\"%s\" />",
                    x, y, barW, barH, colors[i]));
            sb.append(String.format(Locale.US,
                    "<text x=\"%.1f\" y=\"%.1f\" text-anchor=\"middle\" font-family=\"Inter,sans-serif\" font-size=\"11\" font-weight=\"700\" fill=\"#334155\">%s</text>",
                    cx, Math.max((double) padT, y - 6.0), esc(valTxt)));
            sb.append(String.format(Locale.US,
                    "<text x=\"%.1f\" y=\"%d\" text-anchor=\"middle\" font-family=\"Inter,sans-serif\" font-size=\"11\" fill=\"#64748b\">%s</text>",
                    cx, padT + plotH + 18, esc(labels[i])));
        }
        sb.append("</svg>");
        return sb.toString();
    }

    public static String renderMaintenancePage(JSONObject shop, JSONObject platformCfg) {
        String shopName = shop.optString("name", "Store");
        String title = platformCfg.optString("maintenance_title", "Store Temporarily Closed");
        String msg = platformCfg.optString("maintenance_message", "We are currently updating our store. Please check back again soon!");
        String color = platformCfg.optString("primary_color", "#7c3aed");
        return "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'>"
                + "<title>" + esc(shopName) + "</title>"
                + "<style>body{font-family:Inter,Arial,sans-serif;background:#0f172a;color:#fff;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;text-align:center;padding:20px;}"
                + ".box{max-width:460px;background:#1e293b;padding:34px;border-radius:16px;border-top:4px solid " + esc(color) + ";}</style></head>"
                + "<body><div class='box'><div style='font-size:44px;margin-bottom:10px;'>🛠️</div><h1>" + esc(shopName)
                + "</h1><h2 style='color:" + esc(color) + ";margin:10px 0 12px;'>" + esc(title)
                + "</h2><p style='color:#cbd5e1;font-size:14px;line-height:1.6;'>" + esc(msg) + "</p></div></body></html>";
    }

    public static String renderInvoice(JSONObject order, JSONObject shop, boolean isEmbed) {
        String shopName = shop != null ? shop.optString("name", "ZeroBuildStdio Store") : "ZeroBuildStdio Store";
        String shopEmail = shop != null ? shop.optString("email", "") : "";
        JSONObject st = shop != null ? shop.optJSONObject("settings") : null;
        String accent = st != null ? st.optString("primary_color", "#7c3aed") : "#7c3aed";
        String shopAddr = "";
        String shopPhone = "";
        if (st != null) {
            JSONArray outs = st.optJSONArray("outlets");
            if (outs != null && outs.length() > 0) {
                JSONObject o0 = outs.optJSONObject(0);
                if (o0 != null) {
                    shopAddr = o0.optString("address", "");
                    shopPhone = o0.optString("phone", "");
                }
            }
        }
        String status = order.optString("status", "Pending");
        String stBg = "#fef3c7", stFg = "#92400e", stDot = "#f59e0b";
        if ("Delivered".equals(status)) { stBg = "#dcfce7"; stFg = "#166534"; stDot = "#10b981"; }
        else if ("Confirmed".equals(status)) { stBg = "#dbeafe"; stFg = "#1e40af"; stDot = "#3b82f6"; }
        else if ("Shipped".equals(status)) { stBg = "#ede9fe"; stFg = "#5b21b6"; stDot = "#8b5cf6"; }
        else if ("Cancelled".equals(status)) { stBg = "#fee2e2"; stFg = "#991b1b"; stDot = "#ef4444"; }

        StringBuilder rows = new StringBuilder();
        JSONArray items = order.optJSONArray("items");
        if (items != null) {
            for (int i = 0; i < items.length(); i++) {
                JSONObject it = items.optJSONObject(i);
                if (it == null) continue;
                String v = it.optString("variant", "");
                String vPill = v.isEmpty() ? "" : "<span class='vpill'>" + esc(v) + "</span>";
                double p = it.optDouble("price", 0);
                double lt = it.optDouble("line_total", p * it.optInt("quantity", 1));
                rows.append("<tr><td style='color:#94a3b8;font-weight:600;'>")
                    .append(String.format(Locale.US, "%02d", i + 1))
                    .append("</td><td><strong>").append(esc(it.optString("name", "Product"))).append("</strong> ").append(vPill)
                    .append("</td><td class='num'>৳").append(String.format(Locale.US, "%.2f", p))
                    .append("</td><td class='num' style='text-align:center;'>").append(it.optInt("quantity", 1))
                    .append("</td><td class='num'><strong>৳").append(String.format(Locale.US, "%.2f", lt))
                    .append("</strong></td></tr>");
            }
        }
        double sub = order.optDouble("subtotal", 0);
        double ship = order.optDouble("shipping", 0);
        double grand = order.optDouble("grand_total", 0);
        double sav = order.optDouble("total_savings", 0);
        double cdisc = order.optDouble("coupon_discount", 0);
        String ccode = order.optString("coupon_code", "");
        String orderNo = order.optString("order_number", "");
        String initial = shopName.isEmpty() ? "Z" : shopName.substring(0, 1).toUpperCase(Locale.US);

        String toolbar = isEmbed ? "" :
                "<div class='toolbar no-print'><div>🧾 Official Invoice • <strong>" + esc(orderNo) + "</strong></div>"
                + "<div style='display:flex;gap:8px;'><button class='btn-print' onclick=\"if(window.AndroidBridge){window.AndroidBridge.printPage('Invoice_" + esc(orderNo) + "');}else{window.print();}\">🖨️ Print / Save PDF</button>"
                + "<button class='btn-close' onclick='window.close()'>Close</button></div></div>";

        return "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'>"
                + "<title>Invoice " + esc(orderNo) + "</title>"
                + "<style>"
                + "*{box-sizing:border-box;margin:0;padding:0;}"
                + "body{font-family:Inter,Arial,sans-serif;background:#eef2f6;color:#0f172a;padding:" + (isEmbed ? "12px" : "20px") + ";}"
                + ".toolbar{max-width:820px;margin:0 auto 14px;display:flex;justify-content:space-between;align-items:center;background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:12px 16px;font-size:13px;}"
                + ".btn-print{background:#0f172a;color:#fff;border:none;padding:8px 16px;border-radius:8px;font-weight:700;font-size:12px;cursor:pointer;}"
                + ".btn-close{background:#fff;color:#334155;border:1px solid #cbd5e1;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;cursor:pointer;}"
                + ".sheet{max-width:820px;margin:0 auto;background:#fff;border-radius:16px;overflow:hidden;border:1px solid #e2e8f0;box-shadow:0 10px 30px rgba(15,23,42,0.08);}"
                + ".accent{height:6px;background:" + esc(accent) + ";}"
                + ".hdr{background:linear-gradient(135deg,#0f172a,#1e1b4b);color:#fff;padding:24px 28px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:16px;}"
                + ".mono{width:42px;height:42px;border-radius:10px;background:" + esc(accent) + ";color:#0f172a;font-size:20px;font-weight:800;display:flex;align-items:center;justify-content:center;}"
                + ".pill{display:inline-flex;align-items:center;gap:6px;background:" + stBg + ";color:" + stFg + ";font-size:11px;font-weight:700;padding:4px 10px;border-radius:999px;}"
                + ".dot{width:7px;height:7px;border-radius:50%;background:" + stDot + ";}"
                + ".body{padding:24px 28px;}"
                + ".grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:22px;}"
                + ".card{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:14px;font-size:12.5px;line-height:1.55;}"
                + ".lbl{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.7px;color:#64748b;margin-bottom:6px;}"
                + "table{width:100%;border-collapse:collapse;margin-bottom:20px;font-size:12.5px;}"
                + "th{background:#f1f5f9;color:#475569;font-size:11px;text-transform:uppercase;padding:10px;text-align:left;}"
                + "td{padding:11px 10px;border-bottom:1px solid #f1f5f9;}"
                + ".num{text-align:right;white-space:nowrap;}"
                + ".vpill{background:#ede9fe;color:#5b21b6;font-size:10px;font-weight:700;padding:2px 6px;border-radius:999px;}"
                + ".sum{background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:14px 16px;font-size:13px;}"
                + ".srow{display:flex;justify-content:space-between;padding:5px 0;}"
                + ".grand{margin-top:8px;background:#0f172a;color:#fff;border-radius:9px;padding:11px 14px;display:flex;justify-content:space-between;font-size:15px;font-weight:800;}"
                + ".foot{margin-top:24px;padding-top:14px;border-top:1px solid #e2e8f0;display:flex;justify-content:space-between;font-size:11px;color:#94a3b8;}"
                + ".tbl-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin-bottom:18px;}"
                + ".tbl-wrap table{margin-bottom:0;min-width:420px;}"
                + "@media(max-width:640px){body{padding:8px;}.hdr{padding:16px 14px;flex-direction:column;align-items:flex-start;}.hdr>div:last-child{text-align:left!important;}.body{padding:14px;}.grid2{grid-template-columns:1fr;gap:10px;margin-bottom:14px;}table{font-size:11.5px;}th,td{padding:8px 6px;}.foot{flex-direction:column;gap:12px;align-items:flex-start;}}"
                + "@media print{.no-print{display:none!important;}body{background:#fff;padding:0;}.sheet{box-shadow:none;border:none;}}"
                + "</style></head><body>" + toolbar
                + "<div class='sheet'><div class='accent'></div>"
                + "<div class='hdr'><div style='display:flex;gap:12px;align-items:flex-start;'><div class='mono'>" + esc(initial) + "</div>"
                + "<div><div style='font-size:20px;font-weight:800;'>" + esc(shopName) + "</div>"
                + "<div style='font-size:12px;color:#cbd5e1;margin-top:3px;'>" + esc(shopEmail)
                + (shopAddr.isEmpty() ? "" : "<br>" + esc(shopAddr))
                + (shopPhone.isEmpty() ? "" : " • " + esc(shopPhone)) + "</div></div></div>"
                + "<div style='text-align:right;'><div style='font-size:22px;font-weight:800;letter-spacing:2px;'>INVOICE</div>"
                + "<div style='font-family:monospace;font-size:13px;margin:4px 0;'>" + esc(orderNo) + "</div>"
                + "<div style='font-size:11.5px;color:#94a3b8;margin-bottom:8px;'>" + esc(order.optString("created_at", "")) + "</div>"
                + "<span class='pill'><span class='dot'></span>" + esc(status) + "</span></div></div>"
                + "<div class='body'><div class='grid2'>"
                + "<div class='card'><div class='lbl'>Billed &amp; Shipped To</div>"
                + "<div style='font-size:14px;font-weight:700;'>" + esc(order.optString("customer_name", "")) + "</div>"
                + "<div>📞 " + esc(order.optString("customer_phone", "")) + "</div>"
                + "<div>📍 " + esc(order.optString("customer_address", "")) + "</div>"
                + (order.optString("customer_notes", "").isEmpty() ? "" : "<div style='margin-top:6px;background:#fffbeb;padding:6px 8px;border-radius:6px;color:#92400e;'>Notes: " + esc(order.optString("customer_notes", "")) + "</div>")
                + "</div>"
                + "<div class='card'><div class='lbl'>Order Summary</div>"
                + "<div><strong>Invoice:</strong> " + esc(orderNo) + "</div>"
                + "<div><strong>Payment:</strong> Cash on Delivery</div>"
                + "<div><strong>Items:</strong> " + order.optInt("item_count", 0) + " item(s)</div>"
                + "<div><strong>Amount Payable:</strong> ৳" + String.format(Locale.US, "%.2f", grand) + "</div></div></div>"
                + "<div class='tbl-wrap'><table><thead><tr><th>#</th><th>Product</th><th class='num'>Unit</th><th class='num' style='text-align:center;'>Qty</th><th class='num'>Total</th></tr></thead>"
                + "<tbody>" + rows + "</tbody></table></div>"
                + "<div class='grid2'><div style='font-size:12px;color:#64748b;line-height:1.6;'><strong style='color:#0f172a;'>THANK YOU FOR YOUR ORDER!</strong><br>Track your order anytime using Order No. <strong>" + esc(orderNo) + "</strong>.</div>"
                + "<div class='sum'><div class='srow'><span>Subtotal</span><span>৳" + String.format(Locale.US, "%.2f", sub) + "</span></div>"
                + (sav > 0 ? "<div class='srow' style='color:#16a34a;'><span>Total Savings</span><span>-৳" + String.format(Locale.US, "%.2f", sav) + "</span></div>" : "")
                + (cdisc > 0 ? "<div class='srow' style='color:#7c3aed;'><span>Coupon (" + esc(ccode) + ")</span><span>-৳" + String.format(Locale.US, "%.2f", cdisc) + "</span></div>" : "")
                + "<div class='srow'><span>Shipping</span><span>" + (ship == 0 ? "<strong style='color:#16a34a;'>FREE</strong>" : "৳" + String.format(Locale.US, "%.2f", ship)) + "</span></div>"
                + "<div class='grand'><span>Grand Total</span><span>৳" + String.format(Locale.US, "%.2f", grand) + "</span></div></div></div>"
                + "<div class='foot'><div>" + esc(shopName) + " • ZeroBuildStdio SaaS</div><div style='border-top:1px solid #cbd5e1;padding-top:4px;width:150px;text-align:center;'>Authorized Signature</div></div>"
                + "</div></div></body></html>";
    }

    public static String renderStorefront(JSONObject shop, List<JSONObject> allProducts, String query, String category, String sort) {
        String theme = shop.optString("theme", "stolen");
        JSONObject st = shop.optJSONObject("settings");
        if (st == null) st = new JSONObject();

        String shopId = shop.optString("id", "");
        String shopName = shop.optString("name", "ZeroBuild Store");
        String sub = shop.optString("subdomain", "shop");
        String email = shop.optString("email", "admin@" + sub + ".com");
        String primary = st.optString("primary_color", "#ffe000");
        String heroTitle = st.optString("hero_title", "Welcome to " + shopName);
        String heroSub = st.optString("hero_subtitle", "We have the best products.");
        String banner = st.optString("banner_url", "https://images.unsplash.com/photo-1523381210434-271e8be1f52b?q=80&w=1200&auto=format&fit=crop");
        String footerText = st.optString("footer_text", "© 2026 " + shopName);
        double shipFee = st.optDouble("shipping_fee", 60.0);
        double freeThresh = st.optDouble("free_shipping_threshold", 1500.0);

        // Filter & sort products
        List<JSONObject> visible = new ArrayList<>();
        String qLow = query == null ? "" : query.trim().toLowerCase(Locale.US);
        String cLow = category == null ? "" : category.trim().toLowerCase(Locale.US);
        for (JSONObject p : allProducts) {
            if (!cLow.isEmpty()) {
                String pc = p.optString("category", "").trim().toLowerCase(Locale.US);
                String pn = p.optString("name", "").trim().toLowerCase(Locale.US);
                if (!pc.equals(cLow) && !pn.contains(cLow)) continue;
            }
            if (!qLow.isEmpty()) {
                String hay = (p.optString("name", "") + " " + p.optString("category", "") + " " + p.optString("brand", "") + " " + p.optString("description", "")).toLowerCase(Locale.US);
                if (!hay.contains(qLow)) continue;
            }
            visible.add(p);
        }
        if ("price_asc".equals(sort)) visible.sort((a, b) -> Double.compare(a.optDouble("price", 0), b.optDouble("price", 0)));
        else if ("price_desc".equals(sort)) visible.sort((a, b) -> Double.compare(b.optDouble("price", 0), a.optDouble("price", 0)));
        else if ("name_asc".equals(sort)) visible.sort((a, b) -> a.optString("name", "").compareToIgnoreCase(b.optString("name", "")));

        JSONArray clientProds = new JSONArray();
        for (JSONObject p : allProducts) {
            try {
                JSONObject cp = new JSONObject();
                double pr = p.optDouble("price", 0);
                double op = p.has("old_price") && !p.isNull("old_price") ? p.optDouble("old_price", 0) : 0;
                int disc = (op > pr && op > 0) ? (int) Math.round(((op - pr) / op) * 100.0) : 0;
                cp.put("id", p.optString("id", ""));
                cp.put("name", p.optString("name", "Product"));
                cp.put("price", pr);
                if (op > pr) cp.put("old_price", op);
                cp.put("discount_pct", disc);
                cp.put("image_url", p.optString("image_url", ""));
                cp.put("brand", p.optString("brand", ""));
                cp.put("category", p.optString("category", ""));
                cp.put("description", p.optString("description", ""));
                cp.put("stock", p.optInt("stock", 10));
                cp.put("variants", p.optJSONArray("variants") != null ? p.optJSONArray("variants") : new JSONArray());
                clientProds.put(cp);
            } catch (Exception ignored) {}
        }

        // Theme palette
        boolean isDark = "dark".equals(theme);
        boolean isMinimal = "minimal".equals(theme);
        String pageBg = isDark ? "#060913" : (isMinimal ? "#ffffff" : "#f9f9f9");
        String surface = isDark ? "#0f172a" : "#ffffff";
        String surfaceAlt = isDark ? "#1e293b" : (isMinimal ? "#fafaf9" : "#f3f4f6");
        String textMain = isDark ? "#f8fafc" : "#111111";
        String textMuted = isDark ? "#94a3b8" : "#64748b";
        String navBg = isDark ? "#0f172a" : (isMinimal ? "#ffffff" : primary);
        String navText = isDark ? "#f8fafc" : "#111111";
        String accent = isDark ? "#38bdf8" : (isMinimal ? "#1c1917" : primary);
        String accentText = isDark ? "#020617" : (isMinimal ? "#ffffff" : "#111111");
        String cardBorder = isDark ? "1px solid rgba(148,163,184,0.18)" : (isMinimal ? "1px solid #e7e5e4" : "1px solid rgba(0,0,0,0.06)");
        String fontHead = isMinimal ? "'Playfair Display', Georgia, serif" : (isDark ? "'Space Grotesk', sans-serif" : "'Poppins', sans-serif");

        StringBuilder catsHtml = new StringBuilder();
        catsHtml.append("<a href='/s/").append(esc(sub)).append("' class='cat-pill").append(cLow.isEmpty() ? " active" : "").append("'>All (").append(allProducts.size()).append(")</a>");
        JSONArray cats = st.optJSONArray("categories");
        if (cats != null) {
            for (int i = 0; i < cats.length(); i++) {
                Object rawC = cats.opt(i);
                String cn = rawC instanceof JSONObject ? ((JSONObject) rawC).optString("name", "") : String.valueOf(rawC);
                if (cn.isEmpty()) continue;
                catsHtml.append("<a href='/s/").append(esc(sub)).append("?category=").append(urlEnc(cn))
                        .append("' class='cat-pill").append(cLow.equals(cn.toLowerCase(Locale.US)) ? " active" : "")
                        .append("'>").append(esc(cn)).append("</a>");
            }
        }

        StringBuilder cardsHtml = new StringBuilder();
        for (JSONObject p : visible) {
            String pid = p.optString("id", "");
            String pname = p.optString("name", "Product");
            double pr = p.optDouble("price", 0);
            double op = p.has("old_price") && !p.isNull("old_price") ? p.optDouble("old_price", 0) : 0;
            int disc = (op > pr && op > 0) ? (int) Math.round(((op - pr) / op) * 100.0) : 0;
            int stock = p.optInt("stock", 10);
            cardsHtml.append("<div class='pcard'>")
                     .append("<div class='pimg'>")
                     .append("<button type='button' class='pwish' data-wishlist='").append(esc(pid)).append("'>&#9825;</button>")
                     .append(disc > 0 ? "<span class='pdisc'>-" + disc + "%</span>" : "")
                     .append("<img src='").append(esc(p.optString("image_url", ""))).append("' alt='").append(esc(pname)).append("' data-open-detail='").append(esc(pid)).append("'>")
                     .append("</div><div class='pbody'>")
                     .append("<div class='pmeta'><span>").append(esc(p.optString("category", "Featured"))).append("</span><span>")
                     .append(stock <= 0 ? "Out of Stock" : "Stock: " + stock).append("</span></div>")
                     .append("<h3 data-open-detail='").append(esc(pid)).append("'>").append(esc(pname)).append("</h3>")
                     .append("<div class='pprice'><strong>৳").append(String.format(Locale.US, "%.2f", pr)).append("</strong>")
                     .append(op > pr ? " <span class='old-price'>৳" + String.format(Locale.US, "%.2f", op) + "</span>" : "")
                     .append("</div><div class='pacts'>")
                     .append(stock <= 0
                             ? "<button type='button' class='btn-cart disabled' disabled>Out of Stock</button>"
                             : "<button type='button' class='btn-cart' data-add-cart='" + esc(pid) + "'>+ Add to Cart</button>")
                     .append("<button type='button' class='btn-det' data-open-detail='").append(esc(pid)).append("'>Details</button>")
                     .append("</div></div></div>");
        }
        if (cardsHtml.length() == 0) {
            cardsHtml.append("<p style='grid-column:1/-1;text-align:center;padding:30px;color:").append(textMuted).append(";'>No products available right now.</p>");
        }

        StringBuilder outHtml = new StringBuilder();
        JSONArray outs = st.optJSONArray("outlets");
        if (outs != null) {
            for (int i = 0; i < outs.length(); i++) {
                JSONObject o = outs.optJSONObject(i);
                if (o == null) continue;
                String mapsUrl = "https://www.google.com/maps/search/?api=1&query=" + urlEnc(o.optString("address", o.optString("name", "")));
                outHtml.append("<div class='ocard'><h4>").append(esc(o.optString("name", "Outlet")))
                       .append("</h4><p>📍 ").append(esc(o.optString("address", ""))).append("</p><p>📞 ")
                       .append(esc(o.optString("phone", ""))).append("</p><a href='").append(mapsUrl)
                       .append("' target='_blank' class='btn-dir'>Get Directions ↗</a></div>");
            }
        }

        String heroBlock = isMinimal
                ? "<section class='hero-split'><div class='hero-split-txt'><div style='font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#78716c;margin-bottom:10px;'>CURATED EDITION</div><h1>"
                  + esc(heroTitle) + "</h1><p>" + esc(heroSub) + "</p><a href='#products-sec' class='hero-btn'>Explore Collection</a></div><div class='hero-split-img'><img src='" + esc(banner) + "' alt='Banner'></div></section>"
                : "<section class='hero-full'><img src='" + esc(banner) + "' alt='Banner'><div class='hero-ov'><h1>" + esc(heroTitle) + "</h1><p>" + esc(heroSub) + "</p><a href='#products-sec' class='hero-btn'>Shop Now →</a></div></section>";

        String shopMetaJson = "{\"id\":\"" + esc(shopId) + "\",\"name\":\"" + esc(shopName) + "\",\"subdomain\":\"" + esc(sub) + "\",\"shipping_fee\":" + shipFee + ",\"free_shipping_threshold\":" + freeThresh + "}";

        return "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'>"
                + "<title>" + esc(shopName) + "</title>"
                + "<style>"
                + "*{margin:0;padding:0;box-sizing:border-box;}"
                + "body{font-family:Inter,Arial,sans-serif;background:" + pageBg + ";color:" + textMain + ";}"
                + ".nav{position:sticky;top:0;z-index:100;background:" + navBg + ";color:" + navText + ";border-bottom:" + cardBorder + ";padding:12px 18px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;}"
                + ".logo{font-family:" + fontHead + ";font-size:21px;font-weight:800;color:" + navText + ";text-decoration:none;}"
                + ".nav-right{display:flex;align-items:center;gap:10px;}"
                + ".ibtn{position:relative;background:none;border:none;color:" + navText + ";font-size:19px;cursor:pointer;padding:4px 6px;}"
                + ".badge-c{position:absolute;top:-4px;right:-6px;background:" + (isDark ? accent : "#111") + ";color:" + (isDark ? "#020617" : "#fff") + ";font-size:10px;font-weight:700;min-width:17px;height:17px;border-radius:999px;display:inline-flex;align-items:center;justify-content:center;padding:0 4px;}"
                + ".search-bar{width:100%;max-width:420px;padding:8px 14px;border-radius:999px;border:" + cardBorder + ";background:" + surface + ";color:" + textMain + ";font-size:13px;}"
                + ".hero-full{position:relative;margin:16px auto;max-width:1200px;border-radius:14px;overflow:hidden;height:240px;}"
                + ".hero-full img{width:100%;height:100%;object-fit:cover;}"
                + ".hero-ov{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,0.72),rgba(0,0,0,0.2));color:#fff;padding:24px;display:flex;flex-direction:column;justify-content:center;}"
                + ".hero-ov h1{font-family:" + fontHead + ";font-size:28px;margin-bottom:8px;}.hero-ov p{font-size:13.5px;opacity:0.9;margin-bottom:14px;}"
                + ".hero-split{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;border-bottom:" + cardBorder + ";}"
                + ".hero-split-txt{padding:36px 28px;background:#fafaf9;display:flex;flex-direction:column;justify-content:center;}.hero-split-txt h1{font-family:" + fontHead + ";font-size:30px;margin-bottom:10px;}.hero-split-txt p{font-size:13.5px;color:#57534e;margin-bottom:18px;}"
                + ".hero-split-img img{width:100%;height:100%;min-height:220px;object-fit:cover;display:block;}"
                + ".hero-btn{display:inline-block;width:fit-content;background:" + accent + ";color:" + accentText + ";padding:10px 20px;border-radius:" + (isMinimal ? "2px" : "999px") + ";text-decoration:none;font-weight:700;font-size:12.5px;}"
                + ".wrap{max-width:1200px;margin:0 auto;padding:20px 18px;}"
                + ".cats{display:flex;gap:8px;overflow-x:auto;padding-bottom:8px;margin-bottom:18px;}"
                + ".cat-pill{text-decoration:none;padding:7px 14px;border-radius:" + (isMinimal ? "2px" : "999px") + ";border:" + cardBorder + ";background:" + surface + ";color:" + textMain + ";font-size:12px;font-weight:600;white-space:nowrap;}"
                + ".cat-pill.active{background:" + accent + ";color:" + accentText + ";border-color:" + accent + ";}"
                + ".pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px;margin-bottom:32px;}"
                + ".pcard{background:" + surface + ";border:" + cardBorder + ";border-radius:" + (isMinimal ? "4px" : "14px") + ";overflow:hidden;display:flex;flex-direction:column;}"
                + ".pimg{position:relative;height:210px;background:" + surfaceAlt + ";}.pimg img{width:100%;height:100%;object-fit:cover;cursor:pointer;}"
                + ".pwish{position:absolute;top:8px;right:8px;width:30px;height:30px;border-radius:50%;border:none;background:rgba(255,255,255,0.9);cursor:pointer;font-size:16px;}.pwish.wished{color:#ef4444;}"
                + ".pdisc{position:absolute;top:8px;left:8px;background:#ef4444;color:#fff;font-size:10px;font-weight:700;padding:3px 7px;border-radius:6px;}"
                + ".pbody{padding:12px;display:flex;flex-direction:column;flex:1;}"
                + ".pmeta{display:flex;justify-content:space-between;font-size:11px;color:" + textMuted + ";margin-bottom:5px;}"
                + ".pbody h3{font-family:" + fontHead + ";font-size:14.5px;margin-bottom:6px;cursor:pointer;}"
                + ".pprice{font-size:16px;margin-bottom:10px;}.old-price{font-size:12px;color:#ef4444;text-decoration:line-through;}"
                + ".pacts{display:flex;gap:6px;margin-top:auto;}"
                + ".btn-cart{flex:1;background:" + accent + ";color:" + accentText + ";border:none;padding:8px 10px;border-radius:" + (isMinimal ? "2px" : "8px") + ";font-weight:700;font-size:12px;cursor:pointer;}"
                + ".btn-cart.disabled{background:#94a3b8;color:#fff;cursor:not-allowed;}"
                + ".btn-det{background:" + surfaceAlt + ";color:" + textMain + ";border:" + cardBorder + ";padding:8px 10px;border-radius:" + (isMinimal ? "2px" : "8px") + ";font-size:12px;font-weight:600;cursor:pointer;}"
                + ".outlets{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-bottom:28px;}"
                + ".ocard{background:" + surface + ";border:" + cardBorder + ";border-radius:12px;padding:16px;font-size:13px;}.ocard p{color:" + textMuted + ";margin:5px 0;}"
                + ".btn-dir{display:inline-block;margin-top:6px;color:" + (isDark ? accent : "#d97706") + ";font-weight:700;font-size:12px;text-decoration:none;}"
                + "footer{background:" + (isMinimal ? "#f5f5f4" : "#0f172a") + ";color:" + (isMinimal ? "#1c1917" : "#e2e8f0") + ";padding:28px 18px;text-align:center;font-size:12.5px;}"
                + ".backdrop{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.58);z-index:900;}.backdrop.active{display:block;}"
                + ".drawer{display:none;position:fixed;top:0;right:0;width:390px;max-width:95vw;height:100vh;background:" + surface + ";color:" + textMain + ";z-index:950;flex-direction:column;}.drawer.active{display:flex;}"
                + ".dhdr{padding:15px 18px;border-bottom:" + cardBorder + ";display:flex;justify-content:space-between;align-items:center;}"
                + ".dbody{flex:1;overflow-y:auto;padding:14px 18px;}.dfoot{padding:14px 18px;border-top:" + cardBorder + ";background:" + surfaceAlt + ";}"
                + ".mbox{display:none;position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);width:520px;max-width:94vw;max-height:88vh;overflow-y:auto;background:" + surface + ";color:" + textMain + ";border-radius:14px;padding:20px;z-index:960;}.mbox.active{display:block;}"
                + ".fld{margin-bottom:10px;}.fld label{display:block;font-size:12px;font-weight:600;margin-bottom:4px;}.fld input,.fld textarea{width:100%;padding:9px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;background:" + surface + ";color:" + textMain + ";}"
                + ".toast{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#0f172a;color:#fff;padding:9px 18px;border-radius:999px;font-size:12.5px;z-index:1100;display:none;max-width:90vw;text-align:center;}.toast.show{display:block;}"
                + "@media(max-width:720px){"
                + ".nav{padding:10px 12px;gap:8px;}"
                + ".logo{font-size:18px;}"
                + ".nav form{order:3;flex:1 0 100%!important;max-width:100%!important;}"
                + ".search-bar{max-width:100%;font-size:14px;padding:9px 14px;}"
                + ".hero-full{margin:10px 12px;height:185px;border-radius:12px;}"
                + ".hero-ov{padding:16px;}.hero-ov h1{font-size:21px;}.hero-ov p{font-size:12.5px;margin-bottom:10px;}"
                + ".hero-split{grid-template-columns:1fr;}.hero-split-txt{padding:22px 16px;}.hero-split-txt h1{font-size:23px;}"
                + ".wrap{padding:14px 12px;}"
                + ".pgrid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-bottom:24px;}"
                + ".pimg{height:148px;}"
                + ".pbody{padding:9px;}"
                + ".pmeta{font-size:10px;}"
                + ".pbody h3{font-size:13px;line-height:1.3;}"
                + ".pprice{font-size:14px;margin-bottom:8px;}"
                + ".pacts{flex-direction:column;gap:5px;}"
                + ".btn-cart,.btn-det{width:100%;padding:8px 6px;font-size:11.5px;}"
                + ".outlets{grid-template-columns:1fr;}"
                + ".drawer{width:100vw;max-width:100vw;height:100dvh;}"
                + ".mbox{width:94vw;padding:16px;}"
                + "#inv-modal{width:100vw!important;max-width:100vw!important;height:100dvh!important;max-height:100dvh!important;border-radius:0!important;}"
                + "#inv-fr{height:calc(100dvh - 48px)!important;}"
                + "}"
                + "</style></head><body>"
                + "<header class='nav'><a href='/s/" + esc(sub) + "' class='logo'>" + esc(shopName) + "</a>"
                + "<form method='GET' action='/s/" + esc(sub) + "' style='flex:1;max-width:360px;'><input name='q' class='search-bar' value='" + esc(query) + "' placeholder='Search products...'></form>"
                + "<div class='nav-right'><button type='button' class='ibtn' id='open-track-btn' title='Track Order' style='font-size:12px;font-weight:700;'>Track</button>"
                + "<button type='button' class='ibtn' id='open-wishlist-btn'>♡<span class='badge-c' id='wishlist-count'>0</span></button>"
                + "<button type='button' class='ibtn' id='open-cart-btn'>🛍<span class='badge-c' id='cart-count'>0</span></button></div></header>"
                + heroBlock
                + "<div class='wrap' id='products-sec'><div class='cats'>" + catsHtml + "</div><div class='pgrid'>" + cardsHtml + "</div>"
                + "<h3 style='margin-bottom:12px;'>Our Outlets</h3><div class='outlets'>" + outHtml + "</div></div>"
                + "<footer><p style='margin-bottom:8px;'>" + esc(email) + " • Free shipping on ৳" + String.format(Locale.US, "%.0f", freeThresh) + "+</p>"
                + "<form id='nl-form' style='display:flex;gap:6px;max-width:340px;margin:0 auto 12px;'><input id='nl-email' type='email' required placeholder='Subscribe email...' style='flex:1;padding:8px 12px;border-radius:999px;border:1px solid #cbd5e1;'><button type='submit' class='btn-cart' style='flex:0 0 auto;padding:8px 14px;'>Join</button></form>"
                + "<div>" + esc(footerText) + "</div></footer>"
                + "<div class='backdrop' id='backdrop'></div>"
                + "<aside class='drawer' id='cart-drawer'><div class='dhdr'><h3>Cart (<span id='dc-cnt'>0</span>)</h3><button type='button' class='ibtn' data-close>&times;</button></div>"
                + "<div class='dbody'><div id='cart-list'></div><div id='chk-box' style='display:none;margin-top:14px;border-top:" + cardBorder + ";padding-top:12px;'>"
                + "<form id='chk-form'><div class='fld'><label>Full Name *</label><input id='chk-name' required></div>"
                + "<div class='fld'><label>Phone *</label><input id='chk-phone' required></div>"
                + "<div class='fld'><label>Address *</label><textarea id='chk-addr' rows='2' required></textarea></div>"
                + "<button type='submit' class='btn-cart' style='width:100%;padding:11px;'>Place Order (Cash on Delivery)</button></form></div>"
                + "<div id='ord-ok' style='display:none;padding:12px;background:#ecfdf5;color:#065f46;border-radius:10px;margin-top:10px;font-size:13px;'></div></div>"
                + "<div class='dfoot'><div style='display:flex;gap:6px;margin-bottom:8px;'><input id='cpn-in' placeholder='Coupon code' style='flex:1;padding:7px;border:1px solid #cbd5e1;border-radius:6px;text-transform:uppercase;'><button type='button' id='cpn-btn' class='btn-cart' style='flex:0 0 auto;'>Apply</button></div>"
                + "<div id='cpn-msg' style='font-size:11px;margin-bottom:6px;'></div>"
                + "<div style='display:flex;justify-content:space-between;font-size:13px;'><span>Subtotal</span><span id='s-sub'>৳0.00</span></div>"
                + "<div style='display:flex;justify-content:space-between;font-size:13px;'><span>Shipping</span><span id='s-ship'>৳0.00</span></div>"
                + "<div style='display:flex;justify-content:space-between;font-size:15px;font-weight:800;margin:6px 0 10px;'><span>Grand Total</span><span id='s-grand'>৳0.00</span></div>"
                + "<button type='button' id='go-chk' class='btn-cart' style='width:100%;padding:11px;'>Proceed to Checkout</button></div></aside>"
                + "<aside class='drawer' id='wish-drawer'><div class='dhdr'><h3>Wishlist</h3><button type='button' class='ibtn' data-close>&times;</button></div><div class='dbody' id='wish-list'></div></aside>"
                + "<div class='mbox' id='det-modal'><div style='display:flex;justify-content:space-between;margin-bottom:10px;'><h3 id='det-title'>Details</h3><button type='button' class='ibtn' data-close>&times;</button></div><div id='det-body'></div></div>"
                + "<div class='mbox' id='trk-modal'><div style='display:flex;justify-content:space-between;margin-bottom:10px;'><h3>Track Order</h3><button type='button' class='ibtn' data-close>&times;</button></div>"
                + "<form id='trk-form' style='display:flex;gap:6px;margin-bottom:12px;'><input id='trk-in' required placeholder='ZB-YYYYMMDD-XXXXXX' style='flex:1;padding:9px;border:1px solid #cbd5e1;border-radius:8px;'><button type='submit' class='btn-cart' style='flex:0 0 auto;'>Track</button></form><div id='trk-res'></div></div>"
                + "<div class='mbox' id='inv-modal' style='width:92vw;height:86vh;padding:0;overflow:hidden;'><div style='background:#0f172a;color:#fff;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;'><strong>🧾 Invoice</strong><div><button type='button' onclick=\"if(window.AndroidBridge){window.AndroidBridge.printPage('Invoice');}else{document.getElementById('inv-fr').contentWindow.print();}\" style='background:#ffe000;color:#0f172a;border:none;padding:5px 12px;border-radius:6px;font-weight:700;font-size:12px;margin-right:8px;'>🖨️ Print</button><button type='button' class='ibtn' data-close style='color:#fff;'>&times;</button></div></div><iframe id='inv-fr' src='about:blank' style='width:100%;height:calc(86vh - 46px);border:none;'></iframe></div>"
                + "<div class='toast' id='toast'></div>"
                + "<script>"
                + "const PRODS=" + clientProds.toString().replace("</", "<\\/") + ";const SHOP=" + shopMetaJson + ";"
                + "let cart=JSON.parse(localStorage.getItem('c_'+SHOP.subdomain)||'[]'),wish=JSON.parse(localStorage.getItem('w_'+SHOP.subdomain)||'[]'),cpn='';"
                + "const $=id=>document.getElementById(id);const toast=m=>{const t=$('toast');t.textContent=m;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2400);};"
                + "const save=()=>{localStorage.setItem('c_'+SHOP.subdomain,JSON.stringify(cart));localStorage.setItem('w_'+SHOP.subdomain,JSON.stringify(wish));};"
                + "const closeAll=()=>{['backdrop','cart-drawer','wish-drawer','det-modal','trk-modal','inv-modal'].forEach(i=>$(i).classList.remove('active'));};"
                + "$('backdrop').onclick=closeAll;document.querySelectorAll('[data-close]').forEach(b=>b.onclick=closeAll);"
                + "function openInv(id){closeAll();$('inv-fr').src='/invoice/'+id+'?embed=1';$('backdrop').classList.add('active');$('inv-modal').classList.add('active');}"
                + "async function syncCalc(){const r=await fetch('/api/calculate-cart',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({shop_id:SHOP.id,items:cart,coupon_code:cpn})});if(!r.ok)return;const d=await r.json();$('cart-count').textContent=d.item_count;$('dc-cnt').textContent=d.item_count;$('s-sub').textContent='৳'+d.subtotal.toFixed(2);$('s-ship').textContent=d.shipping===0&&d.item_count>0?'FREE':'৳'+d.shipping.toFixed(2);$('s-grand').textContent='৳'+d.grand_total.toFixed(2);$('cpn-msg').textContent=d.coupon_discount>0?('Coupon -৳'+d.coupon_discount.toFixed(2)):(d.coupon_error||'');}"
                + "function renderCart(){const l=$('cart-list');if(!cart.length){l.innerHTML='<p style=\"text-align:center;color:#64748b;margin-top:20px;\">Cart is empty.</p>';$('chk-box').style.display='none';}else{l.innerHTML=cart.map((it,i)=>`<div style='display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #e2e8f0;align-items:center;'><img src='${it.image_url}' style='width:50px;height:50px;object-fit:cover;border-radius:8px;'><div style='flex:1;font-size:13px;'><strong>${it.name}</strong><div>৳${Number(it.price).toFixed(2)} × ${it.quantity}</div><div style='margin-top:4px;'><button onclick='chgQty(${i},-1)'>-</button> ${it.quantity} <button onclick='chgQty(${i},1)'>+</button> <button onclick='remIt(${i})' style='color:#ef4444;border:none;background:none;margin-left:8px;'>Remove</button></div></div></div>`).join('');}syncCalc();}"
                + "function addCart(id,q){const p=PRODS.find(x=>x.id===id);if(!p||p.stock<=0){toast('Out of stock');return;}const ex=cart.find(x=>x.product_id===id);if(ex)ex.quantity+=(q||1);else cart.push({product_id:p.id,name:p.name,price:p.price,old_price:p.old_price,image_url:p.image_url,quantity:q||1});save();renderCart();toast('Added '+p.name);}"
                + "window.chgQty=(i,d)=>{cart[i].quantity+=d;if(cart[i].quantity<=0)cart.splice(i,1);save();renderCart();};window.remIt=i=>{cart.splice(i,1);save();renderCart();};window.openInv=openInv;"
                + "function updWish(){$('wishlist-count').textContent=wish.length;document.querySelectorAll('[data-wishlist]').forEach(b=>{const a=wish.includes(b.dataset.wishlist);b.classList.toggle('wished',a);b.innerHTML=a?'&#9829;':'&#9825;';});$('wish-list').innerHTML=wish.length?wish.map(id=>{const p=PRODS.find(x=>x.id===id);return p?`<div style='display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #e2e8f0;'><img src='${p.image_url}' style='width:48px;height:48px;object-fit:cover;border-radius:8px;'><div style='flex:1;font-size:13px;'><strong>${p.name}</strong><div>৳${p.price.toFixed(2)}</div><button class='btn-cart' style='margin-top:4px;' onclick=\"addCart('${p.id}',1)\">Add</button></div></div>`:'';}).join(''):'<p style=\"text-align:center;color:#64748b;margin-top:20px;\">Wishlist is empty.</p>';}"
                + "document.querySelectorAll('[data-add-cart]').forEach(b=>b.onclick=()=>addCart(b.dataset.addCart,1));"
                + "document.querySelectorAll('[data-wishlist]').forEach(b=>b.onclick=()=>{const id=b.dataset.wishlist;wish=wish.includes(id)?wish.filter(x=>x!==id):[...wish,id];save();updWish();});"
                + "document.querySelectorAll('[data-open-detail]').forEach(el=>el.onclick=()=>{const p=PRODS.find(x=>x.id===el.dataset.openDetail);if(!p)return;closeAll();$('det-title').textContent=p.name;$('det-body').innerHTML=`<img src='${p.image_url}' style='width:100%;height:220px;object-fit:cover;border-radius:10px;margin-bottom:12px;'><p style='font-size:13px;margin-bottom:10px;'>${p.description||''}</p><div style='font-size:20px;font-weight:800;margin-bottom:12px;'>৳${p.price.toFixed(2)}</div><button class='btn-cart' style='width:100%;padding:11px;' onclick=\"addCart('${p.id}',1);closeAll();\">+ Add to Cart</button>`;$('backdrop').classList.add('active');$('det-modal').classList.add('active');});"
                + "$('open-cart-btn').onclick=()=>{closeAll();renderCart();$('backdrop').classList.add('active');$('cart-drawer').classList.add('active');};"
                + "$('open-wishlist-btn').onclick=()=>{closeAll();updWish();$('backdrop').classList.add('active');$('wish-drawer').classList.add('active');};"
                + "$('open-track-btn').onclick=()=>{closeAll();$('backdrop').classList.add('active');$('trk-modal').classList.add('active');};"
                + "$('go-chk').onclick=()=>{if(cart.length)$('chk-box').style.display='block';};"
                + "$('cpn-btn').onclick=()=>{cpn=$('cpn-in').value.trim().toUpperCase();syncCalc();};"
                + "$('chk-form').onsubmit=async e=>{e.preventDefault();const r=await fetch('/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({shop_id:SHOP.id,customer_name:$('chk-name').value,customer_phone:$('chk-phone').value,customer_address:$('chk-addr').value,coupon_code:cpn,items:cart})});const d=await r.json();if(r.ok){cart=[];save();renderCart();$('chk-form').reset();$('chk-box').style.display='none';$('ord-ok').style.display='block';$('ord-ok').innerHTML=`<strong>🎉 Order Confirmed!</strong><br>No: <strong>${d.order.order_number}</strong> • Total: ৳${Number(d.order.grand_total).toFixed(2)}<br><button class='btn-cart' style='margin-top:8px;' onclick=\"openInv('${d.order.id}')\">🧾 View Invoice</button>`;toast('Order placed!');}else toast(d.error||'Failed');};"
                + "$('trk-form').onsubmit=async e=>{e.preventDefault();const r=await fetch('/api/orders?order_number='+encodeURIComponent($('trk-in').value.trim()));const d=await r.json();const o=(d.orders||[])[0];$('trk-res').innerHTML=o?`<div style='border:1px solid #cbd5e1;padding:12px;border-radius:8px;font-size:13px;'><strong>${o.order_number}</strong> — <strong>${o.status}</strong><br>${o.customer_name} • ৳${Number(o.grand_total).toFixed(2)}<br><button class='btn-cart' style='margin-top:8px;' onclick=\"openInv('${o.id}')\">🧾 View Invoice</button></div>`:'<p style=\"color:#ef4444;font-size:13px;\">Order not found.</p>';};"
                + "$('nl-form').onsubmit=async e=>{e.preventDefault();await fetch('/api/subscribers',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({shop_id:SHOP.id,email:$('nl-email').value})});$('nl-email').value='';toast('Subscribed!');};"
                + "updWish();syncCalc();"
                + "</script></body></html>";
    }
}
