# ⚡ ZeroBuildStdio — Multi-Tenant SaaS E-Commerce & Android App Builder

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Android](https://img.shields.io/badge/Android_APK-Min_SDK_24-3DDC84?style=for-the-badge&logo=android&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-100%25_Zero_Framework-7C3AED?style=for-the-badge)
![Tests](https://img.shields.io/badge/Unit_%26_CFG_Tests-98_Passing-10B981?style=for-the-badge)
![Jira](https://img.shields.io/badge/Jira-Agile_Kanban-0052CC?style=for-the-badge&logo=jira&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)

**A Full-Stack, Framework-less Multi-Tenant SaaS E-Commerce Platform — Web & Standalone Android APK**  
*Built from scratch with Pure Python Standard Library (`ThreadingHTTPServer`) + Native Android WebView & Embedded Local SaaS Engine.*

[✨ Features](#-key-features) • [📸 Showcase](#-application-showcase) • [📱 Android APK](#-standalone-android-app-apk) • [🛠️ Architecture](#-technical-architecture) • [⚙️ Quick Start](#%EF%B8%8F-installation--local-setup) • [🧪 Testing](#-automated-testing--white-box-cfg-reports) • [👥 Team](#-academic-project--agile-tracking)

</div>

---

## 📖 Overview

**ZeroBuildStdio** is a zero-code, multi-tenant **Software-as-a-Service (SaaS)** e-commerce builder designed for small and medium businesses. A merchant simply signs up with their **Shop Name, Theme, and Brand Color** — and ZeroBuildStdio automatically generates a complete, live online store with starter products, shopping cart, coupons, checkout, printable corporate A4 invoices, and an admin analytics dashboard with **zero coding required**.

Unlike platforms burdened by heavyweight web frameworks, **ZeroBuildStdio** runs on **100% pure Python Standard Library** on the web and ships as a **100% offline-capable Standalone Android APK** (`ZeroBuildStdio.apk`) powered by an embedded Java HTTP engine.

---

## 📸 Application Showcase

### 1. Executive Admin Dashboard & Real-Time SVG Analytics
Track total revenue, order pipeline, catalog health, inventory valuation, low-stock alerts, and live pure-Python SVG charts from a single multi-tenant workspace.
<div align="center">
  <img src="screenshots/dashboard_overview.png" alt="ZeroBuildStdio Executive Admin Dashboard" width="880px" />
</div>

### 2. Zero-Code Onboarding (1-Step Auto-Build Store & App)
New users register with their shop name, preferred storefront theme, and brand color — their live storefront and starter catalog are provisioned automatically.
<div align="center">
  <img src="screenshots/auth_zero_code.png" alt="Zero-Code User Registration and Auto-Build Store" width="880px" />
</div>

### 3. Dynamic Multi-Theme Storefront & Live Customizer
Switch effortlessly between **3 completely distinct storefront designs** — **Stolen Streetwear**, **Minimalist White Editorial**, and **Dark Tech Studio** — with real-time branding, cart drawer, wishlist, coupon validation, order tracking, and in-app printable invoices.
<div align="center">
  <table>
    <tr>
      <td align="center"><b>Live Multi-Theme Storefront (<code>/s/&lt;subdomain&gt;</code>)</b></td>
      <td align="center"><b>Theme &amp; Section Customizer</b></td>
    </tr>
    <tr>
      <td><img src="screenshots/storefront_preview.png" width="430px" alt="Live Storefront Preview" /></td>
      <td><img src="screenshots/theme_customizer.png" width="430px" alt="Theme Customizer" /></td>
    </tr>
  </table>
</div>

### 4. SaaS Feature Store & White-Label Platform CMS
Monetize modular SaaS capabilities (Premium Themes, Coupons & Marketing, SVG Analytics & Invoices, Unlimited Shops) with one-click feature unlocking, purchase receipts, and an Admin-only **White-Label Platform Editor** to rebrand colors, titles, banners, and pricing platform-wide.
<div align="center">
  <img src="screenshots/feature_store.png" alt="SaaS Feature Store and Billing" width="880px" />
</div>

### 5. Native Android Mobile Experience (`390×844`)
Engineered with a native Android bottom navigation bar (`Home`, `Orders`, `Products`, `Theme`, `More`), slide-out sidebar drawer, bottom-sheet modals, 2-column mobile product cards, and smart Android Back button handling.
<div align="center">
  <table>
    <tr>
      <td align="center"><b>Android Mobile Dashboard</b></td>
      <td align="center"><b>Android Mobile Storefront (2-Col Grid)</b></td>
    </tr>
    <tr>
      <td align="center"><img src="screenshots/mobile_dashboard.png" width="280px" alt="Android Mobile Dashboard" /></td>
      <td align="center"><img src="screenshots/mobile_storefront.png" width="280px" alt="Android Mobile Storefront" /></td>
    </tr>
  </table>
</div>

---

## ✨ Key Features

| Module | Capabilities |
| :--- | :--- |
| **🔐 Role-Based SaaS Auth** | User Registration (1-step Zero-Code Auto-Build Shop + 4 starter products), User Login, Profile & Password Manager, and Super Admin Login (`admin@zerobuild.com` / `Admin@2026`). |
| **💎 SaaS Feature Store & White-Label CMS** | Modular feature paywalls, All-Access Pro Bundle, purchase receipts, Admin user feature grant/revoke, and full White-Label Platform Editor (branding colors, headings, announcement banner, maintenance mode, feature pricing). |
| **🎨 3 Distinct Storefront Themes** | **Stolen Streetwear** (bold urban), **Minimalist White** (luxury editorial), and **Dark Tech Studio** (cyber-dark neon) — plus Maintenance Mode & instant in-app Desktop/Mobile preview. |
| **🛍️ Full E-Commerce Engine** | Product CRUD, dual pricing (Regular vs. Sale price with automatic `% OFF` badges), variants/sizes, quick `+/−` stock controls, low-stock alerts, categories, brands, labels, and Base64 image upload. |
| **📦 Orders, Coupons & Corporate Invoices** | Cart calculator with dynamic shipping & free-shipping thresholds, `%` and fixed `৳` promo coupons, Cash-on-Delivery checkout, order status pipeline (`Pending → Confirmed → Shipped → Delivered`), order tracking, and A4 printable Corporate Invoices + CSV exports. |
| **📊 Pure-Python SVG Analytics** | Server-generated SVG bar charts for Orders by Status and Financial Overview (Revenue, Delivered, Inventory Value) with zero charting libraries. |
| **📱 Standalone Android App (APK)** | Runs 100% on-device with an embedded local HTTP server (`127.0.0.1:8765`), persistent JSON storage (`zerobuild_db.json`), native Android `PrintManager` PDF/invoice printing, and mobile-first UI. |

---

## 📱 Standalone Android App (APK)

You can install and run the full **ZeroBuildStdio** platform directly on any **Android 7.0+ (API 24–34)** phone — no PC server required!

- **Download Signed APK:** [`ZeroBuildStdio.apk`](ZeroBuildStdio.apk) (`~77 KB`, signed with APK Signature Scheme v2 & v3)
- **Install Steps:**
  1. Transfer `ZeroBuildStdio.apk` to your Android phone.
  2. Tap the file and allow **"Install unknown apps"** if prompted.
  3. Launch **ZeroBuildStdio** from your home screen.
- **Rebuild APK from Source (1-Click):**
  ```bash
  python android_app/build_apk.py
  ```

---

## 🛠️ Technical Architecture

| Layer | Technology | Details |
| :--- | :--- | :--- |
| **Web Backend** | Python 3.11+ (Standard Library) | `ThreadingHTTPServer`, `urllib`, `json`, `hashlib`, `hmac`, `csv`, `re` (Zero frameworks) |
| **Web Frontend** | Vanilla JS (ES6+), HTML5, CSS3 | Responsive CSS Grid/Flexbox, In-App Preview Modal, Mobile Bottom Nav & Drawer |
| **Android App** | Java 11 + Android SDK (API 24–34) | `MainActivity.java`, `LocalSaasServer.java` (embedded HTTP engine), `StorefrontRenderer.java`, `PrintManager` |
| **Data Layer** | Local JSON Store / Firebase Firestore | Atomic read/write persistence with multi-tenant isolation |
| **Testing & QA** | Python `unittest` & Java Unit Tests | 98 Python unit/white-box tests + CFG/Cyclomatic Complexity verification + Android unit tests |
| **Agile Management** | Atlassian Jira & GitHub | Sprint Kanban board, smart commits, formal SRS & Lab reports |

---

## 📁 Project Structure

```text
ZeroBuildStdio/
├── server.py                        # Multi-threaded Python HTTP server (Port 8000)
├── routes.py                        # REST API & SSR route dispatcher
├── dashboard_renderer.py            # Responsive Admin Dashboard & Auth UI generator
├── storefront_renderer.py           # 3-Theme SSR Storefront & Corporate Invoice renderer
├── firebase_config.py               # Cloud Firestore connector with local JSON fallback
├── controllers/
│   ├── auth_controller.py           # Cookie auth, RBAC, Zero-Code signup & Feature Store
│   ├── shop_controller.py           # Multi-tenant shop CRUD & customization
│   ├── product_controller.py        # Product catalog, pricing, variants & stock API
│   ├── order_controller.py          # Checkout, order tracking, status updates & invoices
│   ├── platform_config_controller.py# Admin White-Label Platform CMS controller
│   └── store_extras_controller.py   # Coupons, reviews, subscribers & CSV exports
├── utils/
│   ├── calculator.py                # Cart totals, discounts, coupon & shipping engine
│   ├── svg_charts.py                # Pure-Python SVG analytics chart generator
│   └── response_util.py             # Standardized JSON, HTML & CORS dispatchers
├── android_app/                     # Standalone Android APK source & 1-click builder
│   ├── AndroidManifest.xml
│   ├── build_apk.py                 # Compiles & signs ZeroBuildStdio.apk via Android SDK
│   ├── src/com/zerobuild/studio/    # MainActivity, LocalSaasServer, StorefrontRenderer
│   ├── res/ & assets/               # Adaptive launcher icon, styles & bundled dashboard
│   └── unit_tests/                  # Android unit tests & interactive demo runner
├── tests/                           # 98 automated unit & white-box CFG tests
├── docs/                            # SRS, Jira Lab 07, CFG/CC Lab 08 & White-Box Reports
├── screenshots/                     # Desktop & Android mobile UI showcase images
└── ZeroBuildStdio.apk               # Ready-to-install signed Android APK
```

---

## ⚙️ Installation & Local Setup

### 1. Clone the Repository
```bash
git clone https://github.com/mdshirajulislam/ZeroBuildStdio.git
cd ZeroBuildStdio
```

### 2. Start the Server
No external web framework installation is required:
```bash
python server.py
```

### 3. Open in Browser
- **SaaS Dashboard & Auth Gate:** [`http://localhost:8000/`](http://localhost:8000/)
- **Demo Super Admin Login (`👑 Admin` tab):**
  - **Email:** `admin@zerobuild.com`
  - **Password:** `Admin@2026`
- **Live Tenant Storefront:** `http://localhost:8000/s/<your-subdomain>`

---

## 🧪 Automated Testing & White-Box CFG Reports

Run the complete **98-test Python suite** (zero external dependencies):
```bash
python -m unittest discover -s tests -v
```

| Test Suite | Coverage |
| :--- | :--- |
| `tests/test_shop_controller.py` | Multi-Tenant Shop Management (`ShopController` — 12 tests) |
| `tests/test_product_controller.py` | Product Catalog & Dual Pricing CRUD (`ProductController` — 14 tests) |
| `tests/test_storefront_and_routing.py` | SSR Storefront Renderer, Response Utils & Router (`AppRouter` — 15 tests) |
| `tests/test_cfg_cyclomatic_paths.py` | Lab 08 CFG / Cyclomatic Complexity Basis Paths (18 tests) |
| `tests/test_white_box_paths.py` | Independent Path White-Box Tests for 3 Core Classes (29 tests) |
| `tests/test_orders_and_calculator.py` | Cart Calculator, Coupons, Orders & Analytics (10 tests) |

**Official Testing & Engineering Reports in `/docs`:**
- [`docs/Three_File_CFG_Complete.pdf`](docs/Three_File_CFG_Complete.pdf) • [`Markdown`](docs/Three_File_CFG_Complete.md)
- [`docs/White_Box_Testing_CFG_Report.pdf`](docs/White_Box_Testing_CFG_Report.pdf)
- [`docs/Lab_08_CFG_Cyclomatic_Complexity_Testing.pdf`](docs/Lab_08_CFG_Cyclomatic_Complexity_Testing.pdf) • [`Markdown`](docs/Lab_08_CFG_Cyclomatic_Complexity_Testing.md)
- [`docs/Unit_Testing_Report.md`](docs/Unit_Testing_Report.md)

---

## 📌 Academic Project & Agile Tracking

Developed for the **Software Engineering Lab (CSE 328)** curriculum at **Bangladesh University of Business & Technology (BUBT)**.

### 👥 Team Contributors
| Name | Student ID | Intake & Section | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **Md Shirajul Islam** | **20245103198** | Intake 53, Sec 05 | **Project Lead**, Backend Core Routing, SaaS Architecture & Android APK |
| **Md Sad Ullah** | **20245103163** | Intake 53, Sec 05 | Multi-Tenant Database Architecture & Shop Controller Logic |
| **Sanjana Zarin** | **20245103169** | Intake 53, Sec 05 | Customer Shopping Cart Engine & Checkout Processing Workflow |
| **Abdullah Al Shawon** | **20245103200** | Intake 53, Sec 05 | Product Search, Category Filter Engine & POS Module |
| **Arpita Sannamat** | **20245103026** | Intake 53, Sec 05 | Storefront SSR Engine & Dynamic Theme Customizer |

### 👩‍🏫 Supervised By
**Nahida Akter Tanjila**  
Lecturer, Department of Computer Science and Engineering  
**Bangladesh University of Business and Technology (BUBT)**

### 📊 Jira Agile Board & Course Deliverables
- **Live Jira Kanban Board:** [ZeroBuildStdio Jira Board](https://mdshirajulislam.atlassian.net/jira/software/projects/KAN/boards/2?filter=&groupBy=none)
- **Course Documents:**
  - `Lab_02`: [Software Development Approach Selection](docs/Lab_02_Software_Development_Approach_Selection.pdf)
  - `Lab_03`: [Software Requirements Specification (SRS)](docs/Lab_03_Software_Requirements_Specification_SRS.pdf)
  - `Lab_07`: [Jira Agile Project Management Report](docs/Lab_07_Jira_Agile_Project_Management.md) • [PDF](docs/Lab_07_Software_Engineering_Lab_JIRA_Project_Management.pdf) • [Jira CSV](docs/jira_import_lab07.csv)
  - `Proposal`: [Project Proposal — ZeroBuild Studio](docs/Project_Proposal_ZeroBuild_Studio.pdf)

---

## 📝 License
This project is open-source and released under the [MIT License](LICENSE).

<div align="center">
  <i>Engineered with precision and passion by Md. Shirajul Islam &amp; Team (BUBT CSE 53).</i>
</div>
