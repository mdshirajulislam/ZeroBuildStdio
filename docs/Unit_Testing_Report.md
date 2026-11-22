# ZeroBuildStdio — Unit Testing Report

**Course:** Software Engineering Lab (CSE 328) — Bangladesh University of Business & Technology (BUBT)  
**Project:** ZeroBuildStdio (Framework-less Multi-Tenant SaaS E-Commerce Platform)  
**Test Framework:** Python Standard Library `unittest` & `unittest.mock` (Python 3.11.9)  
**Command:** `python -m unittest discover -s tests -v`  
**Result:** **41 / 41 Tests Passed** (`0.194s`, 0 Failures, 0 Errors)

---

## 1. Testing Architecture & Methodology

To follow professional software engineering practices without adding external dependencies:
- **Structure:** Each core feature module has its own dedicated test file under `tests/` with one `unittest.TestCase` class per logical unit/class, and multiple `test_*` methods per function covering:
  - **Happy paths** (valid inputs and expected HTTP status codes / HTML output)
  - **Validation & edge cases** (missing required fields, `price = 0`, empty catalogs, unknown IDs/subdomains)
  - **Isolation & error paths** (multi-tenant data isolation, mocked Firestore CRUD, and HTTP 500 database failure handling)
- **Database Safety:** Every test isolates `mock_db` in `setUp()` and patches `db` via `unittest.mock.patch` so unit tests run deterministically in milliseconds without touching production Firebase Firestore.
- **Pattern:** Arrange – Act – Assert (AAA) with shared HTTP handler mocks in `tests/test_helpers.py`.

---

## 2. Coverage Across the 3 Core Features

| # | Core Feature | Target Module(s) | Test File & Class | Tests | Status |
|---|---|---|---|---:|---|
| 1 | **Multi-Tenant Shop Management** | `controllers/shop_controller.py` | `tests/test_shop_controller.py` (`TestShopController`) | 12 | PASS |
| 2 | **Product Catalog & Dual Pricing CRUD** | `controllers/product_controller.py` | `tests/test_product_controller.py` (`TestProductController`) | 14 | PASS |
| 3 | **Dynamic SSR Storefront & REST Router** | `storefront_renderer.py`, `routes.py`, `utils/response_util.py` | `tests/test_storefront_and_routing.py` (`TestStorefrontRenderer`, `TestResponseUtil`, `TestAppRouter`) | 15 | PASS |
| | **Total** | | | **41** | **100% PASS** |

---

## 3. Detailed Test Case Summary

### Feature 1: Multi-Tenant Shop Management (`tests/test_shop_controller.py`)
- `create_shop`: Valid creation with default settings & 4 seeded demo products, custom theme override, 400 validation for missing `name`/`email`/`subdomain`, Firestore write success (201), Firestore write exception (500).
- `get_shops`: Mock DB retrieval (200), Firestore stream success (200) & read error (500).
- `update_shop`: Successful update (200) & 404 Not Found in both Mock DB and Firestore modes.
- `get_shop_by_subdomain`: Tenant resolution and `None` return for unknown subdomains in both Mock DB and Firestore modes.

### Feature 2: Product Catalog & Dual Pricing CRUD (`tests/test_product_controller.py`)
- `create_product`: Full dual-pricing (`price` + `old_price`) & Base64 image creation, default optional fields, edge case `price=0`, 400 validation for missing required fields, Firestore success (201) & error (500).
- `get_products`: All-product listing in Mock DB & Firestore + 500 error handling.
- `get_products_for_shop`: Strict multi-tenant data isolation (`shop-A` vs `shop-B`) in Mock DB and Firestore `.where("shop_id", "==", shop_id)`.
- `add_demo_products`: Verifies 4 unique dual-priced demo products (`৳380` vs `৳450`) seeded per shop.
- `update_product`: Product updates (200), missing product (404), and Firestore error (500).
- `delete_product`: Targeted deletion preserving sibling items (200) + Firestore delete & error handling (500).

### Feature 3: Dynamic SSR Storefront & REST Router (`tests/test_storefront_and_routing.py`)
- `render_storefront`: Full `"stolen"` theme SSR output (branding color, banner, categories, outlets, dual prices, badges), empty product fallback message, omission of optional badges/old prices, and generic fallback theme.
- `send_json_response` & `parse_request_body`: Status codes, JSON `Content-type` header, UTF-8 encoding, valid JSON body parsing, and empty body `{}` fallback.
- `AppRouter` & `serve_static_file`: Full HTTP routing verification for `GET /`, `GET /s/<subdomain>` (200 & 404), `GET/POST/PUT/DELETE` API dispatchers, 404 fallbacks, and static file serving (200 & 404).
