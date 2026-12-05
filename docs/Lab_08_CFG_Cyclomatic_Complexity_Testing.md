# Lab 08: Control Flow Graph (CFG), Cyclomatic Complexity & Basis Path Testing
## Course: Software Engineering Lab (CSE 328)
### Bangladesh University of Business and Technology (BUBT)

---

## 📋 Project & Lab Information
- **Project Name:** ZeroBuild Studio (`ZeroBuildStdio`)
- **Repository URL:** [https://github.com/mdshirajulislam/ZeroBuildStdio](https://github.com/mdshirajulislam/ZeroBuildStdio)
- **JIRA Board URL:** [https://mdshirajulislam.atlassian.net/jira/software/projects/KAN/boards/2](https://mdshirajulislam.atlassian.net/jira/software/projects/KAN/boards/2?filter=&groupBy=none)
- **JIRA Project Key:** `KAN`
- **Supervised By:** **Nahida Akter Tanjila**, Lecturer, Department of CSE, BUBT

### 👥 Team Members
| # | Student Name | Student ID | Intake & Section | Role |
|---|--------------|------------|------------------|------|
| 1 | **Md Shirajul Islam** (Lead) | **20245103198** | Intake 53, Sec 05 | Project Lead, Backend Core Routing & SaaS Architecture |
| 2 | **Md Sad Ullah** | **20245103163** | Intake 53, Sec 05 | Multi-Tenant Database Architecture & Shop Controller Logic |
| 3 | **Sanjana Zarin** | **20245103169** | Intake 53, Sec 05 | Customer Shopping Cart Engine & Checkout Processing Workflow |
| 4 | **Abdullah Al Shawon** | **20245103200** | Intake 53, Sec 05 | Product Search, Category Filter Engine & POS Module |
| 5 | **Arpita Sannamat** | **20245103026** | Intake 53, Sec 05 | Storefront SSR Engine & Dynamic Theme Customizer |

---

## 🎯 Lab Objectives
1. **Select Three Important Classes** from ZeroBuildStdio (`AppRouter`, `ProductController`, `ShopController`) and **draw their Control Flow Graphs (CFG)** using standard flow-graph notation (`if-then-else`, `case`/`elif`, `for` loop).
2. **Calculate Cyclomatic Complexity $V(G)$** using all three standard McCabe formulas (Edge–Node formula, Predicate Node formula, and Region counting).
3. **Derive all Linearly Independent Basis Paths** from the Cyclomatic Complexity for each class.
4. **Perform Class Testing with Different / Random Input Values** for every independent path (`tests/test_cfg_cyclomatic_paths.py`).

### Summary of the 3 Selected Important Classes

| # | Class Name | File Path | Method Tested | Control Structures | $N$ | $E$ | $P$ | $V(G)$ | Basis Paths |
|:-:|:---|:---|:---|:---|---:|---:|---:|---:|---:|
| **1** | `AppRouter` | `routes.py` | `do_GET(self)` | `if / elif / else` (`case` style) | 13 | 17 | 5 | **6** | 6 |
| **2** | `ProductController` | `controllers/product_controller.py` | `update_product(handler, product_id)` | `if-else`, `try-except`, `for` loop | 12 | 16 | 5 | **6** | 6 |
| **3** | `ShopController` | `controllers/shop_controller.py` | `get_shop_by_subdomain(subdomain)` | `if-else`, two `for` loops (with back-edge) | 11 | 14 | 4 | **5** | 5 |

---

## Part A: Control Flow Analysis of `class AppRouter` (`do_GET` in `routes.py`)

### A.1 Source Code Under Test (`routes.py`, Lines 18–46)

```python
class AppRouter(BaseHTTPRequestHandler):
    def do_GET(self):                                      # [Node N1] Entry
        if self.path == '/':                               # [Node N2] Predicate 1 (if)
            from dashboard_renderer import get_dashboard_html
            html = get_dashboard_html()
            self.send_response(200)                        # [Node N3] Render Admin Dashboard (200 HTML)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        elif self.path.startswith('/s/'):                  # [Node N4] Predicate 2 (elif)
            subdomain = self.path.split('/s/')[1].split('/')[0]
            shop = get_shop_by_subdomain(subdomain)
            if shop:                                       # [Node N5] Predicate 3 (nested if)
                from controllers.product_controller import get_products_for_shop
                products = get_products_for_shop(shop.get("id"))
                html = render_storefront(shop, products)
                self.send_response(200)                    # [Node N6] Render Tenant Storefront (200 HTML)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(html.encode('utf-8'))
            else:
                send_json_response(self, 404, {"error": "Store not found"})  # [Node N7] 404 Store not found
        elif self.path.startswith('/api/shops'):           # [Node N8] Predicate 4 (elif)
            get_shops(self)                                # [Node N9] Dispatch get_shops (200 JSON)
        elif self.path.startswith('/api/products'):        # [Node N10] Predicate 5 (elif)
            get_products(self)                             # [Node N11] Dispatch get_products (200 JSON)
        else:
            send_json_response(self, 404, {"error": "Not Found"})            # [Node N12] 404 Not Found
                                                           # [Node N13] Exit / Return
```

### A.2 Node Mapping Table (`AppRouter.do_GET`)

| CFG Node | Node Type | Code Statement / Block |
|:--------:|:---------:|------------------------|
| **N1** | Entry Node | `def do_GET(self):` |
| **N2** | Predicate (Decision) | `if self.path == '/':` |
| **N3** | Process Block | `html = get_dashboard_html(); self.send_response(200) ...` |
| **N4** | Predicate (Decision) | `elif self.path.startswith('/s/'):` |
| **N5** | Predicate (Decision) | `subdomain = ...; shop = get_shop_by_subdomain(subdomain); if shop:` |
| **N6** | Process Block | `products = get_products_for_shop(...); html = render_storefront(...); self.send_response(200)` |
| **N7** | Process Block | `send_json_response(self, 404, {"error": "Store not found"})` |
| **N8** | Predicate (Decision) | `elif self.path.startswith('/api/shops'):` |
| **N9** | Process Block | `get_shops(self)` |
| **N10** | Predicate (Decision) | `elif self.path.startswith('/api/products'):` |
| **N11** | Process Block | `get_products(self)` |
| **N12** | Process Block | `else: send_json_response(self, 404, {"error": "Not Found"})` |
| **N13** | Exit Node | End of `do_GET(self)` |

---

### A.3 Task 1: Control Flow Graph (CFG) for `AppRouter.do_GET`

```mermaid
flowchart TD
    N1(["N1: Start do_GET(self)"]) --> N2{"N2: if self.path == '/'"}
    N2 -- "True (T)" --> N3["N3: Render Dashboard HTML (200)"]
    N2 -- "False (F)" --> N4{"N4: elif path.startswith('/s/')"}
    N3 --> N13(["N13: Exit do_GET"])

    N4 -- "True (T)" --> N5{"N5: Lookup shop; if shop"}
    N4 -- "False (F)" --> N8{"N8: elif path.startswith('/api/shops')"}

    N5 -- "True (T)" --> N6["N6: Render Tenant Storefront (200)"]
    N5 -- "False (F)" --> N7["N7: 404 Store not found"]
    N6 --> N13
    N7 --> N13

    N8 -- "True (T)" --> N9["N9: get_shops(self) (200)"]
    N8 -- "False (F)" --> N10{"N10: elif path.startswith('/api/products')"}
    N9 --> N13

    N10 -- "True (T)" --> N11["N11: get_products(self) (200)"]
    N10 -- "False (F)" --> N12["N12: 404 Not Found"]
    N11 --> N13
    N12 --> N13
```

---

### A.4 Task 2: Calculate Cyclomatic Complexity $V(G)$ for `AppRouter.do_GET`

- **Total Nodes ($N$):** $13$ (`N1` through `N13`)
- **Total Edges ($E$):** $17$
  1. `(N1, N2)`
  2. `(N2, N3)` [T], 3. `(N2, N4)` [F]
  4. `(N3, N13)`
  5. `(N4, N5)` [T], 6. `(N4, N8)` [F]
  7. `(N5, N6)` [T], 8. `(N5, N7)` [F]
  9. `(N6, N13)`, 10. `(N7, N13)`
  11. `(N8, N9)` [T], 12. `(N8, N10)` [F]
  13. `(N9, N13)`
  14. `(N10, N11)` [T], 15. `(N10, N12)` [F]
  16. `(N11, N13)`, 17. `(N12, N13)`
- **Total Predicate / Decision Nodes ($P$):** $5$ (`N2`, `N4`, `N5`, `N8`, `N10`)
- **Connected Components ($C$):** $1$

#### Verification by All 3 McCabe Formulas:
1. **Method 1 (Edge–Node Formula):**
   $$V(G) = E - N + 2C = 17 - 13 + 2(1) = 6$$
2. **Method 2 (Predicate Node Formula):**
   $$V(G) = P + 1 = 5 + 1 = 6$$
3. **Method 3 (Planar Regions Formula):**
   $$V(G) = \text{Number of Enclosed Regions } (5) + \text{Outer Region } (1) = 6$$

> **Cyclomatic Complexity $V(G) = 6$** $\implies$ There are **6 linearly independent basis paths**.

---

### A.5 Task 3: Independent Basis Paths for `AppRouter.do_GET`

| Path ID | Node Sequence | Branch Decisions | Functional Meaning |
|:-------:|---------------|------------------|--------------------|
| **Path 1** | `N1 -> N2 -> N3 -> N13` | `N2 = True` | Admin Dashboard home route (`GET /`) |
| **Path 2** | `N1 -> N2 -> N4 -> N5 -> N6 -> N13` | `N2=F, N4=T, N5=T` | Registered tenant storefront (`GET /s/<valid_subdomain>`) |
| **Path 3** | `N1 -> N2 -> N4 -> N5 -> N7 -> N13` | `N2=F, N4=T, N5=F` | Unregistered tenant subdomain (`GET /s/<unknown>`) → 404 |
| **Path 4** | `N1 -> N2 -> N4 -> N8 -> N9 -> N13` | `N2=F, N4=F, N8=T` | Shops listing endpoint (`GET /api/shops`) |
| **Path 5** | `N1 -> N2 -> N4 -> N8 -> N10 -> N11 -> N13` | `N2=F, N4=F, N8=F, N10=T` | Products listing endpoint (`GET /api/products`) |
| **Path 6** | `N1 -> N2 -> N4 -> N8 -> N10 -> N12 -> N13` | `N2=F, N4=F, N8=F, N10=F` | Unmapped URL route (`GET /<random_unknown>`) → 404 |

---

### A.6 Task 4: Test Cases with Random Values for `AppRouter.do_GET`

| Test Case ID | Basis Path | Random Input Value(s) Generated | Expected Output | Actual Output (`unittest`) | Status |
|:------------:|:----------:|---------------------------------|-----------------|----------------------------|:------:|
| **TC-A1** | **Path 1** | `path = "/"`, random dashboard marker `"Dashboard-7492"` | `HTTP 200 OK`, HTML contains `"Dashboard-7492"` | `HTTP 200 OK`, HTML matched | **PASS** |
| **TC-A2** | **Path 2** | `path = "/s/tenant-k8m2x1"`, `shop_id = "id-9q4w1z"`, `price = 412.75` | `HTTP 200 OK`, Storefront HTML with `"Store tenant-k8m2x1"` & `"৳412.75"` | `HTTP 200 OK`, Storefront HTML rendered | **PASS** |
| **TC-A3** | **Path 3** | `path = "/s/missing-p3v9a4"`, `shop = None` | `HTTP 404`, `{"error": "Store not found"}` | `HTTP 404`, `{"error": "Store not found"}` | **PASS** |
| **TC-A4** | **Path 4** | `path = "/api/shops?page=27"` | Dispatches `get_shops(self)` (`HTTP 200` JSON) | `get_shops` invoked once (`HTTP 200`) | **PASS** |
| **TC-A5** | **Path 5** | `path = "/api/products?limit=64"` | Dispatches `get_products(self)` (`HTTP 200` JSON) | `get_products` invoked once (`HTTP 200`) | **PASS** |
| **TC-A6** | **Path 6** | `path = "/unknown-r5t8n2/481"` | `HTTP 404`, `{"error": "Not Found"}` | `HTTP 404`, `{"error": "Not Found"}` | **PASS** |

---

## Part B: Control Flow Analysis of `class ProductController` (`update_product` in `controllers/product_controller.py`)

To demonstrate a CFG containing **both `if / else` branching AND a `for` loop with a back-edge**, we analyze `update_product(handler, product_id)` (`controllers/product_controller.py`, lines 89–107).

### B.1 Source Code Under Test (`controllers/product_controller.py`, Lines 89–107)

```python
def update_product(handler, product_id):                   # [Node N1] Entry & body = parse_request_body(handler)
    body = parse_request_body(handler)
    if db:                                                 # [Node N2] Predicate 1: if db (Firestore vs Mock mode)
        try:                                               # [Node N3] Predicate 2: try block (doc_ref = db...document(product_id))
            doc_ref = db.collection("products").document(product_id)
            if not doc_ref.get().exists:                   # [Node N4] Predicate 3: if not doc_ref.get().exists
                send_json_response(handler, 404, {"error": "Product not found"})  # [Node N5] 404 Not Found & return
                return
            doc_ref.update(body)                           # [Node N6] Firestore update & 200 OK
            send_json_response(handler, 200, {"message": "Product updated"})
        except Exception as e:                             # [Node N7] Except handler -> 500 Internal Error
            send_json_response(handler, 500, {"error": str(e)})
    else:
        for p in mock_db["products"]:                      # [Node N8] Predicate 4 (Loop Header): for p in mock_db["products"]
            if p["id"] == product_id:                      # [Node N9] Predicate 5 (Loop If): if p["id"] == product_id
                p.update(body)                             # [Node N10] Update in-memory dict, 200 OK & return
                send_json_response(handler, 200, {"message": "Product updated"})
                return
        send_json_response(handler, 404, {"error": "Product not found"})          # [Node N11] Loop exhausted -> 404 Not Found
                                                           # [Node N12] Exit / Return
```

---

### B.2 Task 1: Control Flow Graph (CFG) for `update_product` (`If-Else` + `For` Loop)

```mermaid
flowchart TD
    N1(["N1: Entry & body = parse_request_body(handler)"]) --> N2{"N2: if db"}

    N2 -- "True (Firestore Mode)" --> N3{"N3: try doc_ref.get()"}
    N2 -- "False (Mock DB Else)" --> N8{"N8: for p in mock_db['products']"}

    N3 -- "No Exception" --> N4{"N4: if not doc_ref.get().exists"}
    N3 -- "Exception e" --> N7["N7: send_json_response(500, error)"]

    N4 -- "True (Missing)" --> N5["N5: send_json_response(404) & return"]
    N4 -- "False (Exists)" --> N6["N6: doc_ref.update(body) & 200 OK"]

    N5 --> N12(["N12: Exit update_product"])
    N6 --> N12
    N7 --> N12

    N8 -- "Has Next Item p" --> N9{"N9: if p['id'] == product_id"}
    N8 -- "Loop Exhausted" --> N11["N11: send_json_response(404, 'Product not found')"]

    N9 -- "True (Match)" --> N10["N10: p.update(body), 200 OK & return"]
    N9 -- "False (Next Iteration Back-Edge)" --> N8

    N10 --> N12
    N11 --> N12
```

---

### B.3 Task 2: Calculate Cyclomatic Complexity $V(G)$ for `update_product`

- **Total Nodes ($N$):** $12$ (`N1` through `N12`)
- **Total Edges ($E$):** $16$
  1. `(N1, N2)`
  2. `(N2, N3)` [T], 3. `(N2, N8)` [F]
  4. `(N3, N4)` [OK], 5. `(N3, N7)` [Exception]
  6. `(N4, N5)` [T], 7. `(N4, N6)` [F]
  8. `(N5, N12)`, 9. `(N6, N12)`, 10. `(N7, N12)`
  11. `(N8, N9)` [Has Next], 12. `(N8, N11)` [Loop Exhausted]
  13. `(N9, N10)` [T], 14. `(N9, N8)` [F — **Loop Back-Edge**]
  15. `(N10, N12)`, 16. `(N11, N12)`
- **Total Predicate / Decision Nodes ($P$):** $5$ (`N2`, `N3`, `N4`, `N8`, `N9`)

#### Verification by All 3 McCabe Formulas:
1. **Method 1 (Edge–Node Formula):**
   $$V(G) = E - N + 2 = 16 - 12 + 2 = 6$$
2. **Method 2 (Predicate Node Formula):**
   $$V(G) = P + 1 = 5 + 1 = 6$$
3. **Method 3 (Planar Regions Formula):**
   $$V(G) = 5 \text{ enclosed regions (including loop cycle } N8 \leftrightarrow N9\text{)} + 1 \text{ outer region} = 6$$

> **Cyclomatic Complexity $V(G) = 6$** $\implies$ There are **6 linearly independent basis paths**.

---

### B.4 Task 3: Independent Basis Paths for `update_product`

| Path ID | Node Sequence | Branch / Loop Behavior | Functional Meaning |
|:-------:|---------------|------------------------|--------------------|
| **Path 1** | `N1 -> N2 -> N3 -> N4 -> N5 -> N12` | `N2=T, N3=OK, N4=T` | Firestore mode: product document does not exist (`404`) |
| **Path 2** | `N1 -> N2 -> N3 -> N4 -> N6 -> N12` | `N2=T, N3=OK, N4=F` | Firestore mode: product document exists and updates (`200`) |
| **Path 3** | `N1 -> N2 -> N3 -> N7 -> N12` | `N2=T, N3=Exception` | Firestore mode: database exception caught (`500`) |
| **Path 4** | `N1 -> N2 -> N8 -> N11 -> N12` | `N2=F, N8=Exhausted (0 iter)` | Mock DB mode: `mock_db["products"]` is empty (`404`) |
| **Path 5** | `N1 -> N2 -> N8 -> N9 -> N10 -> N12` | `N2=F, N8=Item1, N9=T` | Mock DB mode: `for` loop finds matching product on 1st iteration (`200`) |
| **Path 6** | `N1 -> N2 -> N8 -> N9 -> N8 -> ... -> N12` | `N2=F, N8=Item1, N9=F (back-edge)` | Mock DB mode: `for` loop traverses back-edge `N9 -> N8` across non-matching products before matching/exiting |

---

### B.5 Task 4: Test Cases with Random Values for `update_product`

| Test Case ID | Basis Path | Random Input Value(s) Generated | Expected Output | Actual Output (`unittest`) | Status |
|:------------:|:----------:|---------------------------------|-----------------|----------------------------|:------:|
| **TC-B1** | **Path 1** | `product_id = "prod-x4m9k2"`, `body = {"price": 1842.30}`, `doc.exists = False` | `HTTP 404`, `{"error": "Product not found"}` | `HTTP 404`, `{"error": "Product not found"}` | **PASS** |
| **TC-B2** | **Path 2** | `product_id = "prod-a7c3e9"`, `body = {"price": 629.50}`, `doc.exists = True` | `HTTP 200`, `{"message": "Product updated"}` | `HTTP 200`, Firestore `.update()` verified | **PASS** |
| **TC-B3** | **Path 3** | `product_id = "prod-z2w8q5"`, exception `"DB_ERR_5419"` | `HTTP 500`, `{"error": "DB_ERR_5419"}` | `HTTP 500`, `{"error": "DB_ERR_5419"}` | **PASS** |
| **TC-B4** | **Path 4** | `product_id = "prod-n6b1v4"`, `mock_db["products"] = []`, `price = 915.10` | `HTTP 404`, `{"error": "Product not found"}` | `HTTP 404`, `{"error": "Product not found"}` | **PASS** |
| **TC-B5** | **Path 5** | `product_id = "prod-h9j3l7"`, initial `price = 214.80`, random new `price = 548.90` | `HTTP 200`, product price updated to `548.90` | `HTTP 200`, `price == 548.90` | **PASS** |
| **TC-B6** | **Path 6** | 3 items `["other1-k2p8d1", "other2-m4f6s9", "target-w7y1c5"]`, new `price = 763.45` | Traverses loop back-edge twice (`N9->N8`), updates 3rd item (`HTTP 200`) | `HTTP 200`, 3rd product updated to `763.45` | **PASS** |

---

## Part C: Control Flow Analysis of `class ShopController` (`get_shop_by_subdomain` in `controllers/shop_controller.py`)

### C.1 Source Code Under Test (`controllers/shop_controller.py`)

```python
class ShopController:
    @staticmethod
    def get_shop_by_subdomain(subdomain):                  # [Node 1] Entry
        if db:                                             # [Node 2] Predicate 1 (if-else)
            shops_ref = db.collection("shops")             # [Node 3] Build Firestore query
            query = shops_ref.where("subdomain", "==", subdomain).limit(1)
            docs = query.stream()
            for doc in docs:                               # [Node 4] Predicate 2 (for loop)
                return doc.to_dict()                       # [Node 5] Return Firestore shop dict
            return None                                    # [Node 6] Return None (not found)
        else:
            for shop in mock_db["shops"]:                  # [Node 7] Predicate 3 (for loop)
                if shop["subdomain"] == subdomain:         # [Node 8] Predicate 4 (if match)
                    return shop                            # [Node 9] Return matched shop
            return None                                    # [Node 10] Return None (not found)
                                                           # [Node 11] Exit
```

### C.2 Control Flow Graph (CFG) for `ShopController.get_shop_by_subdomain`

```mermaid
flowchart TD
    1(["1: Entry get_shop_by_subdomain"]) --> 2{"2: if db"}
    2 -- "True (Firestore)" --> 3["3: Build Firestore query & stream()"]
    2 -- "False (Mock DB Else)" --> 7{"7: for shop in mock_db['shops']"}

    3 --> 4{"4: for doc in docs"}
    4 -- "True (Has doc)" --> 5["5: return doc.to_dict()"]
    4 -- "False (Empty)" --> 6["6: return None"]
    5 --> 11(["11: Exit"])
    6 --> 11

    7 -- "True (Has shop)" --> 8{"8: if shop['subdomain'] == subdomain"}
    7 -- "False (Loop Exhausted)" --> 10["10: return None"]
    8 -- "True (Match)" --> 9["9: return shop"]
    8 -- "False (Loop Back-Edge)" --> 7
    9 --> 11
    10 --> 11
```

### C.3 Cyclomatic Complexity $V(G)$ for `ShopController.get_shop_by_subdomain`

- **Nodes ($N$):** $11$ (`1` through `11`)
- **Edges ($E$):** $14$ (`1->2, 2->3, 2->7, 3->4, 4->5, 4->6, 5->11, 6->11, 7->8, 7->10, 8->9, 8->7, 9->11, 10->11`)
- **Predicate Nodes ($P$):** $4$ (`2`, `4`, `7`, `8`)
- **Method 1:** $V(G) = E - N + 2 = 14 - 11 + 2 = \mathbf{5}$
- **Method 2:** $V(G) = P + 1 = 4 + 1 = \mathbf{5}$
- **Method 3:** $V(G) = 4 \text{ enclosed regions} + 1 \text{ outer region} = \mathbf{5}$

### C.4 Independent Basis Paths & Class Test Cases with Random Values (`ShopController`)

| Test Case | Independent Basis Path | Random Input Value(s) | Expected & Actual Output | Status |
|:---------:|------------------------|-----------------------|--------------------------|:------:|
| **TC-C1** | **Path 1:** `1 -> 2(T) -> 3 -> 4(T) -> 5 -> 11` | `subdomain = "cloud-a9f2k1"` (Firestore returns 1 doc) | Returns shop dict with `subdomain == "cloud-a9f2k1"` | **PASS** |
| **TC-C2** | **Path 2:** `1 -> 2(T) -> 3 -> 4(F) -> 6 -> 11` | `subdomain = "missing-x3q8z2"` (Firestore returns `[]`) | Returns `None` | **PASS** |
| **TC-C3** | **Path 3:** `1 -> 2(F) -> 7(F) -> 10 -> 11` | `subdomain = "empty-m5w1n7"`, `mock_db["shops"] = []` | Returns `None` (0 loop iterations) | **PASS** |
| **TC-C4** | **Path 4:** `1 -> 2(F) -> 7(T) -> 8(T) -> 9 -> 11` | `subdomain = "first-b7t4p9"` (1st shop matches) | Returns matched shop dict | **PASS** |
| **TC-C5** | **Path 5:** `1 -> 2(F) -> 7(T) -> 8(F) -> 7(T) -> 8(T) -> 9 -> 11` | 2 shops `["other-k1r6d3", "target-v8y2c4"]`, target `"target-v8y2c4"` | Traverses loop back-edge `8 -> 7`, returns 2nd shop | **PASS** |

---

## 🧪 Automated Test Execution Summary

All basis-path random-value test cases are automated in [`tests/test_cfg_cyclomatic_paths.py`](../tests/test_cfg_cyclomatic_paths.py) and run alongside the main test suite:

```bash
python -m unittest discover -s tests -v
```

- **Total Unit & Basis-Path Tests Executed:** `59` (`41` core feature unit tests + `18` CFG basis-path random-value tests across all 3 classes)
- **Pass Rate:** `59 / 59 (100% OK)`
