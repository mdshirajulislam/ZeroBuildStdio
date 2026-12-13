package com.zerobuild.studio;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TimeZone;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class LocalSaasServer {

    private static final String ADMIN_EMAIL = "admin@zerobuild.com";
    private static final String ADMIN_PASSWORD = "Admin@2026";
    private static final List<String> ALL_FEATURES = Arrays.asList(
            "custom_themes", "coupons_marketing", "analytics_pro", "inventory_variants"
    );

    private final Context context;
    private final File dbFile;
    private final ExecutorService pool = Executors.newCachedThreadPool();
    private final Map<String, JSONObject> sessions = new HashMap<>();

    private ServerSocket serverSocket;
    private volatile boolean running = false;
    private int boundPort = 8765;
    private JSONObject db;
    private byte[] dashboardHtmlBytes;

    public LocalSaasServer(Context context) {
        this.context = context;
        this.dbFile = new File(context.getFilesDir(), "zerobuild_db.json");
        loadDashboardAsset();
        loadDb();
    }

    private void loadDashboardAsset() {
        try (InputStream is = context.getAssets().open("dashboard.html")) {
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = is.read(buf)) > 0) bos.write(buf, 0, n);
            dashboardHtmlBytes = bos.toByteArray();
        } catch (Exception e) {
            dashboardHtmlBytes = ("<html><body><h2>ZeroBuildStdio Asset Error: " + e.getMessage() + "</h2></body></html>").getBytes(StandardCharsets.UTF_8);
        }
    }

    private synchronized void loadDb() {
        try {
            if (dbFile.exists()) {
                byte[] raw = readAllBytes(new FileInputStream(dbFile));
                db = new JSONObject(new String(raw, StandardCharsets.UTF_8));
                ensureCollections();
                return;
            }
        } catch (Exception ignored) {
        }
        db = new JSONObject();
        ensureCollections();
        seedInitialDemoShop();
        saveDb();
    }

    private void ensureCollections() {
        try {
            for (String k : new String[]{"shops", "products", "orders", "coupons", "reviews", "subscribers", "users", "saas_purchases"}) {
                if (!db.has(k)) db.put(k, new JSONArray());
            }
            if (!db.has("platform_config")) {
                db.put("platform_config", defaultPlatformConfig());
            }
        } catch (Exception ignored) {
        }
    }

    private JSONObject defaultPlatformConfig() throws Exception {
        JSONObject cfg = new JSONObject();
        cfg.put("platform_name", "ZeroBuildStdio");
        cfg.put("login_heading", "⚡ ZeroBuildStdio SaaS");
        cfg.put("platform_tagline", "Sign in as a User to build & unlock features, or sign in as Admin for full access.");
        cfg.put("dashboard_heading", "Dashboard & Analytics");
        cfg.put("feature_store_heading", "SaaS Feature Store & Billing");
        cfg.put("feature_store_subtitle", "Unlock powerful pro modules to grow your online store.");
        cfg.put("announcement_banner", "");
        cfg.put("primary_color", "#7c3aed");
        cfg.put("accent_color", "#ffe000");
        cfg.put("sidebar_bg", "#ffffff");
        cfg.put("page_bg", "#f1f5f9");
        cfg.put("auth_bg_start", "#0f172a");
        cfg.put("auth_bg_end", "#581c87");
        cfg.put("bundle_name", "All-Access Pro Bundle");
        cfg.put("bundle_description", "Unlock all 4 pro modules at once — Themes, Coupons, SVG Analytics/Invoices/CSV & Variants/Shipping.");
        cfg.put("bundle_price", 1199.0);
        cfg.put("maintenance_title", "Store Temporarily Closed");
        cfg.put("maintenance_message", "We are currently updating our store. Please check back again soon!");

        JSONObject feats = new JSONObject();
        feats.put("custom_themes", new JSONObject().put("name", "Multi-Theme & Live Customizer").put("price", 499.0).put("icon", "🎨").put("description", "Unlock Minimalist White & Dark Tech themes and storefront editor."));
        feats.put("coupons_marketing", new JSONObject().put("name", "Coupons & Newsletter Marketing").put("price", 399.0).put("icon", "🎟️").put("description", "Unlock promo codes and newsletter subscriber management."));
        feats.put("analytics_pro", new JSONObject().put("name", "SVG Analytics, Invoices & CSV Export").put("price", 599.0).put("icon", "📊").put("description", "Unlock SVG charts, printable A4 invoices, and CSV exports."));
        feats.put("inventory_variants", new JSONObject().put("name", "Variants & Custom Shipping Rules").put("price", 299.0).put("icon", "📦").put("description", "Unlock product variants, quick stock +/- controls, and custom shipping."));
        cfg.put("features", feats);
        return cfg;
    }

    private void seedInitialDemoShop() {
        try {
            JSONArray shops = db.getJSONArray("shops");
            if (shops.length() > 0) return;
            String sid = "demo-shop-myshop";
            JSONObject shop = buildShopObject(sid, "admin-root", "Stolen Fashion", "admin@stolen.com", "myshop", "stolen", "#ffe000");
            shops.put(shop);
            seedDemoProducts(sid);
        } catch (Exception ignored) {
        }
    }

    private JSONObject buildShopObject(String id, String ownerId, String name, String email, String sub, String theme, String color) throws Exception {
        JSONObject shop = new JSONObject();
        shop.put("id", id);
        shop.put("owner_id", ownerId);
        shop.put("name", name);
        shop.put("email", email);
        shop.put("subdomain", sub);
        shop.put("theme", theme);
        shop.put("status", "active");

        JSONObject st = new JSONObject();
        st.put("hero_title", "Welcome to " + name);
        st.put("hero_subtitle", "Discover our curated collection with fast nationwide delivery.");
        st.put("primary_color", color);
        st.put("shipping_fee", 60.0);
        st.put("free_shipping_threshold", 1500.0);
        st.put("banner_url", "https://images.unsplash.com/photo-1523381210434-271e8be1f52b?q=80&w=1200&auto=format&fit=crop");
        st.put("footer_text", "© 2026 " + name + ". All rights reserved.");

        JSONArray cats = new JSONArray();
        cats.put(new JSONObject().put("name", "Polo Tshirt").put("image", "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop").put("count", "2 Products"));
        cats.put(new JSONObject().put("name", "Pant").put("image", "https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?q=80&w=200&auto=format&fit=crop").put("count", "1 Product"));
        cats.put(new JSONObject().put("name", "Baggy Pant").put("image", "https://images.unsplash.com/photo-1542272604-787c3835535d?q=80&w=200&auto=format&fit=crop").put("count", "1 Product"));
        st.put("categories", cats);

        JSONArray outs = new JSONArray();
        outs.put(new JSONObject().put("name", name + " Flagship").put("address", "X Block, Halishahar, Chattogram").put("phone", "+88018123456"));
        outs.put(new JSONObject().put("name", "Dhaka Hub").put("address", "Mirpur 2, Dhaka").put("phone", "+8801711223344"));
        st.put("outlets", outs);
        st.put("brands", new JSONArray());
        st.put("labels", new JSONArray());
        shop.put("settings", st);
        return shop;
    }

    private void seedDemoProducts(String shopId) throws Exception {
        JSONArray prods = db.getJSONArray("products");
        String[][] demos = {
                {"Earth Element - Graphic Tee", "380", "450", "Polo Tshirt", "15", "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=600&auto=format&fit=crop"},
                {"SPIDERMAN - Superhero Tshirt", "380", "450", "Polo Tshirt", "12", "https://images.unsplash.com/photo-1562157873-818bc0726f68?q=80&w=600&auto=format&fit=crop"},
                {"Naruto- Anime Tshirt", "380", "450", "Pant", "8", "https://images.unsplash.com/photo-1576566588028-4147f3842f27?q=80&w=600&auto=format&fit=crop"},
                {"BANGLADESH Printed TSHIRT", "380", "450", "Baggy Pant", "20", "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?q=80&w=600&auto=format&fit=crop"}
        };
        for (String[] d : demos) {
            JSONObject p = new JSONObject();
            p.put("id", UUID.randomUUID().toString());
            p.put("shop_id", shopId);
            p.put("name", d[0]);
            p.put("price", Double.parseDouble(d[1]));
            p.put("old_price", Double.parseDouble(d[2]));
            p.put("category", d[3]);
            p.put("brand", "ZeroBuild");
            p.put("badge", "stolen");
            p.put("stock", Integer.parseInt(d[4]));
            p.put("variants", new JSONArray(Arrays.asList("S", "M", "L", "XL")));
            p.put("image_url", d[5]);
            p.put("description", "Premium quality cotton streetwear from ZeroBuildStdio.");
            prods.put(p);
        }
    }

    private synchronized void saveDb() {
        try (FileOutputStream fos = new FileOutputStream(dbFile)) {
            fos.write(db.toString().getBytes(StandardCharsets.UTF_8));
        } catch (Exception ignored) {
        }
    }

    public int start() {
        try {
            serverSocket = new ServerSocket(8765, 50, InetAddress.getByName("127.0.0.1"));
        } catch (IOException e) {
            try {
                serverSocket = new ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"));
            } catch (IOException ex) {
                throw new RuntimeException(ex);
            }
        }
        boundPort = serverSocket.getLocalPort();
        running = true;
        pool.execute(() -> {
            while (running) {
                try {
                    Socket sock = serverSocket.accept();
                    pool.execute(() -> handleClient(sock));
                } catch (IOException ignored) {
                }
            }
        });
        return boundPort;
    }

    public void stop() {
        running = false;
        try {
            if (serverSocket != null) serverSocket.close();
        } catch (Exception ignored) {
        }
        pool.shutdownNow();
    }

    private void handleClient(Socket socket) {
        try (Socket s = socket;
             BufferedInputStream in = new BufferedInputStream(s.getInputStream());
             OutputStream out = s.getOutputStream()) {

            String reqLine = readLine(in);
            if (reqLine == null || reqLine.isEmpty()) return;
            String[] parts = reqLine.split(" ");
            if (parts.length < 2) return;
            String method = parts[0].toUpperCase(Locale.US);
            String fullPath = parts[1];

            Map<String, String> headers = new HashMap<>();
            String line;
            while ((line = readLine(in)) != null && !line.isEmpty()) {
                int idx = line.indexOf(':');
                if (idx > 0) {
                    headers.put(line.substring(0, idx).trim().toLowerCase(Locale.US), line.substring(idx + 1).trim());
                }
            }

            int contentLen = 0;
            if (headers.containsKey("content-length")) {
                try { contentLen = Integer.parseInt(headers.get("content-length")); } catch (Exception ignored) {}
            }
            byte[] bodyBytes = new byte[contentLen];
            int read = 0;
            while (read < contentLen) {
                int r = in.read(bodyBytes, read, contentLen - read);
                if (r < 0) break;
                read += r;
            }
            String bodyStr = new String(bodyBytes, StandardCharsets.UTF_8);

            String path = fullPath;
            Map<String, String> query = new HashMap<>();
            int qIdx = fullPath.indexOf('?');
            if (qIdx >= 0) {
                path = fullPath.substring(0, qIdx);
                for (String pair : fullPath.substring(qIdx + 1).split("&")) {
                    int eq = pair.indexOf('=');
                    if (eq > 0) {
                        query.put(urlDec(pair.substring(0, eq)), urlDec(pair.substring(eq + 1)));
                    }
                }
            }

            dispatch(method, path, query, headers, bodyStr, out);
        } catch (Exception ignored) {
        }
    }

    private void dispatch(String method, String path, Map<String, String> query, Map<String, String> headers, String bodyStr, OutputStream out) throws Exception {
        if ("OPTIONS".equals(method)) {
            sendResponse(out, 204, "text/plain", new byte[0], null);
            return;
        }
        JSONObject session = getSession(headers);
        JSONObject body = bodyStr.trim().startsWith("{") ? new JSONObject(bodyStr) : new JSONObject();

        // Pages
        if ("GET".equals(method) && "/".equals(path)) {
            sendResponse(out, 200, "text/html; charset=utf-8", dashboardHtmlBytes, null);
            return;
        }
        if ("GET".equals(method) && path.startsWith("/s/") && path.endsWith("/manifest.json")) {
            String sub = path.substring(3).split("/")[0];
            JSONObject shop = findShopBySubdomain(sub);
            if (shop == null) { sendJson(out, 404, err("Store not found"), null); return; }
            JSONObject st = shop.optJSONObject("settings");
            JSONObject man = new JSONObject()
                    .put("name", shop.optString("name", "Store"))
                    .put("short_name", shop.optString("name", "Store"))
                    .put("start_url", "/s/" + sub)
                    .put("display", "standalone")
                    .put("background_color", "#ffffff")
                    .put("theme_color", st != null ? st.optString("primary_color", "#ffe000") : "#ffe000");
            sendJson(out, 200, man, null);
            return;
        }
        if ("GET".equals(method) && path.startsWith("/s/")) {
            String sub = path.substring(3).split("/")[0];
            JSONObject shop = findShopBySubdomain(sub);
            if (shop == null) { sendJson(out, 404, err("Store not found"), null); return; }
            if ("inactive".equals(shop.optString("status", "active"))) {
                String html = StorefrontRenderer.renderMaintenancePage(shop, db.getJSONObject("platform_config"));
                sendResponse(out, 503, "text/html; charset=utf-8", html.getBytes(StandardCharsets.UTF_8), null);
                return;
            }
            List<JSONObject> prods = getProductsForShop(shop.optString("id", ""));
            String html = StorefrontRenderer.renderStorefront(shop, prods, query.get("q"), query.get("category"), query.get("sort"));
            sendResponse(out, 200, "text/html; charset=utf-8", html.getBytes(StandardCharsets.UTF_8), null);
            return;
        }
        if ("GET".equals(method) && path.startsWith("/invoice/")) {
            String oid = path.substring(9).split("/")[0];
            JSONObject order = findById("orders", oid);
            if (order == null) { sendJson(out, 404, err("Order not found"), null); return; }
            JSONObject shop = findById("shops", order.optString("shop_id", ""));
            boolean embed = "1".equals(query.get("embed"));
            String html = StorefrontRenderer.renderInvoice(order, shop, embed);
            sendResponse(out, 200, "text/html; charset=utf-8", html.getBytes(StandardCharsets.UTF_8), null);
            return;
        }

        // Auth APIs
        if ("GET".equals(method) && "/api/auth/me".equals(path)) {
            if (session == null) sendJson(out, 200, new JSONObject().put("authenticated", false).put("user", JSONObject.NULL), null);
            else sendJson(out, 200, new JSONObject().put("authenticated", true).put("user", publicUser(session)), null);
            return;
        }
        if ("POST".equals(method) && "/api/auth/logout".equals(path)) {
            String tok = extractToken(headers);
            if (tok != null) sessions.remove(tok);
            sendJson(out, 200, new JSONObject().put("message", "Logged out"), "zb_session=; Path=/; Max-Age=0; HttpOnly");
            return;
        }
        if ("POST".equals(method) && "/api/auth/register".equals(path)) {
            handleRegister(body, out);
            return;
        }
        if ("POST".equals(method) && "/api/auth/login".equals(path)) {
            handleLogin(body, out);
            return;
        }
        if ("POST".equals(method) && "/api/auth/profile".equals(path)) {
            handleProfileUpdate(session, body, out);
            return;
        }

        // Platform Config
        if ("GET".equals(method) && "/api/platform/config".equals(path)) {
            sendJson(out, 200, new JSONObject().put("config", db.getJSONObject("platform_config")), null);
            return;
        }
        if ("POST".equals(method) && "/api/platform/config".equals(path)) {
            if (session == null || !"admin".equals(session.optString("role"))) {
                sendJson(out, 403, err("Only Admin can modify platform settings"), null);
                return;
            }
            if (body.optBoolean("reset", false)) {
                db.put("platform_config", defaultPlatformConfig());
            } else {
                JSONObject cfg = db.getJSONObject("platform_config");
                Iterator<String> it = body.keys();
                while (it.hasNext()) {
                    String k = it.next();
                    if ("features".equals(k) && body.optJSONObject(k) != null) {
                        JSONObject fTarget = cfg.getJSONObject("features");
                        JSONObject fIn = body.getJSONObject(k);
                        Iterator<String> fit = fIn.keys();
                        while (fit.hasNext()) {
                            String fk = fit.next();
                            if (fTarget.has(fk)) {
                                JSONObject ft = fTarget.getJSONObject(fk);
                                JSONObject fi = fIn.getJSONObject(fk);
                                if (fi.has("name")) ft.put("name", fi.optString("name"));
                                if (fi.has("price")) ft.put("price", fi.optDouble("price", 0));
                                if (fi.has("description")) ft.put("description", fi.optString("description"));
                            }
                        }
                    } else {
                        cfg.put(k, body.get(k));
                    }
                }
            }
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Platform settings saved!").put("config", db.getJSONObject("platform_config")), null);
            return;
        }

        // SaaS Feature Store & Billing
        if ("GET".equals(method) && "/api/saas/features".equals(path)) {
            handleGetSaasFeatures(session, out);
            return;
        }
        if ("POST".equals(method) && "/api/saas/purchase".equals(path)) {
            handlePurchaseFeature(session, body, out);
            return;
        }
        if ("GET".equals(method) && "/api/saas/billing".equals(path)) {
            handleBilling(session, out);
            return;
        }
        if ("POST".equals(method) && "/api/saas/admin/user-features".equals(path)) {
            handleAdminUserFeatures(session, body, out);
            return;
        }

        // Shops
        if ("GET".equals(method) && "/api/shops".equals(path)) {
            JSONArray all = db.getJSONArray("shops");
            JSONArray res = new JSONArray();
            for (int i = 0; i < all.length(); i++) {
                JSONObject s = all.getJSONObject(i);
                if (session != null && "user".equals(session.optString("role"))) {
                    if (!s.optString("owner_id", "").equals(session.optString("id")) &&
                        !s.optString("email", "").equalsIgnoreCase(session.optString("email"))) continue;
                }
                res.put(s);
            }
            sendJson(out, 200, new JSONObject().put("shops", res), null);
            return;
        }
        if ("POST".equals(method) && "/api/shops".equals(path)) {
            String name = body.optString("name", "").trim();
            String email = body.optString("email", "").trim();
            String sub = body.optString("subdomain", "").trim().toLowerCase(Locale.US).replaceAll("[^a-z0-9-]", "");
            String theme = body.optString("theme", "stolen");
            if (name.isEmpty() || email.isEmpty() || sub.isEmpty()) { sendJson(out, 400, err("Shop name, email, and subdomain are required"), null); return; }
            if (findShopBySubdomain(sub) != null) { sendJson(out, 409, err("Subdomain '" + sub + "' is already taken"), null); return; }
            String sid = UUID.randomUUID().toString();
            JSONObject shop = buildShopObject(sid, session != null ? session.optString("id", "") : "", name, email, sub, theme, "#ffe000");
            db.getJSONArray("shops").put(shop);
            seedDemoProducts(sid);
            saveDb();
            sendJson(out, 201, new JSONObject().put("message", "Shop created successfully").put("shop", shop), null);
            return;
        }
        if ("PUT".equals(method) && path.startsWith("/api/shops/")) {
            String sid = path.substring(11);
            JSONObject shop = findById("shops", sid);
            if (shop == null) { sendJson(out, 404, err("Shop not found"), null); return; }
            Iterator<String> it = body.keys();
            while (it.hasNext()) { String k = it.next(); shop.put(k, body.get(k)); }
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Shop updated").put("shop", shop), null);
            return;
        }

        // Products
        if ("GET".equals(method) && "/api/products".equals(path)) {
            String sid = query.get("shop_id");
            JSONArray outArr = new JSONArray();
            for (JSONObject p : (sid != null ? getProductsForShop(sid) : toList(db.getJSONArray("products")))) outArr.put(p);
            sendJson(out, 200, new JSONObject().put("products", outArr), null);
            return;
        }
        if ("POST".equals(method) && "/api/products".equals(path)) {
            String sid = body.optString("shop_id", "");
            String name = body.optString("name", "").trim();
            if (sid.isEmpty() || name.isEmpty() || !body.has("price")) { sendJson(out, 400, err("shop_id, name, and price required"), null); return; }
            double price = body.optDouble("price", -1);
            if (price < 0) { sendJson(out, 400, err("Price cannot be negative"), null); return; }
            JSONObject p = new JSONObject();
            p.put("id", UUID.randomUUID().toString());
            p.put("shop_id", sid);
            p.put("name", name);
            p.put("price", price);
            if (body.has("old_price") && !body.isNull("old_price")) p.put("old_price", body.optDouble("old_price"));
            p.put("image_url", body.optString("image_url", "https://images.unsplash.com/photo-1556821840-3a63f95609a7?q=80&w=600&auto=format&fit=crop"));
            p.put("badge", body.optString("badge", ""));
            p.put("brand", body.optString("brand", ""));
            p.put("category", body.optString("category", ""));
            p.put("description", body.optString("description", ""));
            p.put("stock", Math.max(0, body.optInt("stock", 10)));
            p.put("variants", body.optJSONArray("variants") != null ? body.optJSONArray("variants") : new JSONArray());
            db.getJSONArray("products").put(p);
            saveDb();
            sendJson(out, 201, new JSONObject().put("message", "Product added").put("product", p), null);
            return;
        }
        if ("POST".equals(method) && path.startsWith("/api/products/") && path.endsWith("/stock")) {
            String pid = path.substring(14, path.length() - 6);
            JSONObject p = findById("products", pid);
            if (p == null) { sendJson(out, 404, err("Product not found"), null); return; }
            int next = Math.max(0, p.optInt("stock", 10) + body.optInt("delta", 0));
            p.put("stock", next);
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Stock updated").put("stock", next), null);
            return;
        }
        if ("PUT".equals(method) && path.startsWith("/api/products/")) {
            String pid = path.substring(14);
            JSONObject p = findById("products", pid);
            if (p == null) { sendJson(out, 404, err("Product not found"), null); return; }
            Iterator<String> it = body.keys();
            while (it.hasNext()) { String k = it.next(); p.put(k, body.get(k)); }
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Product updated"), null);
            return;
        }
        if ("DELETE".equals(method) && path.startsWith("/api/products/")) {
            removeById("products", path.substring(14));
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Product deleted"), null);
            return;
        }

        // Cart, Orders, Analytics
        if ("POST".equals(method) && "/api/calculate-cart".equals(path)) {
            JSONObject totals = calculateCartTotals(body.optString("shop_id", ""), body.optJSONArray("items"), body.optString("coupon_code", ""));
            sendJson(out, 200, totals, null);
            return;
        }
        if ("GET".equals(method) && "/api/orders".equals(path)) {
            String sid = query.get("shop_id");
            String ono = query.get("order_number");
            JSONArray outArr = new JSONArray();
            List<JSONObject> list = toList(db.getJSONArray("orders"));
            for (int i = list.size() - 1; i >= 0; i--) {
                JSONObject o = list.get(i);
                if (sid != null && !sid.equals(o.optString("shop_id"))) continue;
                if (ono != null && !ono.equalsIgnoreCase(o.optString("order_number"))) continue;
                outArr.put(o);
            }
            sendJson(out, 200, new JSONObject().put("orders", outArr), null);
            return;
        }
        if ("POST".equals(method) && "/api/orders".equals(path)) {
            handleCreateOrder(body, out);
            return;
        }
        if ("POST".equals(method) && path.startsWith("/api/orders/") && path.endsWith("/status")) {
            String oid = path.substring(12, path.length() - 7);
            JSONObject o = findById("orders", oid);
            if (o == null) { sendJson(out, 404, err("Order not found"), null); return; }
            String oldSt = o.optString("status", "Pending");
            String newSt = body.optString("status", "Pending");
            o.put("status", newSt);
            JSONArray items = o.optJSONArray("items");
            if (items != null) {
                if (!"Cancelled".equals(oldSt) && "Cancelled".equals(newSt)) {
                    for (int i = 0; i < items.length(); i++) adjustStock(items.getJSONObject(i).optString("product_id"), items.getJSONObject(i).optInt("quantity", 0));
                } else if ("Cancelled".equals(oldSt) && !"Cancelled".equals(newSt)) {
                    for (int i = 0; i < items.length(); i++) adjustStock(items.getJSONObject(i).optString("product_id"), -items.getJSONObject(i).optInt("quantity", 0));
                }
            }
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Order status updated").put("order", o), null);
            return;
        }
        if ("GET".equals(method) && "/api/analytics".equals(path)) {
            handleAnalytics(query.get("shop_id"), out);
            return;
        }

        // Coupons, Reviews, Subscribers, CSV Exports
        if ("GET".equals(method) && "/api/coupons".equals(path)) {
            sendJson(out, 200, new JSONObject().put("coupons", filterByShop("coupons", query.get("shop_id"))), null);
            return;
        }
        if ("POST".equals(method) && "/api/coupons".equals(path)) {
            String code = body.optString("code", "").trim().toUpperCase(Locale.US);
            if (code.isEmpty()) { sendJson(out, 400, err("Coupon code required"), null); return; }
            JSONObject c = new JSONObject()
                    .put("id", UUID.randomUUID().toString())
                    .put("shop_id", body.optString("shop_id", ""))
                    .put("code", code)
                    .put("type", body.optString("type", "percent"))
                    .put("value", body.optDouble("value", 0))
                    .put("min_order", body.optDouble("min_order", 0))
                    .put("active", true);
            db.getJSONArray("coupons").put(c);
            saveDb();
            sendJson(out, 201, new JSONObject().put("message", "Coupon created").put("coupon", c), null);
            return;
        }
        if ("DELETE".equals(method) && path.startsWith("/api/coupons/")) {
            removeById("coupons", path.substring(13));
            saveDb();
            sendJson(out, 200, new JSONObject().put("message", "Coupon deleted"), null);
            return;
        }
        if ("GET".equals(method) && "/api/reviews".equals(path)) {
            String pid = query.get("product_id");
            JSONArray outArr = new JSONArray();
            int sumR = 0;
            for (JSONObject r : toList(db.getJSONArray("reviews"))) {
                if (pid != null && !pid.equals(r.optString("product_id"))) continue;
                outArr.put(r);
                sumR += r.optInt("rating", 5);
            }
            double avg = outArr.length() > 0 ? Math.round(((double) sumR / outArr.length()) * 10.0) / 10.0 : 0.0;
            sendJson(out, 200, new JSONObject().put("reviews", outArr).put("summary", new JSONObject().put("average", avg).put("count", outArr.length())), null);
            return;
        }
        if ("POST".equals(method) && "/api/reviews".equals(path)) {
            JSONObject r = new JSONObject()
                    .put("id", UUID.randomUUID().toString())
                    .put("shop_id", body.optString("shop_id", ""))
                    .put("product_id", body.optString("product_id", ""))
                    .put("customer_name", body.optString("customer_name", "Customer"))
                    .put("rating", Math.max(1, Math.min(5, body.optInt("rating", 5))))
                    .put("comment", body.optString("comment", ""))
                    .put("created_at", nowUtc());
            db.getJSONArray("reviews").put(r);
            saveDb();
            sendJson(out, 201, new JSONObject().put("message", "Review submitted").put("review", r), null);
            return;
        }
        if ("GET".equals(method) && "/api/subscribers".equals(path)) {
            sendJson(out, 200, new JSONObject().put("subscribers", filterByShop("subscribers", query.get("shop_id"))), null);
            return;
        }
        if ("POST".equals(method) && "/api/subscribers".equals(path)) {
            JSONObject s = new JSONObject()
                    .put("id", UUID.randomUUID().toString())
                    .put("shop_id", body.optString("shop_id", ""))
                    .put("email", body.optString("email", "").trim().toLowerCase(Locale.US))
                    .put("created_at", nowUtc());
            db.getJSONArray("subscribers").put(s);
            saveDb();
            sendJson(out, 201, new JSONObject().put("message", "Subscribed successfully").put("subscriber", s), null);
            return;
        }
        if ("GET".equals(method) && "/api/export/orders".equals(path)) {
            StringBuilder csv = new StringBuilder("Order Number,Date,Status,Customer,Phone,Grand Total\n");
            for (JSONObject o : toList(filterByShop("orders", query.get("shop_id")))) {
                csv.append(o.optString("order_number")).append(",").append(o.optString("created_at")).append(",")
                   .append(o.optString("status")).append(",\"").append(o.optString("customer_name")).append("\",")
                   .append(o.optString("customer_phone")).append(",").append(o.optDouble("grand_total", 0)).append("\n");
            }
            sendResponse(out, 200, "text/csv; charset=utf-8", csv.toString().getBytes(StandardCharsets.UTF_8), null);
            return;
        }
        if ("GET".equals(method) && "/api/export/products".equals(path)) {
            StringBuilder csv = new StringBuilder("Name,Category,Price,Stock\n");
            for (JSONObject p : toList(filterByShop("products", query.get("shop_id")))) {
                csv.append("\"").append(p.optString("name")).append("\",\"").append(p.optString("category")).append("\",")
                   .append(p.optDouble("price", 0)).append(",").append(p.optInt("stock", 10)).append("\n");
            }
            sendResponse(out, 200, "text/csv; charset=utf-8", csv.toString().getBytes(StandardCharsets.UTF_8), null);
            return;
        }

        sendJson(out, 404, err("Not Found"), null);
    }

    private void handleRegister(JSONObject body, OutputStream out) throws Exception {
        String name = body.optString("name", "").trim();
        String email = body.optString("email", "").trim().toLowerCase(Locale.US);
        String password = body.optString("password", "");
        String shopName = body.optString("shop_name", "").trim();
        String rawSub = body.optString("subdomain", "").trim();
        String theme = body.optString("theme", "stolen");
        String color = body.optString("primary_color", "#ffe000");

        if (name.isEmpty() || !email.contains("@") || password.length() < 4) {
            sendJson(out, 400, err("Name, valid email, and password (min 4 chars) required"), null);
            return;
        }
        if (ADMIN_EMAIL.equalsIgnoreCase(email) || findUserByEmail(email) != null) {
            sendJson(out, 409, err("Email already registered"), null);
            return;
        }
        String sub = "";
        if (!shopName.isEmpty()) {
            sub = (rawSub.isEmpty() ? shopName : rawSub).toLowerCase(Locale.US).replaceAll("[^a-z0-9-]+", "-").replaceAll("^-|-$", "");
            if (sub.isEmpty()) sub = "shop-" + UUID.randomUUID().toString().substring(0, 6);
            if (findShopBySubdomain(sub) != null) {
                sendJson(out, 409, err("Store subdomain '" + sub + "' is already taken"), null);
                return;
            }
        }
        String uid = UUID.randomUUID().toString();
        JSONObject user = new JSONObject()
                .put("id", uid).put("name", name).put("email", email).put("password", password)
                .put("role", "user").put("unlocked_features", new JSONArray()).put("created_at", nowUtc());
        db.getJSONArray("users").put(user);

        JSONObject autoShop = null;
        if (!shopName.isEmpty()) {
            String sid = UUID.randomUUID().toString();
            autoShop = buildShopObject(sid, uid, shopName, email, sub, theme, color);
            db.getJSONArray("shops").put(autoShop);
            seedDemoProducts(sid);
        }
        saveDb();

        String tok = UUID.randomUUID().toString();
        sessions.put(tok, user);
        JSONObject resp = new JSONObject()
                .put("message", autoShop != null ? "Account created & your live store '/s/" + sub + "' is ready!" : "Account created")
                .put("user", publicUser(user))
                .put("token", tok);
        if (autoShop != null) resp.put("shop", autoShop);
        sendJson(out, 201, resp, "zb_session=" + tok + "; Path=/; HttpOnly");
    }

    static boolean passwordMatches(String providedPassword, String storedPassword) {
        return storedPassword != null && storedPassword.equals(providedPassword);
    }

    private void handleLogin(JSONObject body, OutputStream out) throws Exception {
        String email = body.optString("email", "").trim().toLowerCase(Locale.US);
        String password = body.optString("password", "");
        String mode = body.optString("mode", "auto");

        if ("admin".equals(mode) || (ADMIN_EMAIL.equalsIgnoreCase(email) && passwordMatches(password, ADMIN_PASSWORD))) {
            if (!passwordMatches(password, ADMIN_PASSWORD)) { sendJson(out, 401, err("Invalid admin password"), null); return; }
            JSONObject admin = new JSONObject()
                    .put("id", "admin-root").put("name", "Super Admin").put("email", ADMIN_EMAIL)
                    .put("role", "admin").put("unlocked_features", new JSONArray(ALL_FEATURES));
            String tok = UUID.randomUUID().toString();
            sessions.put(tok, admin);
            sendJson(out, 200, new JSONObject().put("message", "Admin login successful").put("user", publicUser(admin)).put("token", tok), "zb_session=" + tok + "; Path=/; HttpOnly");
            return;
        }
        JSONObject user = findUserByEmail(email);
        if (user == null || !passwordMatches(password, user.optString("password", ""))) {
            sendJson(out, 401, err("Invalid email or password"), null);
            return;
        }
        String tok = UUID.randomUUID().toString();
        sessions.put(tok, user);
        sendJson(out, 200, new JSONObject().put("message", "Login successful").put("user", publicUser(user)).put("token", tok), "zb_session=" + tok + "; Path=/; HttpOnly");
    }

    private void handleProfileUpdate(JSONObject session, JSONObject body, OutputStream out) throws Exception {
        if (session == null || "admin".equals(session.optString("role"))) { sendJson(out, 401, err("User login required"), null); return; }
        JSONObject u = findUserByEmail(session.optString("email"));
        if (u == null) { sendJson(out, 404, err("User not found"), null); return; }
        String n = body.optString("name", "").trim();
        if (!n.isEmpty()) u.put("name", n);
        String np = body.optString("new_password", "");
        if (!np.isEmpty()) {
            if (!body.optString("current_password", "").equals(u.optString("password", ""))) { sendJson(out, 400, err("Current password is incorrect"), null); return; }
            u.put("password", np);
        }
        saveDb();
        sendJson(out, 200, new JSONObject().put("message", "Profile updated!").put("user", publicUser(u)), null);
    }

    private void handleGetSaasFeatures(JSONObject session, OutputStream out) throws Exception {
        JSONObject cfg = db.getJSONObject("platform_config");
        JSONObject fMap = cfg.getJSONObject("features");
        boolean isAdmin = session != null && "admin".equals(session.optString("role"));
        Set<String> owned = getOwnedSet(session);
        JSONArray features = new JSONArray();
        double origTotal = 0.0;
        for (String key : ALL_FEATURES) {
            JSONObject meta = fMap.getJSONObject(key);
            double pr = meta.optDouble("price", 0);
            origTotal += pr;
            features.put(new JSONObject()
                    .put("key", key).put("name", meta.optString("name", key)).put("price", pr)
                    .put("description", meta.optString("description", "")).put("icon", meta.optString("icon", "✨"))
                    .put("unlocked", isAdmin || owned.contains(key)));
        }
        double bPrice = cfg.optDouble("bundle_price", 1199.0);
        double sav = Math.max(0.0, Math.round((origTotal - bPrice) * 100.0) / 100.0);
        int pct = origTotal > 0 ? (int) Math.round((sav / origTotal) * 100.0) : 0;
        JSONObject bundle = new JSONObject()
                .put("key", "pro_bundle").put("name", cfg.optString("bundle_name", "All-Access Pro Bundle"))
                .put("description", cfg.optString("bundle_description", ""))
                .put("original_price", origTotal).put("price", bPrice).put("savings", sav).put("discount_pct", pct)
                .put("unlocked", isAdmin || owned.containsAll(ALL_FEATURES));
        sendJson(out, 200, new JSONObject().put("features", features).put("bundle", bundle), null);
    }

    private void handlePurchaseFeature(JSONObject session, JSONObject body, OutputStream out) throws Exception {
        if (session == null) { sendJson(out, 401, err("Login required"), null); return; }
        JSONObject u = findUserByEmail(session.optString("email"));
        if (u == null) { sendJson(out, 404, err("User not found"), null); return; }
        String fKey = body.optString("feature_key", "");
        String pm = body.optString("payment_method", "bKash");
        JSONObject cfg = db.getJSONObject("platform_config");
        Set<String> owned = getOwnedSet(u);
        double amt;
        String fname;
        if ("pro_bundle".equals(fKey)) {
            owned.addAll(ALL_FEATURES);
            amt = cfg.optDouble("bundle_price", 1199.0);
            fname = cfg.optString("bundle_name", "All-Access Pro Bundle");
        } else {
            JSONObject fm = cfg.getJSONObject("features").optJSONObject(fKey);
            if (fm == null) { sendJson(out, 400, err("Invalid feature"), null); return; }
            owned.add(fKey);
            amt = fm.optDouble("price", 0);
            fname = fm.optString("name", fKey);
        }
        u.put("unlocked_features", new JSONArray(owned));
        JSONObject rec = new JSONObject()
                .put("id", UUID.randomUUID().toString())
                .put("receipt_number", "SAAS-" + todayCompact() + "-" + UUID.randomUUID().toString().substring(0, 6).toUpperCase(Locale.US))
                .put("user_id", u.optString("id")).put("user_name", u.optString("name")).put("user_email", u.optString("email"))
                .put("feature_key", fKey).put("feature_name", fname).put("amount", amt).put("payment_method", pm)
                .put("status", "Paid").put("created_at", nowUtc());
        db.getJSONArray("saas_purchases").put(rec);
        saveDb();
        sendJson(out, 201, new JSONObject().put("message", "Unlocked " + fname + "!").put("purchase", rec).put("user", publicUser(u)), null);
    }

    private void handleBilling(JSONObject session, OutputStream out) throws Exception {
        if (session == null) { sendJson(out, 401, err("Login required"), null); return; }
        JSONArray allP = db.getJSONArray("saas_purchases");
        if ("admin".equals(session.optString("role"))) {
            double rev = 0;
            for (int i = 0; i < allP.length(); i++) rev += allP.getJSONObject(i).optDouble("amount", 0);
            sendJson(out, 200, new JSONObject().put("role", "admin").put("users", db.getJSONArray("users")).put("purchases", allP).put("total_saas_revenue", round2(rev)), null);
        } else {
            JSONArray mine = new JSONArray();
            for (int i = 0; i < allP.length(); i++) {
                JSONObject p = allP.getJSONObject(i);
                if (p.optString("user_id").equals(session.optString("id"))) mine.put(p);
            }
            sendJson(out, 200, new JSONObject().put("role", "user").put("purchases", mine), null);
        }
    }

    private void handleAdminUserFeatures(JSONObject session, JSONObject body, OutputStream out) throws Exception {
        if (session == null || !"admin".equals(session.optString("role"))) { sendJson(out, 403, err("Admin only"), null); return; }
        JSONObject u = findById("users", body.optString("user_id", ""));
        if (u == null) { sendJson(out, 404, err("User not found"), null); return; }
        Set<String> owned = getOwnedSet(u);
        String fk = body.optString("feature_key", "");
        if ("revoke".equals(body.optString("action", "grant"))) owned.remove(fk); else owned.add(fk);
        u.put("unlocked_features", new JSONArray(owned));
        saveDb();
        sendJson(out, 200, new JSONObject().put("message", "Updated").put("unlocked_features", new JSONArray(owned)), null);
    }

    private JSONObject calculateCartTotals(String shopId, JSONArray rawItems, String couponCode) throws Exception {
        JSONObject shop = findById("shops", shopId);
        JSONObject st = shop != null ? shop.optJSONObject("settings") : null;
        double shipRate = st != null ? st.optDouble("shipping_fee", 60.0) : 60.0;
        double freeThresh = st != null ? st.optDouble("free_shipping_threshold", 1500.0) : 1500.0;

        JSONArray normItems = new JSONArray();
        double sub = 0.0, orig = 0.0;
        int count = 0;
        if (rawItems != null) {
            for (int i = 0; i < rawItems.length(); i++) {
                JSONObject r = rawItems.getJSONObject(i);
                int q = r.optInt("quantity", 1);
                if (q <= 0) continue;
                double p = round2(Math.max(0.0, r.optDouble("price", 0.0)));
                double op = (r.has("old_price") && !r.isNull("old_price")) ? round2(r.optDouble("old_price", 0.0)) : 0.0;
                double lt = round2(p * q);
                double olt = round2((op > p ? op : p) * q);
                sub = round2(sub + lt);
                orig = round2(orig + olt);
                count += q;
                JSONObject ni = new JSONObject()
                        .put("product_id", r.optString("product_id", r.optString("id", "")))
                        .put("name", r.optString("name", "Product"))
                        .put("variant", r.optString("variant", ""))
                        .put("price", p).put("quantity", q).put("line_total", lt)
                        .put("image_url", r.optString("image_url", ""));
                if (op > p) ni.put("old_price", op);
                normItems.put(ni);
            }
        }
        double cDisc = 0.0;
        String cErr = null;
        String appliedCode = "";
        if (couponCode != null && !couponCode.trim().isEmpty() && count > 0) {
            JSONObject cpn = findCoupon(shopId, couponCode.trim().toUpperCase(Locale.US));
            if (cpn == null) cErr = "Coupon '" + couponCode.toUpperCase(Locale.US) + "' not found.";
            else if (sub < cpn.optDouble("min_order", 0)) cErr = "Minimum order ৳" + cpn.optDouble("min_order", 0) + " required.";
            else {
                appliedCode = cpn.optString("code");
                cDisc = "fixed".equals(cpn.optString("type")) ? round2(Math.min(sub, cpn.optDouble("value", 0))) : round2(sub * (cpn.optDouble("value", 0) / 100.0));
            }
        }
        double discSub = round2(Math.max(0.0, sub - cDisc));
        double ship = (count == 0 || discSub == 0.0 || (freeThresh > 0 && discSub >= freeThresh)) ? 0.0 : round2(shipRate);
        double grand = round2(discSub + ship);
        double savings = round2(Math.max(0.0, (orig - sub) + cDisc));
        double remFree = count > 0 ? round2(Math.max(0.0, freeThresh - discSub)) : freeThresh;

        return new JSONObject()
                .put("items", normItems).put("item_count", count).put("subtotal", sub).put("original_total", orig)
                .put("coupon_code", appliedCode).put("coupon_discount", cDisc).put("coupon_error", cErr != null ? cErr : JSONObject.NULL)
                .put("total_savings", savings).put("shipping", ship).put("free_shipping_threshold", freeThresh)
                .put("amount_for_free_shipping", remFree).put("grand_total", grand);
    }

    private void handleCreateOrder(JSONObject body, OutputStream out) throws Exception {
        String sid = body.optString("shop_id", "");
        String cname = body.optString("customer_name", "").trim();
        String cphone = body.optString("customer_phone", "").trim();
        String caddr = body.optString("customer_address", "").trim();
        JSONArray rawItems = body.optJSONArray("items");
        if (sid.isEmpty() || cname.isEmpty() || cphone.isEmpty() || caddr.isEmpty() || rawItems == null || rawItems.length() == 0) {
            sendJson(out, 400, err("Customer details and at least 1 item are required"), null);
            return;
        }
        for (int i = 0; i < rawItems.length(); i++) {
            JSONObject it = rawItems.getJSONObject(i);
            JSONObject stored = findById("products", it.optString("product_id", it.optString("id", "")));
            if (stored != null && stored.optInt("stock", 10) < it.optInt("quantity", 1)) {
                sendJson(out, 400, err("Insufficient stock for " + stored.optString("name")), null);
                return;
            }
        }
        JSONObject totals = calculateCartTotals(sid, rawItems, body.optString("coupon_code", ""));
        String oid = UUID.randomUUID().toString();
        String ono = "ZB-" + todayCompact() + "-" + oid.substring(0, 6).toUpperCase(Locale.US);
        JSONObject order = new JSONObject()
                .put("id", oid).put("order_number", ono).put("shop_id", sid)
                .put("customer_name", cname).put("customer_phone", cphone).put("customer_address", caddr)
                .put("customer_notes", body.optString("customer_notes", ""))
                .put("items", totals.getJSONArray("items")).put("item_count", totals.getInt("item_count"))
                .put("subtotal", totals.getDouble("subtotal")).put("coupon_code", totals.optString("coupon_code", ""))
                .put("coupon_discount", totals.getDouble("coupon_discount")).put("total_savings", totals.getDouble("total_savings"))
                .put("shipping", totals.getDouble("shipping")).put("grand_total", totals.getDouble("grand_total"))
                .put("status", "Pending").put("created_at", nowUtc());
        db.getJSONArray("orders").put(order);
        JSONArray items = totals.getJSONArray("items");
        for (int i = 0; i < items.length(); i++) adjustStock(items.getJSONObject(i).optString("product_id"), -items.getJSONObject(i).optInt("quantity", 0));
        saveDb();
        sendJson(out, 201, new JSONObject().put("message", "Order placed").put("order", order), null);
    }

    private void handleAnalytics(String shopId, OutputStream out) throws Exception {
        List<JSONObject> prods = shopId != null ? getProductsForShop(shopId) : toList(db.getJSONArray("products"));
        List<JSONObject> ords = toList(filterByShop("orders", shopId));
        int inS = 0, lowS = 0, outS = 0, units = 0;
        double invVal = 0;
        for (JSONObject p : prods) {
            int st = Math.max(0, p.optInt("stock", 10));
            units += st;
            invVal = round2(invVal + p.optDouble("price", 0) * st);
            if (st == 0) outS++; else { inS++; if (st <= 5) lowS++; }
        }
        int pend = 0, conf = 0, ship = 0, deliv = 0, canc = 0, sold = 0, act = 0;
        double rev = 0, delivRev = 0;
        for (JSONObject o : ords) {
            String st = o.optString("status", "Pending");
            double gt = o.optDouble("grand_total", 0);
            if ("Pending".equals(st)) pend++;
            else if ("Confirmed".equals(st)) conf++;
            else if ("Shipped".equals(st)) ship++;
            else if ("Delivered".equals(st)) { deliv++; delivRev = round2(delivRev + gt); }
            else if ("Cancelled".equals(st)) canc++;
            if (!"Cancelled".equals(st)) { rev = round2(rev + gt); act++; sold += o.optInt("item_count", 0); }
        }
        double aov = act > 0 ? round2(rev / act) : 0.0;
        JSONObject a = new JSONObject()
                .put("total_products", prods.size()).put("in_stock_products", inS).put("low_stock_products", lowS).put("out_of_stock_products", outS)
                .put("total_inventory_units", units).put("total_inventory_value", invVal)
                .put("total_orders", ords.size()).put("pending_orders", pend).put("confirmed_orders", conf).put("shipped_orders", ship).put("delivered_orders", deliv).put("cancelled_orders", canc)
                .put("total_revenue", rev).put("delivered_revenue", delivRev).put("total_items_sold", sold).put("average_order_value", aov);
        JSONObject charts = new JSONObject()
                .put("order_status_svg", StorefrontRenderer.renderBarChartSvg("Orders by Status", new String[]{"Pending", "Confirmed", "Shipped", "Delivered", "Cancelled"}, new double[]{pend, conf, ship, deliv, canc}, new String[]{"#f59e0b", "#3b82f6", "#8b5cf6", "#10b981", "#ef4444"}, ""))
                .put("revenue_breakdown_svg", StorefrontRenderer.renderBarChartSvg("Financial Overview (৳)", new String[]{"Revenue", "Delivered", "Avg Order", "Stock Val"}, new double[]{rev, delivRev, aov, invVal}, new String[]{"#7c3aed", "#10b981", "#0ea5e9", "#f59e0b"}, "৳"));
        sendJson(out, 200, new JSONObject().put("analytics", a).put("charts", charts), null);
    }

    // Helpers
    private void adjustStock(String pid, int delta) throws Exception {
        JSONObject p = findById("products", pid);
        if (p != null) p.put("stock", Math.max(0, p.optInt("stock", 10) + delta));
    }

    private JSONObject findShopBySubdomain(String sub) {
        for (JSONObject s : toList(db.optJSONArray("shops"))) if (sub.equalsIgnoreCase(s.optString("subdomain"))) return s;
        return null;
    }

    private JSONObject findUserByEmail(String email) {
        for (JSONObject u : toList(db.optJSONArray("users"))) if (email.equalsIgnoreCase(u.optString("email"))) return u;
        return null;
    }

    private JSONObject findCoupon(String shopId, String code) {
        for (JSONObject c : toList(db.optJSONArray("coupons"))) {
            if (code.equalsIgnoreCase(c.optString("code")) && (shopId.isEmpty() || shopId.equals(c.optString("shop_id")))) return c;
        }
        return null;
    }

    private JSONObject findById(String col, String id) {
        if (id == null || id.isEmpty()) return null;
        for (JSONObject o : toList(db.optJSONArray(col))) if (id.equals(o.optString("id"))) return o;
        return null;
    }

    private void removeById(String col, String id) throws Exception {
        JSONArray src = db.optJSONArray(col);
        JSONArray dst = new JSONArray();
        if (src != null) for (int i = 0; i < src.length(); i++) if (!id.equals(src.getJSONObject(i).optString("id"))) dst.put(src.getJSONObject(i));
        db.put(col, dst);
    }

    private JSONArray filterByShop(String col, String shopId) {
        JSONArray res = new JSONArray();
        for (JSONObject o : toList(db.optJSONArray(col))) if (shopId == null || shopId.equals(o.optString("shop_id"))) res.put(o);
        return res;
    }

    private List<JSONObject> getProductsForShop(String shopId) {
        List<JSONObject> res = new ArrayList<>();
        for (JSONObject p : toList(db.optJSONArray("products"))) if (shopId.equals(p.optString("shop_id"))) res.add(p);
        return res;
    }

    private List<JSONObject> toList(JSONArray arr) {
        List<JSONObject> res = new ArrayList<>();
        if (arr != null) for (int i = 0; i < arr.length(); i++) { JSONObject o = arr.optJSONObject(i); if (o != null) res.add(o); }
        return res;
    }

    private Set<String> getOwnedSet(JSONObject u) {
        Set<String> set = new HashSet<>();
        if (u != null && u.optJSONArray("unlocked_features") != null) {
            JSONArray a = u.optJSONArray("unlocked_features");
            for (int i = 0; i < a.length(); i++) set.add(a.optString(i));
        }
        return set;
    }

    private JSONObject publicUser(JSONObject u) throws Exception {
        return new JSONObject()
                .put("id", u.optString("id")).put("name", u.optString("name")).put("email", u.optString("email"))
                .put("role", u.optString("role", "user")).put("is_admin", "admin".equals(u.optString("role")))
                .put("unlocked_features", u.optJSONArray("unlocked_features") != null ? u.optJSONArray("unlocked_features") : new JSONArray());
    }

    private JSONObject getSession(Map<String, String> headers) {
        String tok = extractToken(headers);
        return tok != null ? sessions.get(tok) : null;
    }

    private String extractToken(Map<String, String> headers) {
        String auth = headers.get("authorization");
        if (auth != null && auth.startsWith("Bearer ")) return auth.substring(7).trim();
        String cookie = headers.get("cookie");
        if (cookie != null) {
            for (String p : cookie.split(";")) {
                String t = p.trim();
                if (t.startsWith("zb_session=")) return t.substring(11);
            }
        }
        return null;
    }

    private static double round2(double v) { return Math.round(v * 100.0) / 100.0; }
    private static JSONObject err(String m) throws Exception { return new JSONObject().put("error", m); }
    private static String nowUtc() { SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss 'UTC'", Locale.US); f.setTimeZone(TimeZone.getTimeZone("UTC")); return f.format(new Date()); }
    private static String todayCompact() { SimpleDateFormat f = new SimpleDateFormat("yyyyMMdd", Locale.US); f.setTimeZone(TimeZone.getTimeZone("UTC")); return f.format(new Date()); }

    private static void sendJson(OutputStream out, int code, JSONObject obj, String setCookie) throws IOException {
        sendResponse(out, code, "application/json; charset=utf-8", obj.toString().getBytes(StandardCharsets.UTF_8), setCookie);
    }

    private static void sendResponse(OutputStream out, int code, String contentType, byte[] body, String setCookie) throws IOException {
        String statusText = code == 200 ? "OK" : code == 201 ? "Created" : code == 204 ? "No Content" : code == 400 ? "Bad Request" : code == 401 ? "Unauthorized" : code == 403 ? "Forbidden" : code == 404 ? "Not Found" : code == 409 ? "Conflict" : "Error";
        StringBuilder h = new StringBuilder();
        h.append("HTTP/1.1 ").append(code).append(" ").append(statusText).append("\r\n");
        h.append("Content-Type: ").append(contentType).append("\r\n");
        h.append("Content-Length: ").append(body.length).append("\r\n");
        h.append("Access-Control-Allow-Origin: *\r\n");
        h.append("Connection: close\r\n");
        if (setCookie != null) h.append("Set-Cookie: ").append(setCookie).append("\r\n");
        h.append("\r\n");
        out.write(h.toString().getBytes(StandardCharsets.UTF_8));
        out.write(body);
        out.flush();
    }

    private static String readLine(InputStream in) throws IOException {
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        int b;
        while ((b = in.read()) != -1) {
            if (b == '\n') break;
            if (b != '\r') bos.write(b);
        }
        if (b == -1 && bos.size() == 0) return null;
        return bos.toString(StandardCharsets.UTF_8.name());
    }

    private static byte[] readAllBytes(InputStream is) throws IOException {
        try (InputStream in = is) {
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
            return bos.toByteArray();
        }
    }

    private static String urlDec(String s) {
        try { return URLDecoder.decode(s, StandardCharsets.UTF_8.name()); } catch (Exception e) { return s; }
    }
}
