# তিনটি মূল ফাইলের সম্পূর্ণ CFG ও Cyclomatic Complexity রিপোর্ট

## নির্বাচিত ফাইল

1. `routes.py`
2. `controllers/shop_controller.py`
3. `controllers/product_controller.py`

নিচের তাপমাত্রা/metrics **Python AST ভিত্তিক সম্পূর্ণ source analysis**:

```text
V(G) = 1 + (if/for/while/except/match decision count) + Boolean compound extra decisions
Independent Basis Paths = V(G)
```

## 1. `routes.py`

| Feature / Method | Control Flow | V(G) | Independent Paths |
|---|---|---:|---:|
| `serve_static_file(handler, filepath, content_type)` | Static file exists check | 2 | 2 |
| `AppRouter.do_OPTIONS(self)` | CORS header setup; no decision | 1 | 1 |
| `AppRouter.do_GET(self)` | GET route chain, nested storefront/manifest branches | 27 | 27 |
| `AppRouter.do_POST(self)` | POST route chain and nested stock/status routes | 19 | 19 |
| `AppRouter.do_PUT(self)` | Shop/Product route else branch | 3 | 3 |
| `AppRouter.do_DELETE(self)` | Product/Coupon route else branch | 3 | 3 |

```mermaid
flowchart TD
    A[HTTP Request] --> B{OPTIONS / GET / POST / PUT / DELETE}
    B -->|OPTIONS| C[204 CORS]
    B -->|GET| D{Route Match}
    B -->|POST| E{Route Match}
    B -->|PUT| F{Shop / Product / 404}
    B -->|DELETE| G{Product / Coupon / 404}
    D --> D1[/ Static/API/Storefront paths]
    E --> E1[/ Create/Update/Feature endpoints]
    F --> F1[Controller dispatch]
    G --> G1[Controller dispatch]
```

### `do_GET` প্রধান independent-path groups

| Path Group | Input / Branch | Expected Test Result |
|---|---|---|
| P1 | `/` | Dashboard HTML, HTTP 200 |
| P2 | `/s/<subdomain>/manifest.json`, valid shop | PWA manifest, HTTP 200 |
| P3 | `/s/.../manifest.json`, invalid shop | HTTP 404 |
| P4 | `/s/<subdomain>`, valid active shop | Storefront HTML, HTTP 200 |
| P5 | `/s/<subdomain>`, inactive shop | Maintenance HTML, HTTP 503 |
| P6 | `/s/<subdomain>`, invalid shop | HTTP 404 |
| P7-P20 | `/api/shops`, `/api/products`, `/api/orders`, `/api/analytics`, coupons, reviews, subscribers, exports, invoice, auth, SAAS, platform config | Corresponding controller/render function dispatch; HTTP 200/handler-defined |
| P21-P27 | Unmatched paths, malformed query/path variants, and nested `if` branches | HTTP 404 or safe fallback |

**Test cases:** প্রতিটি route branch-এর জন্য minimum একটি positive/negative test; nested branch-এর জন্য separate valid/invalid/inactive/query-combination test।

## 2. `controllers/shop_controller.py`

| Feature / Method | Control Flow | V(G) | Independent Paths |
|---|---|---:|---:|
| `ShopController.create_shop(handler)` | Validation, duplicate check, DB/mock, try/except | 10 | 10 |
| `ShopController.get_shops(handler)` | DB/mock, session role, list filtering, try/except | 13 | 13 |
| `ShopController.update_shop(handler, shop_id)` | DB/mock, existence, ownership, try/except | 18 | 18 |
| `ShopController.get_shop_by_subdomain(subdomain)` | DB/mock, Firestore loop, mock loop/back-edge | 5 | 5 |

```mermaid
flowchart TD
    S[Shop Feature] --> C{create_shop}
    S --> L{get_shops}
    S --> U{update_shop}
    S --> R{get_shop_by_subdomain}
    C --> C1{Validation OK}
    C1 --> C2{DB / Mock}
    C2 --> C3[Create / 409 / 500 / 201]
    L --> L1{DB / Mock}
    L1 --> L2{Owner Role}
    L2 --> L3[Filtered / Full Shop List]
    U --> U1{DB / Mock}
    U1 --> U2{Exists / Ownership}
    U2 --> U3[200 / 403 / 404 / 500]
    R --> R1{DB / Mock}
    R1 --> R2{Subdomain Match}
    R2 --> R3[Shop dict / None]
```

### প্রধান test case matrix

| Method | Required Branch Tests |
|---|---|
| `create_shop` | Missing name/email/subdomain, invalid subdomain, duplicate subdomain, valid Firestore, Firestore exception, valid mock mode |
| `get_shops` | Firestore success/error, mock success, user role filter, owner UID match, owner email match |
| `update_shop` | Firestore success/not found/error/permission, mock match/not found/unauthorized, loop branch |
| `get_shop_by_subdomain` | Firestore match/empty, mock empty/first match/back-edge match |

## 3. `controllers/product_controller.py`

| Feature / Method | Control Flow | V(G) | Independent Paths |
|---|---|---:|---:|
| `ProductController.create_product(handler)` | Parsing, validation, price checks, variants, DB/mock | 13 | 13 |
| `ProductController.get_products(handler)` | Query parsing, shop filter, DB/mock, exception | 6 | 6 |
| `ProductController.get_products_for_shop(shop_id)` | DB/mock, Firestore query, mock list filter | 2 | 2 |
| `ProductController.add_demo_products(shop_id)` | Demo loop, DB/mock | 3 | 3 |
| `ProductController.update_product(handler, product_id)` | DB/mock, exists check, exception, mock loop | 6 | 6 |
| `ProductController.adjust_stock(handler, product_id)` | Feature check, integer validation, DB/mock, stock boundary | 8 | 8 |
| `ProductController.delete_product(handler, product_id)` | DB try/except, mock list replacement | 3 | 3 |

```mermaid
flowchart TD
    P[Product Feature] --> C{Create}
    P --> L{List / Filter}
    P --> D{Demo Seed}
    P --> U{Update}
    P --> S{Adjust Stock}
    P --> X{Delete}
    C --> C1{Valid / Invalid}
    C1 --> C2{DB / Mock}
    L --> L1{shop_id / all}
    L1 --> L2{DB / Mock}
    U --> U1{DB / Mock}
    U1 --> U2{Exists / Match}
    S --> S1{Feature / Integer}
    S1 --> S2{DB / Mock}
    X --> X1{DB / Mock}
    X1 --> X2[Delete / 200 / 500]
```

### প্রধান test case matrix

| Method | Required Branch Tests |
|---|---|
| `create_product` | Missing fields, negative price, invalid old price, invalid price text, variant parsing, valid DB, DB exception, valid mock |
| `get_products` | With/without `shop_id`, DB success/error, mock filter/all |
| `get_products_for_shop` | DB query result, mock matching/non-matching products |
| `add_demo_products` | DB write each demo, mock append all demos |
| `update_product` | DB missing/existing/exception; mock empty/first match/back-edge match |
| `adjust_stock` | Feature denied, invalid delta, Firestore missing/exception, mock missing/match, stock clamped to zero |
| `delete_product` | Firestore success/exception, mock delete/no target |

## বিস্তারিত verified CFG (একবারে ৬টি class/method)

নিচের তিনটি core test সম্পূর্ণ independent paths এবং unit test-এর সঙ্গে verified:

| File | Method | N | E | P | V(G) | Basis Paths |
|---|---|---:|---:|---:|---:|---:|
| `routes.py` | `AppRouter.do_GET` | 13 | 17 | 5 | 6 | 6 |
| `routes.py` | `AppRouter.do_PUT` | 7 | 8 | 2 | 3 | 3 |
| `controllers/shop_controller.py` | `create_shop` | 11 | 15 | 5 | 6 | 6 |
| `controllers/shop_controller.py` | `get_shop_by_subdomain` | 11 | 14 | 4 | 5 | 5 |
| `controllers/product_controller.py` | `update_product` | 12 | 16 | 5 | 6 | 6 |
| `controllers/product_controller.py` | `delete_product` | 6 | 7 | 2 | 3 | 3 |

এই ৬টি method-এর numbered CFG PNG এবং basis-path test cases আছে এখানে:

- [Complete White-Box CFG PDF](White_Box_Testing_CFG_Report.pdf)
- [CFG source data](white_box/cfg_data.py)
- [CFG drawer](white_box/draw_cfg.py)
- [Basis-path unit tests](../tests/test_white_box_paths.py)
- [Randomized CFG tests](../tests/test_cfg_cyclomatic_paths.py)
