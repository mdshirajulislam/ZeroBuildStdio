"""Admin Dashboard Renderer (100% Python) for ZeroBuildStdio.

Provides KPI analytics, shop management, order management, multi-theme customization,
store settings, and full product/stock/category/brand/label CRUD.
"""


def get_dashboard_html():
    css = """
    :root {
        --brand: #7c3aed;
        --accent-ui: #ffe000;
        --sidebar-bg: #ffffff;
        --page-bg: #f1f5f9;
        --auth-start: #0f172a;
        --auth-end: #581c87;
        --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
        --shadow-md: 0 4px 16px rgba(15, 23, 42, 0.06);
        --shadow-lg: 0 16px 40px rgba(15, 23, 42, 0.14);
    }
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; background-color: var(--page-bg); color: #0f172a; -webkit-font-smoothing: antialiased; }
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 999px; }
    ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }

    .app-container { display: flex; height: 100vh; overflow: hidden; }
    .sidebar { width: 264px; background-color: var(--sidebar-bg); border-right: 1px solid #e2e8f0; display: flex; flex-direction: column; box-shadow: 2px 0 12px rgba(15,23,42,0.03); z-index: 20; }
    .brand-bar { padding: 20px 20px 16px; border-bottom: 1px solid #f1f5f9; font-weight: 800; font-size: 18px; letter-spacing: -0.4px; color: var(--brand); display: flex; align-items: center; gap: 10px; }
    .search-box { padding: 12px 16px; border-bottom: 1px solid #f1f5f9; }
    .search-box input { width: 100%; padding: 9px 12px; border: 1px solid #e2e8f0; background: #f8fafc; border-radius: 10px; outline: none; font-size: 13px; transition: all 0.15s; }
    .search-box input:focus { background: #fff; border-color: var(--brand); box-shadow: 0 0 0 3px rgba(124,58,237,0.12); }

    .nav-menu { flex: 1; overflow-y: auto; padding: 10px 12px 20px; }
    .nav-section-label { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; color: #94a3b8; padding: 14px 10px 6px; }
    .nav-item { padding: 10px 12px; margin-bottom: 3px; border-radius: 10px; display: flex; align-items: center; justify-content: space-between; cursor: pointer; color: #475569; font-size: 13.5px; font-weight: 500; text-decoration: none; transition: all 0.15s ease; }
    .nav-item-content { display: flex; align-items: center; gap: 11px; }
    .nav-item:hover { background-color: #f1f5f9; color: #0f172a; }
    .nav-item.active { background-color: var(--brand); color: #fff; font-weight: 600; box-shadow: 0 4px 12px rgba(124,58,237,0.28); }

    .sub-menu { display: none; flex-direction: column; padding-left: 26px; margin: 2px 0 6px; border-left: 1px dashed #e2e8f0; margin-left: 20px; }
    .sub-menu.active { display: flex; }
    .sub-menu-item { padding: 8px 10px; border-radius: 8px; font-size: 13px; color: #64748b; text-decoration: none; display: flex; align-items: center; gap: 10px; cursor: pointer; transition: all 0.15s; }
    .sub-menu-item:hover { background: #f8fafc; color: var(--brand); }
    .sub-menu-item.active { color: var(--brand); background: #f5f3ff; font-weight: 600; }
    .sub-menu-circle { width: 6px; height: 6px; border: 1.5px solid #cbd5e1; border-radius: 50%; }
    .sub-menu-item.active .sub-menu-circle { border-color: var(--brand); background-color: var(--brand); }

    .main-content { flex: 1; display: flex; flex-direction: column; overflow-y: auto; background-color: var(--page-bg); }
    .top-header { background: rgba(255,255,255,0.9); backdrop-filter: blur(10px); position: sticky; top: 0; z-index: 15; padding: 13px 30px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; gap: 16px; flex-wrap: wrap; }
    .shop-switcher { display: flex; align-items: center; gap: 10px; background: #f8fafc; padding: 5px 10px 5px 14px; border-radius: 10px; border: 1px solid #e2e8f0; }
    .shop-switcher label { font-size: 12px; font-weight: 600; color: #64748b; display: flex; align-items: center; gap: 6px; }
    .status-dot { width: 8px; height: 8px; border-radius: 50%; background: #10b981; display: inline-block; box-shadow: 0 0 0 3px rgba(16,185,129,0.2); }
    .shop-switcher select { padding: 5px 10px; border: none; background: transparent; font-size: 13px; font-weight: 700; color: #0f172a; min-width: 190px; outline: none; cursor: pointer; }
    .header-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }

    .content-wrapper { padding: 26px 32px 40px; max-width: 1440px; width: 100%; margin: 0 auto; }
    .page-title { display: flex; justify-content: space-between; align-items: center; margin-bottom: 22px; flex-wrap: wrap; gap: 12px; }
    .page-title h1 { font-size: 24px; font-weight: 800; letter-spacing: -0.5px; color: #0f172a; margin-bottom: 3px; }
    .breadcrumb { font-size: 12px; color: #64748b; font-weight: 500; }
    .breadcrumb span { color: var(--brand); font-weight: 600; }

    /* Executive Quick-Action Hero */
    .welcome-hero { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 55%, var(--brand) 100%); color: #fff; border-radius: 16px; padding: 22px 26px; margin-bottom: 22px; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; box-shadow: var(--shadow-md); }
    .welcome-hero h2 { font-size: 18px; font-weight: 700; margin-bottom: 4px; }
    .welcome-hero p { font-size: 13px; color: rgba(255,255,255,0.82); }
    .quick-actions-row { display: flex; gap: 8px; flex-wrap: wrap; }
    .qa-btn { background: rgba(255,255,255,0.14); color: #fff; border: 1px solid rgba(255,255,255,0.22); padding: 8px 14px; border-radius: 9px; font-size: 12.5px; font-weight: 600; cursor: pointer; text-decoration: none; transition: background 0.15s; }
    .qa-btn:hover { background: rgba(255,255,255,0.24); }
    .qa-btn-accent { background: var(--accent-ui); color: #0f172a; border-color: transparent; }
    .qa-btn-accent:hover { filter: brightness(0.95); }

    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; margin-bottom: 24px; }
    .kpi-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 20px; box-shadow: var(--shadow-sm); transition: transform 0.18s ease, box-shadow 0.18s ease; position: relative; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; }
    .kpi-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
    .kpi-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
    .kpi-icon { width: 38px; height: 38px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 18px; }
    .kpi-icon-purple { background: #ede9fe; color: var(--brand); }
    .kpi-icon-blue { background: #dbeafe; color: #2563eb; }
    .kpi-icon-green { background: #dcfce7; color: #16a34a; }
    .kpi-icon-amber { background: #fef3c7; color: #d97706; }
    .kpi-label { font-size: 12px; color: #64748b; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; }
    .kpi-value { font-size: 28px; font-weight: 800; color: #0f172a; margin: 2px 0 6px; letter-spacing: -0.6px; font-variant-numeric: tabular-nums; }
    .kpi-sub { font-size: 11.5px; color: #64748b; line-height: 1.4; }

    .charts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 18px; margin-bottom: 24px; }
    .chart-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 16px; box-shadow: var(--shadow-sm); }
    .stock-quick { display: inline-flex; align-items: center; gap: 6px; }
    .stock-mini-btn { width: 24px; height: 24px; border-radius: 6px; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; font-weight: 700; font-size: 13px; line-height: 1; transition: all 0.12s; }
    .stock-mini-btn:hover { background: #0f172a; color: #fff; border-color: #0f172a; }

    .themes-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 18px; margin-bottom: 24px; }
    .theme-card { background: #fff; border-radius: 14px; padding: 18px; border: 2px solid #e2e8f0; box-shadow: var(--shadow-sm); transition: all 0.18s; }
    .theme-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
    .theme-card.active-theme { border-color: var(--brand); box-shadow: 0 6px 20px rgba(124,58,237,0.14); }
    .theme-swatch { height: 104px; border-radius: 10px; margin-bottom: 14px; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 18px; letter-spacing: -0.3px; }
    .theme-card h4 { font-size: 15px; margin-bottom: 4px; }
    .theme-card p { font-size: 12.5px; color: #64748b; margin-bottom: 14px; line-height: 1.45; }

    .btn-primary { background: var(--brand); color: #fff; padding: 9px 18px; border: none; border-radius: 9px; cursor: pointer; font-weight: 600; font-size: 13px; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; gap: 6px; transition: all 0.15s; box-shadow: 0 2px 6px rgba(124,58,237,0.22); }
    .btn-primary:hover { filter: brightness(0.92); transform: translateY(-1px); }
    .btn-dark { background: #0f172a; color: #fff; padding: 7px 14px; border: none; border-radius: 8px; cursor: pointer; font-size: 12px; font-weight: 600; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; text-align: center; gap: 5px; transition: all 0.15s; }
    .btn-dark:hover { background: #1e293b; }
    .btn-outline { background: #fff; color: #334155; padding: 7px 13px; border: 1px solid #cbd5e1; border-radius: 8px; cursor: pointer; font-size: 12px; font-weight: 600; text-decoration: none; display: inline-flex; align-items: center; justify-content: center; text-align: center; gap: 5px; transition: all 0.15s; }
    .btn-outline:hover { background: #f8fafc; border-color: #94a3b8; color: #0f172a; }
    .btn-danger { background: #fef2f2; color: #dc2626; padding: 7px 13px; border: 1px solid #fecaca; border-radius: 8px; cursor: pointer; font-size: 12px; font-weight: 600; display: inline-flex; align-items: center; justify-content: center; text-align: center; transition: all 0.15s; }
    .btn-danger:hover { background: #dc2626; color: #fff; border-color: #dc2626; }

    .settings-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 18px; }
    .setting-card { background: #fff; border-radius: 14px; padding: 20px; border: 1px solid #e2e8f0; box-shadow: var(--shadow-sm); transition: all 0.18s; }
    .setting-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
    .setting-header { margin-bottom: 14px; }
    .setting-title { font-size: 15px; font-weight: 700; color: #0f172a; margin-bottom: 5px; }
    .setting-desc { font-size: 12.5px; color: #64748b; line-height: 1.45; }
    .setting-action { display: flex; justify-content: space-between; align-items: center; border-top: 1px dashed #e2e8f0; padding-top: 14px; }
    .setting-icon { width: 38px; height: 38px; background: #f5f3ff; color: var(--brand); border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 18px; }

    .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(15,23,42,0.55); backdrop-filter: blur(4px); align-items: center; justify-content: center; z-index: 1000; padding: 16px; }
    .modal.active { display: flex; }
    .modal-content { background: #fff; padding: 28px; border-radius: 16px; width: 520px; max-width: 96%; max-height: 90vh; overflow-y: auto; box-shadow: var(--shadow-lg); border: 1px solid #e2e8f0; }
    .close-btn { float: right; font-size: 24px; cursor: pointer; color: #94a3b8; line-height: 1; transition: color 0.15s; }
    .close-btn:hover { color: #0f172a; }
    .form-group { margin-bottom: 15px; }
    .form-group label { display: block; margin-bottom: 6px; font-size: 12.5px; font-weight: 600; color: #334155; }
    .form-control { width: 100%; padding: 10px 12px; border: 1px solid #cbd5e1; border-radius: 9px; font-size: 13px; background: #fff; color: #0f172a; outline: none; transition: all 0.15s; }
    .form-control:focus { border-color: var(--brand); box-shadow: 0 0 0 3px rgba(124,58,237,0.12); }

    .table-container { background: #fff; padding: 22px; border-radius: 14px; border: 1px solid #e2e8f0; margin-bottom: 24px; overflow-x: auto; box-shadow: var(--shadow-sm); }
    .table-container h3 { font-size: 16px; font-weight: 700; color: #0f172a; }
    table { width: 100%; border-collapse: separate; border-spacing: 0; }
    th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid #f1f5f9; font-size: 13px; vertical-align: middle; }
    th { background: #f8fafc; font-weight: 700; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.4px; color: #64748b; }
    th:first-child { border-top-left-radius: 8px; }
    th:last-child { border-top-right-radius: 8px; }
    tbody tr { transition: background 0.12s; }
    tbody tr:hover { background: #f8fafc; }

    .pill { display: inline-flex; align-items: center; gap: 4px; padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; white-space: nowrap; }
    .pill-green { background: #dcfce7; color: #166534; }
    .pill-amber { background: #fef3c7; color: #92400e; }
    .pill-red { background: #fee2e2; color: #991b1b; }
    .pill-purple { background: #ede9fe; color: #5b21b6; }
    .pill-blue { background: #dbeafe; color: #1e40af; }

    .status-filter-bar { display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap; }
    .filter-pill { padding: 7px 14px; border-radius: 999px; border: 1px solid #e2e8f0; background: #fff; cursor: pointer; font-size: 12px; font-weight: 600; color: #475569; transition: all 0.15s; }
    .filter-pill:hover { border-color: #cbd5e1; color: #0f172a; }
    .filter-pill.active { background: var(--brand); color: #fff; border-color: var(--brand); box-shadow: 0 2px 8px rgba(124,58,237,0.22); }

    .toast { position: fixed; bottom: 24px; right: 26px; background: #0f172a; color: #fff; padding: 12px 20px; border-radius: 12px; font-size: 13px; font-weight: 600; z-index: 2000; display: none; box-shadow: var(--shadow-lg); }
    .toast.show { display: block; }

    /* SaaS Auth Gate */
    .auth-gate { position: fixed; inset: 0; background: linear-gradient(135deg, var(--auth-start) 0%, var(--brand) 55%, var(--auth-end) 100%); display: flex; align-items: center; justify-content: center; z-index: 3000; padding: 20px; }
    .auth-card { background: #fff; border-radius: 18px; width: 440px; max-width: 100%; padding: 32px; box-shadow: 0 25px 60px rgba(0,0,0,0.35); }
    .auth-logo { font-size: 24px; font-weight: 800; color: var(--brand); text-align: center; margin-bottom: 6px; letter-spacing: -0.4px; }
    .auth-sub { font-size: 13px; color: #64748b; text-align: center; margin-bottom: 24px; line-height: 1.55; }
    .auth-tabs { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; background: #f1f5f9; padding: 5px; border-radius: 12px; margin-bottom: 20px; }
    .auth-tab { border: none; background: transparent; padding: 9px 6px; border-radius: 9px; font-size: 12px; font-weight: 700; color: #475569; cursor: pointer; transition: all 0.15s; }
    .auth-tab.active { background: var(--brand); color: #fff; box-shadow: 0 2px 8px rgba(124,58,237,0.25); }
    .announcement-bar { background: var(--brand); color: #fff; text-align: center; padding: 9px 16px; font-size: 13px; font-weight: 600; display: none; }
    .low-stock-alert { background: #fef2f2; border: 1px solid #fecaca; color: #991b1b; border-radius: 12px; padding: 13px 18px; margin-bottom: 20px; display: none; justify-content: space-between; align-items: center; gap: 12px; font-size: 13px; font-weight: 500; }
    .feat-toggle-btn { padding: 4px 9px; border-radius: 7px; border: 1px solid #cbd5e1; font-size: 11px; font-weight: 600; cursor: pointer; background: #fff; color: #475569; transition: all 0.12s; }
    .feat-toggle-btn:hover { border-color: #94a3b8; }
    .feat-toggle-btn.granted { background: #dcfce7; border-color: #86efac; color: #166534; }
    .auth-error { background: #fee2e2; color: #991b1b; padding: 10px 12px; border-radius: 9px; font-size: 12.5px; margin-bottom: 14px; display: none; font-weight: 500; }

    /* SaaS Feature Store & Lock Banner */
    .feature-store-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-bottom: 24px; }
    @media (max-width: 820px) { .feature-store-grid { grid-template-columns: 1fr; } }
    .color-picker-wrap { display: flex; align-items: center; gap: 10px; border: 1px solid #cbd5e1; border-radius: 9px; padding: 5px 10px; background: #fff; }
    .color-picker-wrap input[type="color"] { width: 34px; height: 30px; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0; cursor: pointer; background: transparent; }
    .color-hex-badge { font-family: monospace; font-size: 12.5px; font-weight: 600; color: #334155; text-transform: uppercase; }
    .input-prefix-wrap { display: flex; align-items: center; border: 1px solid #cbd5e1; border-radius: 9px; overflow: hidden; background: #fff; }
    .input-prefix-wrap span { background: #f1f5f9; color: #64748b; padding: 10px 12px; font-size: 13px; font-weight: 600; border-right: 1px solid #cbd5e1; }
    .input-prefix-wrap input { border: none; border-radius: 0; box-shadow: none !important; }
    .feature-pack-card { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: var(--shadow-sm); transition: all 0.18s; }
    .feature-pack-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
    .feature-pack-card.owned { border-color: #10b981; background: linear-gradient(180deg, #f0fdf4 0%, #ffffff 100%); }
    .bundle-banner { background: linear-gradient(135deg, #1e1b4b 0%, var(--brand) 100%); color: #fff; border-radius: 16px; padding: 26px 28px; margin-bottom: 22px; display: flex; justify-content: space-between; align-items: center; gap: 18px; flex-wrap: wrap; box-shadow: var(--shadow-md); }
    .lock-banner { background: #fff; border: 2px dashed #c4b5fd; border-radius: 16px; padding: 40px 24px; text-align: center; margin-top: 12px; box-shadow: var(--shadow-sm); }
    .lock-badge { font-size: 11px; opacity: 0.85; }

    /* In-App Fullscreen Preview Modal (Storefront & Invoice) */
    .preview-modal { display: none; position: fixed; inset: 0; background: rgba(15,23,42,0.72); backdrop-filter: blur(5px); z-index: 2500; align-items: center; justify-content: center; padding: 18px; }
    .preview-modal.active { display: flex; }
    .preview-shell { width: 96%; max-width: 1320px; height: 92vh; background: #fff; border-radius: 16px; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 25px 70px rgba(0,0,0,0.4); border: 1px solid #334155; }
    .preview-bar { background: #0f172a; color: #fff; padding: 11px 18px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
    .preview-bar-title { font-size: 13.5px; font-weight: 700; display: flex; align-items: center; gap: 10px; }
    .preview-bar-actions { display: flex; align-items: center; gap: 8px; }
    .preview-btn { background: rgba(255,255,255,0.12); color: #fff; border: 1px solid rgba(255,255,255,0.2); padding: 6px 12px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; }
    .preview-btn:hover { background: rgba(255,255,255,0.22); }
    .preview-btn.active { background: var(--brand); border-color: var(--brand); }
    .preview-btn-print { background: var(--accent-ui); color: #0f172a; border: none; padding: 6px 14px; border-radius: 8px; font-size: 12px; font-weight: 700; cursor: pointer; }
    .preview-stage { flex: 1; background: #e2e8f0; display: flex; justify-content: center; overflow: hidden; }
    .preview-frame { width: 100%; height: 100%; border: none; background: #fff; transition: width 0.2s ease; }
    .preview-frame.mobile-mode { width: 410px; border-left: 1px solid #cbd5e1; border-right: 1px solid #cbd5e1; box-shadow: 0 0 30px rgba(0,0,0,0.15); }

    /* ========== ANDROID & MOBILE-FIRST RESPONSIVE SYSTEM ========== */
    html, body { overflow-x: hidden; -webkit-tap-highlight-color: transparent; touch-action: manipulation; }
    .mob-menu-btn { display: none; background: var(--brand); color: #fff; border: none; border-radius: 10px; width: 38px; height: 38px; font-size: 18px; font-weight: 700; cursor: pointer; align-items: center; justify-content: center; flex-shrink: 0; box-shadow: 0 2px 8px rgba(124,58,237,0.25); }
    .mob-sidebar-backdrop { display: none; position: fixed; inset: 0; background: rgba(15,23,42,0.62); backdrop-filter: blur(2px); z-index: 110; }
    .mob-sidebar-backdrop.active { display: block; }
    .mob-bottom-nav { display: none; }

    @media (max-width: 860px) {
        .app-container { height: 100vh; height: 100dvh; }
        .mob-menu-btn { display: inline-flex; }
        .sidebar {
            position: fixed; top: 0; left: 0; width: 280px; max-width: 84vw;
            height: 100vh; height: 100dvh; z-index: 120;
            transform: translateX(-105%); transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
            box-shadow: 8px 0 32px rgba(15,23,42,0.25);
        }
        .sidebar.mob-open { transform: translateX(0); }

        .top-header {
            padding: 10px 12px; gap: 8px;
            flex-wrap: wrap; align-items: center;
        }
        .shop-switcher {
            flex: 1 1 0; min-width: 0; padding: 4px 8px 4px 10px; gap: 6px;
        }
        .shop-switcher label { font-size: 0; gap: 0; }
        .shop-switcher select { min-width: 0; width: 100%; font-size: 13px; padding: 5px 4px; text-overflow: ellipsis; }
        .header-actions {
            width: 100%; justify-content: space-between; gap: 6px;
            flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch;
            padding-top: 6px; border-top: 1px solid #f1f5f9;
        }
        .header-actions .btn-outline, .header-actions .btn-primary, .header-actions .btn-dark {
            padding: 6px 9px; font-size: 11px; border-radius: 8px; white-space: nowrap; flex-shrink: 0;
        }
        #user-role-badge { font-size: 10.5px; white-space: nowrap; flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
        #user-role-badge .pill { max-width: 100%; overflow: hidden; text-overflow: ellipsis; display: inline-block; vertical-align: middle; }

        .content-wrapper { padding: 14px 12px 86px; }
        .page-title { margin-bottom: 14px; gap: 10px; }
        .page-title h1 { font-size: 19px; line-height: 1.25; }
        .page-title .btn-primary, .page-title .btn-outline { font-size: 12px; padding: 8px 13px; }

        .welcome-hero { padding: 16px 14px; border-radius: 14px; margin-bottom: 16px; gap: 12px; }
        .welcome-hero h2 { font-size: 15.5px; line-height: 1.3; }
        .welcome-hero p { font-size: 12px; line-height: 1.45; }
        .quick-actions-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; width: 100%; }
        .qa-btn { text-align: center; padding: 9px 8px; font-size: 11.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

        .low-stock-alert { flex-direction: column; align-items: flex-start; padding: 12px 14px; font-size: 12px; }
        .low-stock-alert .btn-danger { width: 100%; text-align: center; }

        .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-bottom: 16px; }
        .kpi-card { padding: 13px 12px; border-radius: 12px; }
        .kpi-top { margin-bottom: 6px; }
        .kpi-icon { width: 30px; height: 30px; font-size: 14px; border-radius: 8px; }
        .kpi-label { font-size: 10px; letter-spacing: 0.3px; }
        .kpi-value { font-size: 18px; word-break: break-word; }
        .kpi-sub { font-size: 10.5px; }

        .charts-grid { grid-template-columns: 1fr; gap: 12px; margin-bottom: 16px; }
        .chart-card { padding: 12px; border-radius: 12px; overflow: hidden; }
        .chart-card svg { width: 100%; height: auto; display: block; }

        .themes-grid, .settings-grid, .feature-store-grid { grid-template-columns: 1fr; gap: 12px; margin-bottom: 16px; }
        .theme-card, .setting-card, .feature-pack-card { padding: 15px; border-radius: 12px; }
        .bundle-banner { padding: 18px 16px; border-radius: 14px; }
        .bundle-banner h2 { font-size: 18px; }
        .lock-banner { padding: 26px 16px; }

        .table-container { padding: 14px 12px; border-radius: 12px; margin-bottom: 16px; -webkit-overflow-scrolling: touch; }
        .table-container h3 { font-size: 14.5px; }
        th, td { padding: 9px 10px; font-size: 12px; }
        th { white-space: nowrap; font-size: 10.5px; }
        .status-filter-bar { gap: 6px; overflow-x: auto; flex-wrap: nowrap; padding-bottom: 4px; -webkit-overflow-scrolling: touch; }
        .filter-pill { white-space: nowrap; padding: 6px 12px; font-size: 11.5px; flex-shrink: 0; }

        /* Auth Gate Scrollable on Small Android Screens */
        .auth-gate { align-items: flex-start; overflow-y: auto; padding: 16px 12px 28px; }
        .auth-card { padding: 22px 16px; border-radius: 16px; margin: auto; }
        .auth-logo { font-size: 21px; }
        .auth-sub { font-size: 12px; margin-bottom: 16px; }
        .auth-tab { font-size: 11.5px; padding: 9px 4px; }
        .form-control { font-size: 15px; padding: 10px 11px; }

        /* Collapse multi-column inline grids inside forms & cards on small phones */
        form [style*="grid-template-columns"],
        .modal-content [style*="grid-template-columns"],
        #view-platform-editor [style*="grid-template-columns"],
        #view-store-setting [style*="grid-template-columns"],
        #view-coupons [style*="grid-template-columns"] {
            grid-template-columns: 1fr !important;
        }

        /* Bottom-sheet Modals on Android */
        .modal { padding: 0; align-items: flex-end; }
        .modal-content {
            width: 100%; max-width: 100%; max-height: 90dvh;
            border-radius: 18px 18px 0 0; padding: 20px 16px 26px;
        }

        /* Fullscreen In-App Preview (Storefront & Invoice) on Mobile */
        .preview-modal { padding: 0; }
        .preview-shell { width: 100%; max-width: 100%; height: 100vh; height: 100dvh; border-radius: 0; border: none; }
        .preview-bar { padding: 10px 12px; gap: 8px; }
        .preview-bar-title { font-size: 12.5px; }
        #inapp-device-toggles { display: none !important; }
        .preview-frame, .preview-frame.mobile-mode { width: 100% !important; border: none; box-shadow: none; }

        /* Toast above Bottom Navigation */
        .toast { bottom: 72px; right: 14px; left: 14px; text-align: center; font-size: 12.5px; }

        /* Native Android-Style Bottom Navigation Bar */
        .mob-bottom-nav {
            display: grid; grid-template-columns: repeat(5, 1fr);
            position: fixed; bottom: 0; left: 0; right: 0; height: 60px;
            background: rgba(255,255,255,0.98); backdrop-filter: blur(12px);
            border-top: 1px solid #e2e8f0;
            box-shadow: 0 -4px 18px rgba(15,23,42,0.07);
            z-index: 80; padding-bottom: env(safe-area-inset-bottom, 0px);
        }
        .mob-bnav-btn {
            border: none; background: transparent; color: #64748b;
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            gap: 2px; font-size: 10px; font-weight: 600; cursor: pointer;
            transition: color 0.15s;
        }
        .mob-bnav-btn .bnav-ic { font-size: 18px; line-height: 1.1; }
        .mob-bnav-btn.active { color: var(--brand); font-weight: 700; }
    }
    """

    js = """
    document.addEventListener('DOMContentLoaded', () => {
        let currentUser = null;
        let platformConfig = null;
        let saasCatalog = null;

        function applyPlatformConfig(cfg) {
            if (!cfg) return;
            platformConfig = cfg;
            const root = document.documentElement.style;
            if (cfg.primary_color) root.setProperty('--brand', cfg.primary_color);
            if (cfg.accent_color) root.setProperty('--accent-ui', cfg.accent_color);
            if (cfg.sidebar_bg) root.setProperty('--sidebar-bg', cfg.sidebar_bg);
            if (cfg.page_bg) root.setProperty('--page-bg', cfg.page_bg);
            if (cfg.auth_bg_start) root.setProperty('--auth-start', cfg.auth_bg_start);
            if (cfg.auth_bg_end) root.setProperty('--auth-end', cfg.auth_bg_end);

            const setTxt = (id, val) => { const el = document.getElementById(id); if (el && val !== undefined) el.textContent = val; };
            setTxt('ui-brand-name', '⚡ ' + (cfg.platform_name || 'ZeroBuildStdio'));
            setTxt('ui-login-heading', cfg.login_heading || '⚡ ZeroBuildStdio SaaS');
            setTxt('ui-login-tagline', cfg.platform_tagline || '');
            setTxt('ui-dashboard-heading', cfg.dashboard_heading || 'Dashboard & Analytics');
            setTxt('ui-feature-store-heading', cfg.feature_store_heading || 'SaaS Feature Store & Billing');
            document.title = (cfg.platform_name || 'ZeroBuildStdio') + ' — SaaS Dashboard';

            const ann = document.getElementById('ui-announcement-bar');
            if (ann) {
                if (cfg.announcement_banner && cfg.announcement_banner.trim()) {
                    ann.textContent = cfg.announcement_banner.trim();
                    ann.style.display = 'block';
                } else {
                    ann.style.display = 'none';
                }
            }
        }

        async function loadAndApplyPlatformConfig() {
            const res = await fetch('/api/platform/config');
            if (res.ok) {
                const data = await res.json();
                applyPlatformConfig(data.config);
            }
        }

        function populatePlatformEditorForm() {
            if (!platformConfig) return;
            const c = platformConfig;
            const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.value = val ?? ''; };
            setVal('cfg-platform-name', c.platform_name);
            setVal('cfg-login-heading', c.login_heading);
            setVal('cfg-platform-tagline', c.platform_tagline);
            setVal('cfg-dashboard-heading', c.dashboard_heading);
            setVal('cfg-feature-store-heading', c.feature_store_heading);
            setVal('cfg-announcement-banner', c.announcement_banner);
            setVal('cfg-maintenance-title', c.maintenance_title);
            setVal('cfg-maintenance-message', c.maintenance_message);
            const setColor = (id, hexId, val) => {
                const el = document.getElementById(id);
                const hx = document.getElementById(hexId);
                if (el) {
                    el.value = val;
                    el.oninput = () => { if (hx) hx.textContent = el.value.toUpperCase(); };
                }
                if (hx) hx.textContent = (val || '').toUpperCase();
            };
            setColor('cfg-primary-color', 'hex-primary-color', c.primary_color || '#7c3aed');
            setColor('cfg-accent-color', 'hex-accent-color', c.accent_color || '#ffe000');
            setColor('cfg-sidebar-bg', 'hex-sidebar-bg', c.sidebar_bg || '#ffffff');
            setColor('cfg-page-bg', 'hex-page-bg', c.page_bg || '#f1f5f9');
            setColor('cfg-auth-start', 'hex-auth-start', c.auth_bg_start || '#0f172a');
            setColor('cfg-auth-end', 'hex-auth-end', c.auth_bg_end || '#581c87');
            setVal('cfg-bundle-name', c.bundle_name);
            setVal('cfg-bundle-price', c.bundle_price);
            setVal('cfg-bundle-desc', c.bundle_description);

            const fWrap = document.getElementById('cfg-features-editor');
            if (fWrap && c.features) {
                fWrap.innerHTML = Object.entries(c.features).map(([key, f]) => `
                    <div style="border:1px solid #e2e8f0;border-radius:12px;padding:16px;background:#f8fafc;margin-bottom:12px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                            <strong style="font-size:13px;color:#0f172a;">${f.icon || '✨'} ${f.name || key}</strong>
                            <span class="pill pill-purple">${key}</span>
                        </div>
                        <div style="display:flex;gap:12px;margin-bottom:10px;">
                            <div style="flex:2;">
                                <label style="display:block;font-size:11.5px;font-weight:600;color:#64748b;margin-bottom:4px;">Feature Title</label>
                                <input type="text" class="form-control cfg-feat-name" data-key="${key}" value="${f.name || ''}" placeholder="Feature Name">
                            </div>
                            <div style="flex:1;">
                                <label style="display:block;font-size:11.5px;font-weight:600;color:#64748b;margin-bottom:4px;">Price (৳)</label>
                                <input type="number" step="0.01" min="0" class="form-control cfg-feat-price" data-key="${key}" value="${f.price || 0}" placeholder="Price">
                            </div>
                        </div>
                        <div>
                            <label style="display:block;font-size:11.5px;font-weight:600;color:#64748b;margin-bottom:4px;">Description</label>
                            <input type="text" class="form-control cfg-feat-desc" data-key="${key}" value="${f.description || ''}" placeholder="Feature Description">
                        </div>
                    </div>
                `).join('');
            }
        }

        document.getElementById('platform-config-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const featuresPayload = {};
            document.querySelectorAll('.cfg-feat-name').forEach(el => {
                const k = el.getAttribute('data-key');
                featuresPayload[k] = {
                    name: el.value.trim(),
                    price: parseFloat(document.querySelector(`.cfg-feat-price[data-key="${k}"]`).value || '0'),
                    description: document.querySelector(`.cfg-feat-desc[data-key="${k}"]`).value.trim()
                };
            });
            const payload = {
                platform_name: document.getElementById('cfg-platform-name').value.trim(),
                login_heading: document.getElementById('cfg-login-heading').value.trim(),
                platform_tagline: document.getElementById('cfg-platform-tagline').value.trim(),
                dashboard_heading: document.getElementById('cfg-dashboard-heading').value.trim(),
                feature_store_heading: document.getElementById('cfg-feature-store-heading').value.trim(),
                announcement_banner: document.getElementById('cfg-announcement-banner').value.trim(),
                maintenance_title: document.getElementById('cfg-maintenance-title').value.trim(),
                maintenance_message: document.getElementById('cfg-maintenance-message').value.trim(),
                primary_color: document.getElementById('cfg-primary-color').value,
                accent_color: document.getElementById('cfg-accent-color').value,
                sidebar_bg: document.getElementById('cfg-sidebar-bg').value,
                page_bg: document.getElementById('cfg-page-bg').value,
                auth_bg_start: document.getElementById('cfg-auth-start').value,
                auth_bg_end: document.getElementById('cfg-auth-end').value,
                bundle_name: document.getElementById('cfg-bundle-name').value.trim(),
                bundle_price: parseFloat(document.getElementById('cfg-bundle-price').value || '1199'),
                bundle_description: document.getElementById('cfg-bundle-desc').value.trim(),
                features: featuresPayload
            };
            const res = await fetch('/api/platform/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.ok) {
                applyPlatformConfig(data.config);
                showToast('Platform settings saved & applied live!');
            } else {
                showToast(data.error || 'Failed to save platform settings');
            }
        });

        document.getElementById('reset-platform-config-btn').addEventListener('click', async () => {
            if (!confirm('Reset all platform text, colors, and prices to defaults?')) return;
            const res = await fetch('/api/platform/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ reset: true })
            });
            const data = await res.json();
            if (res.ok) {
                applyPlatformConfig(data.config);
                populatePlatformEditorForm();
                showToast('Platform settings reset to defaults!');
            }
        });
        let allShops = [];
        let currentShop = null;
        let currentOrders = [];
        let orderStatusFilter = 'All';
        let editingProductId = null;
        let editingProductExistingImage = '';
        let currentEditSetting = null;
        let pendingPurchaseFeature = null;

        function hasFeature(key) {
            if (!currentUser) return false;
            if (currentUser.is_admin || currentUser.role === 'admin') return true;
            return (currentUser.unlocked_features || []).includes(key);
        }

        function showAuthError(msg) {
            const box = document.getElementById('auth-error-box');
            box.textContent = msg;
            box.style.display = 'block';
        }
        function clearAuthError() {
            document.getElementById('auth-error-box').style.display = 'none';
        }

        // Auth tabs switching
        document.querySelectorAll('.auth-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                clearAuthError();
                document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                const mode = tab.getAttribute('data-auth-tab');
                document.getElementById('form-user-login').style.display = mode === 'login' ? 'block' : 'none';
                document.getElementById('form-user-register').style.display = mode === 'register' ? 'block' : 'none';
                document.getElementById('form-admin-login').style.display = mode === 'admin' ? 'block' : 'none';
            });
        });

        function applyUserSessionUI() {
            const gate = document.getElementById('auth-gate');
            const app = document.getElementById('app-shell');
            if (!currentUser) {
                gate.style.display = 'flex';
                app.style.display = 'none';
                return;
            }
            gate.style.display = 'none';
            app.style.display = 'flex';

            const badgeEl = document.getElementById('user-role-badge');
            const platNav = document.getElementById('nav-platform-editor');
            const profBtn = document.getElementById('open-profile-btn');
            if (currentUser.is_admin) {
                badgeEl.innerHTML = `<span class="pill pill-purple">👑 ${currentUser.name} (ADMIN • All Features)</span>`;
                if (platNav) platNav.style.display = 'flex';
                if (profBtn) profBtn.style.display = 'none';
            } else {
                const count = (currentUser.unlocked_features || []).length;
                badgeEl.innerHTML = `<span class="pill pill-blue">👤 ${currentUser.name} (USER • ${count}/4 Features)</span>`;
                if (platNav) platNav.style.display = 'none';
                if (profBtn) profBtn.style.display = 'inline-block';
            }

            // Show lock badges on gated nav items for standard users
            document.getElementById('lock-theme').textContent = hasFeature('custom_themes') ? '' : '🔒';
            document.getElementById('lock-coupons').textContent = hasFeature('coupons_marketing') ? '' : '🔒';
            document.getElementById('lock-subscribers').textContent = hasFeature('coupons_marketing') ? '' : '🔒';

            // Show/hide pro controls based on entitlements
            const chartsEl = document.getElementById('dashboard-charts-section');
            const chartsLock = document.getElementById('dashboard-charts-lock');
            if (hasFeature('analytics_pro')) {
                chartsEl.style.display = 'grid';
                chartsLock.style.display = 'none';
            } else {
                chartsEl.style.display = 'none';
                chartsLock.style.display = 'block';
            }

            const expOrd = document.getElementById('export-orders-btn');
            const expProd = document.getElementById('export-products-btn');
            if (expOrd) expOrd.style.display = hasFeature('analytics_pro') ? 'inline-block' : 'none';
            if (expProd) expProd.style.display = hasFeature('analytics_pro') ? 'inline-block' : 'none';

            // Shipping rules lock notice in Store Setting
            const shipWrap = document.getElementById('custom-shipping-fields');
            const shipLock = document.getElementById('custom-shipping-lock');
            if (shipWrap && shipLock) {
                shipWrap.style.display = hasFeature('inventory_variants') ? 'flex' : 'none';
                shipLock.style.display = hasFeature('inventory_variants') ? 'none' : 'block';
            }
        }

        async function checkAuthSession() {
            await loadAndApplyPlatformConfig();
            const res = await fetch('/api/auth/me');
            const data = await res.json();
            if (data.authenticated && data.user) {
                currentUser = data.user;
                applyUserSessionUI();
                await fetchShops();
            } else {
                currentUser = null;
                applyUserSessionUI();
            }
        }

        // User Profile & Password Change
        const profileModal = document.getElementById('profile-modal');
        document.getElementById('close-profile').addEventListener('click', () => profileModal.classList.remove('active'));
        document.getElementById('open-profile-btn').addEventListener('click', () => {
            if (!currentUser) return;
            document.getElementById('prof-name').value = currentUser.name || '';
            document.getElementById('prof-email').value = currentUser.email || '';
            document.getElementById('prof-cur-pass').value = '';
            document.getElementById('prof-new-pass').value = '';
            profileModal.classList.add('active');
        });
        document.getElementById('profile-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                name: document.getElementById('prof-name').value.trim(),
                current_password: document.getElementById('prof-cur-pass').value,
                new_password: document.getElementById('prof-new-pass').value
            };
            const res = await fetch('/api/auth/profile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.ok) {
                currentUser = data.user;
                applyUserSessionUI();
                profileModal.classList.remove('active');
                showToast('Profile updated successfully!');
            } else {
                showToast(data.error || 'Could not update profile');
            }
        });

        document.getElementById('form-user-login').addEventListener('submit', async (e) => {
            e.preventDefault();
            clearAuthError();
            const res = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    mode: 'user',
                    email: document.getElementById('login-email').value.trim(),
                    password: document.getElementById('login-password').value
                })
            });
            const data = await res.json();
            if (res.ok) {
                currentUser = data.user;
                applyUserSessionUI();
                switchView('dashboard');
                fetchShops();
                showToast('Welcome back, ' + currentUser.name + '!');
            } else {
                showAuthError(data.error || 'Login failed');
            }
        });

        // Auto-slugify store subdomain while typing Shop Name in Registration
        const regShopNameEl = document.getElementById('reg-shop-name');
        const regShopSubEl = document.getElementById('reg-shop-subdomain');
        if (regShopNameEl && regShopSubEl) {
            regShopNameEl.addEventListener('input', () => {
                if (!regShopSubEl.dataset.touched) {
                    regShopSubEl.value = regShopNameEl.value.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
                }
            });
            regShopSubEl.addEventListener('input', () => { regShopSubEl.dataset.touched = '1'; });
        }

        document.getElementById('form-user-register').addEventListener('submit', async (e) => {
            e.preventDefault();
            clearAuthError();
            const res = await fetch('/api/auth/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: document.getElementById('reg-name').value.trim(),
                    email: document.getElementById('reg-email').value.trim(),
                    password: document.getElementById('reg-password').value,
                    shop_name: document.getElementById('reg-shop-name').value.trim(),
                    subdomain: document.getElementById('reg-shop-subdomain').value.trim(),
                    theme: document.getElementById('reg-shop-theme').value,
                    primary_color: document.getElementById('reg-shop-color').value
                })
            });
            const data = await res.json();
            if (res.ok) {
                currentUser = data.user;
                applyUserSessionUI();
                switchView('dashboard');
                await fetchShops(data.shop ? data.shop.id : null);
                showToast(data.message || 'Your store & mobile app are live!');
            } else {
                showAuthError(data.error || 'Registration failed');
            }
        });

        document.getElementById('form-admin-login').addEventListener('submit', async (e) => {
            e.preventDefault();
            clearAuthError();
            const res = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    mode: 'admin',
                    email: document.getElementById('admin-email').value.trim(),
                    password: document.getElementById('admin-password').value
                })
            });
            const data = await res.json();
            if (res.ok) {
                currentUser = data.user;
                applyUserSessionUI();
                switchView('dashboard');
                fetchShops();
                showToast('Logged in as Super Admin — All Features Unlocked!');
            } else {
                showAuthError(data.error || 'Invalid admin password');
            }
        });

        document.getElementById('logout-btn').addEventListener('click', async () => {
            await fetch('/api/auth/logout', { method: 'POST' });
            currentUser = null;
            applyUserSessionUI();
        });

        // Feature Store & Billing
        const purchaseModal = document.getElementById('purchase-modal');
        document.getElementById('close-purchase').addEventListener('click', () => purchaseModal.classList.remove('active'));

        async function fetchFeatureStore() {
            const [fRes, bRes] = await Promise.all([
                fetch('/api/saas/features'),
                fetch('/api/saas/billing')
            ]);
            if (fRes.ok) {
                saasCatalog = await fRes.json();
                renderFeatureStore(saasCatalog);
            }
            if (bRes.ok) {
                const billing = await bRes.json();
                renderBillingSection(billing);
            }
        }

        function renderFeatureStore(data) {
            const bundleEl = document.getElementById('saas-bundle-banner');
            const gridEl = document.getElementById('saas-features-grid');
            const b = data.bundle;
            const isAdmin = currentUser && currentUser.is_admin;

            if (isAdmin) {
                bundleEl.innerHTML = `
                    <div>
                        <h3 style="margin-bottom:4px;">👑 Super Admin Access Active</h3>
                        <p style="font-size:13px;opacity:0.9;">You automatically have 100% of all SaaS features unlocked without purchasing.</p>
                    </div>
                    <span class="pill pill-green" style="font-size:13px;padding:6px 14px;">All Features Unlocked</span>
                `;
            } else {
                bundleEl.innerHTML = `
                    <div>
                        <div style="font-size:11px;font-weight:700;text-transform:uppercase;opacity:0.85;">Best Value • Save ৳${b.savings.toFixed(0)} (${b.discount_pct}% OFF)</div>
                        <h3 style="font-size:20px;margin:4px 0;">${b.name}</h3>
                        <p style="font-size:13px;opacity:0.9;">Unlock all 4 pro modules at once — Themes, Coupons, SVG Analytics/Invoices/CSV & Variants/Shipping.</p>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:12px;text-decoration:line-through;opacity:0.75;">৳${b.original_price.toFixed(0)}</div>
                        <div style="font-size:26px;font-weight:800;margin-bottom:8px;">৳${b.price.toFixed(0)}</div>
                        ${b.unlocked
                            ? '<span class="pill pill-green" style="font-size:12px;padding:6px 14px;">✓ All Unlocked</span>'
                            : `<button type="button" class="btn-dark buy-feature-btn" data-key="pro_bundle" data-name="${b.name}" data-price="${b.price}" style="background:#ffe000;color:#111;padding:9px 18px;font-size:13px;">Buy Pro Bundle</button>`}
                    </div>
                `;
            }

            gridEl.innerHTML = (data.features || []).map(f => `
                <div class="feature-pack-card ${f.unlocked ? 'owned' : ''}">
                    <div>
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                            <span style="font-size:28px;">${f.icon}</span>
                            ${f.unlocked ? '<span class="pill pill-green">✓ Unlocked</span>' : '<span class="pill pill-amber">🔒 Locked</span>'}
                        </div>
                        <h4 style="font-size:15px;margin-bottom:6px;">${f.name}</h4>
                        <p style="font-size:12px;color:#64748b;line-height:1.5;margin-bottom:16px;">${f.description}</p>
                    </div>
                    <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px dashed #e2e8f0;padding-top:12px;">
                        <strong style="font-size:18px;">৳${Number(f.price).toFixed(0)}</strong>
                        ${f.unlocked
                            ? '<span style="font-size:12px;color:#16a34a;font-weight:700;">Active</span>'
                            : `<button type="button" class="btn-primary buy-feature-btn" data-key="${f.key}" data-name="${f.name}" data-price="${f.price}">Buy Feature</button>`}
                    </div>
                </div>
            `).join('');

            document.querySelectorAll('.buy-feature-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    pendingPurchaseFeature = {
                        key: btn.getAttribute('data-key'),
                        name: btn.getAttribute('data-name'),
                        price: parseFloat(btn.getAttribute('data-price'))
                    };
                    document.getElementById('purchase-item-name').textContent = pendingPurchaseFeature.name;
                    document.getElementById('purchase-item-price').textContent = '৳' + pendingPurchaseFeature.price.toFixed(2);
                    purchaseModal.classList.add('active');
                });
            });
        }

        function renderBillingSection(billing) {
            const adminUsersBox = document.getElementById('admin-users-section');
            const pBody = document.querySelector('#saas-purchases-table tbody');
            pBody.innerHTML = '';
            const purchases = billing.purchases || [];
            if (purchases.length === 0) {
                pBody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#64748b;">No feature purchases yet.</td></tr>';
            } else {
                purchases.forEach(p => {
                    pBody.innerHTML += `
                        <tr>
                            <td style="font-family:monospace;font-weight:700;">${p.receipt_number}</td>
                            <td><strong>${p.user_name}</strong><br><small style="color:#64748b;">${p.user_email}</small></td>
                            <td>${p.feature_name}</td>
                            <td><strong>৳${Number(p.amount).toFixed(2)}</strong> (${p.payment_method})</td>
                            <td><span class="pill pill-green">${p.status}</span></td>
                        </tr>
                    `;
                });
            }

            if (billing.role === 'admin') {
                adminUsersBox.style.display = 'block';
                document.getElementById('admin-saas-revenue').textContent = `Total SaaS Revenue: ৳${Number(billing.total_saas_revenue || 0).toFixed(2)}`;
                const uBody = document.querySelector('#admin-users-table tbody');
                uBody.innerHTML = '';
                const users = billing.users || [];
                if (users.length === 0) {
                    uBody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#64748b;">No registered users yet.</td></tr>';
                } else {
                    const featButtons = [
                        { key: 'custom_themes', label: '🎨 Themes' },
                        { key: 'coupons_marketing', label: '🎟️ Coupons' },
                        { key: 'analytics_pro', label: '📊 Analytics' },
                        { key: 'inventory_variants', label: '📦 Variants' }
                    ];
                    users.forEach(u => {
                        const owned = u.unlocked_features || [];
                        const toggles = featButtons.map(fb => {
                            const has = owned.includes(fb.key);
                            return `<button type="button" class="feat-toggle-btn ${has ? 'granted' : ''}" data-uid="${u.id}" data-fkey="${fb.key}" data-action="${has ? 'revoke' : 'grant'}">${has ? '✓ ' : '+ '}${fb.label}</button>`;
                        }).join(' ');
                        uBody.innerHTML += `<tr><td><strong>${u.name}</strong></td><td>${u.email}</td><td><span class="pill pill-blue">${u.role}</span></td><td style="display:flex;gap:5px;flex-wrap:wrap;">${toggles}</td></tr>`;
                    });
                    document.querySelectorAll('.feat-toggle-btn').forEach(btn => {
                        btn.addEventListener('click', async () => {
                            const res = await fetch('/api/saas/admin/user-features', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                    user_id: btn.getAttribute('data-uid'),
                                    feature_key: btn.getAttribute('data-fkey'),
                                    action: btn.getAttribute('data-action')
                                })
                            });
                            if (res.ok) {
                                showToast('User feature entitlement updated!');
                                fetchFeatureStore();
                            }
                        });
                    });
                }
            } else {
                adminUsersBox.style.display = 'none';
            }
        }

        document.getElementById('confirm-purchase-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!pendingPurchaseFeature) return;
            const res = await fetch('/api/saas/purchase', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    feature_key: pendingPurchaseFeature.key,
                    payment_method: document.getElementById('purchase-payment-method').value
                })
            });
            const data = await res.json();
            if (res.ok) {
                currentUser = data.user;
                purchaseModal.classList.remove('active');
                applyUserSessionUI();
                fetchFeatureStore();
                showToast(data.message || 'Feature unlocked!');
            } else {
                showToast(data.error || 'Purchase failed');
            }
        });

        function showToast(msg) {
            const t = document.getElementById('toast');
            t.textContent = msg;
            t.classList.add('show');
            clearTimeout(window._dashToast);
            window._dashToast = setTimeout(() => t.classList.remove('show'), 2600);
        }

        function getCategoryName(cat) {
            return (typeof cat === 'object' && cat !== null) ? (cat.name || '') : String(cat || '');
        }

        function getCategoryImage(cat) {
            if (typeof cat === 'object' && cat !== null) {
                return cat.image || cat.image_url || '';
            }
            return '';
        }

        // Sidebar search filter
        const sidebarSearch = document.getElementById('sidebar-search');
        sidebarSearch.addEventListener('input', (e) => {
            const q = e.target.value.trim().toLowerCase();
            document.querySelectorAll('.nav-menu a').forEach(a => {
                const txt = a.textContent.trim().toLowerCase();
                a.style.display = (!q || txt.includes(q)) ? 'flex' : 'none';
            });
            if (q) document.getElementById('products-sub-menu').classList.add('active');
        });

        // Navigation
        const views = ['dashboard', 'feature-store', 'platform-editor', 'orders', 'coupons', 'subscribers', 'theme', 'store-setting', 'brand', 'label', 'category', 'product-list'];
        let activeView = 'dashboard';

        function switchView(v) {
            activeView = v;
            document.querySelectorAll('.nav-item, .sub-menu-item').forEach(i => i.classList.remove('active'));
            const btn = document.getElementById(`nav-${v}`);
            if (btn) {
                btn.classList.add('active');
                if (btn.classList.contains('sub-menu-item')) {
                    document.getElementById('nav-products-toggle').classList.add('active');
                    document.getElementById('products-sub-menu').classList.add('active');
                }
            }
            views.forEach(view => {
                const el = document.getElementById(`view-${view}`);
                if (el) el.style.display = (view === v) ? 'block' : 'none';
            });
            refreshActiveView();
        }

        function refreshActiveView() {
            updateHeaderLinks();
            if (activeView === 'feature-store') {
                fetchFeatureStore();
                return;
            }
            if (activeView === 'platform-editor') {
                populatePlatformEditorForm();
                return;
            }
            // Enforce feature gates for non-admin users
            if (activeView === 'theme') {
                const unlocked = hasFeature('custom_themes');
                document.getElementById('theme-unlocked-body').style.display = unlocked ? 'block' : 'none';
                document.getElementById('theme-locked-banner').style.display = unlocked ? 'none' : 'block';
                if (unlocked && currentShop) renderThemeWorkspace();
                return;
            }
            if (activeView === 'coupons') {
                const unlocked = hasFeature('coupons_marketing');
                document.getElementById('coupons-unlocked-body').style.display = unlocked ? 'block' : 'none';
                document.getElementById('coupons-locked-banner').style.display = unlocked ? 'none' : 'block';
                document.getElementById('add-coupon-btn').style.display = unlocked ? 'inline-block' : 'none';
                if (unlocked && currentShop) fetchCoupons();
                return;
            }
            if (activeView === 'subscribers') {
                const unlocked = hasFeature('coupons_marketing');
                document.getElementById('subscribers-unlocked-body').style.display = unlocked ? 'block' : 'none';
                document.getElementById('subscribers-locked-banner').style.display = unlocked ? 'none' : 'block';
                if (unlocked && currentShop) fetchSubscribers();
                return;
            }
            if (!currentShop) return;
            if (activeView === 'dashboard') fetchAnalytics();
            if (activeView === 'orders') fetchOrders();
            if (activeView === 'store-setting') populateStoreSettingsForm();
            if (activeView === 'product-list') fetchProducts();
            if (['brand', 'label', 'category'].includes(activeView)) renderSettingsList(activeView);
        }

        document.querySelectorAll('.go-feature-store').forEach(btn => {
            btn.addEventListener('click', () => switchView('feature-store'));
        });

        views.forEach(v => {
            const btn = document.getElementById(`nav-${v}`);
            if (btn) {
                btn.addEventListener('click', (e) => {
                    e.preventDefault();
                    switchView(v);
                });
            }
        });

        const prodToggle = document.getElementById('nav-products-toggle');
        const prodSubMenu = document.getElementById('products-sub-menu');
        prodToggle.addEventListener('click', (e) => {
            e.preventDefault();
            prodSubMenu.classList.toggle('active');
        });

        // Modals
        const shopModal = document.getElementById('shop-modal');
        const settingModal = document.getElementById('edit-setting-modal');
        const productModal = document.getElementById('product-modal');
        const brandModal = document.getElementById('brand-modal');
        const labelModal = document.getElementById('label-modal');
        const categoryModal = document.getElementById('category-modal');
        const couponModal = document.getElementById('coupon-modal');

        document.getElementById('close-create').addEventListener('click', () => shopModal.classList.remove('active'));
        document.getElementById('close-setting').addEventListener('click', () => settingModal.classList.remove('active'));
        document.getElementById('close-product').addEventListener('click', () => productModal.classList.remove('active'));
        document.getElementById('close-brand').addEventListener('click', () => brandModal.classList.remove('active'));
        document.getElementById('close-label').addEventListener('click', () => labelModal.classList.remove('active'));
        document.getElementById('close-category').addEventListener('click', () => categoryModal.classList.remove('active'));
        document.getElementById('close-coupon').addEventListener('click', () => couponModal.classList.remove('active'));
        document.getElementById('add-shop-btn').addEventListener('click', () => {
            if (currentUser && !currentUser.is_admin && currentUser.email) {
                document.getElementById('shop-email').value = currentUser.email;
            }
            shopModal.classList.add('active');
        });
        document.getElementById('add-coupon-btn').addEventListener('click', () => { if (checkShop()) couponModal.classList.add('active'); });

        function checkShop() {
            if (!currentShop) {
                showToast('Please create or select a shop first.');
                return false;
            }
            return true;
        }

        // In-App Preview Modal (keeps everything inside one tab!)
        const previewModal = document.getElementById('inapp-preview-modal');
        const previewFrame = document.getElementById('inapp-preview-frame');
        const previewTitle = document.getElementById('inapp-preview-title');
        const previewPrintBtn = document.getElementById('inapp-preview-print');
        const previewDeviceWrap = document.getElementById('inapp-device-toggles');

        function openInAppPreview(url, title, mode = 'storefront', startMobile = false) {
            previewTitle.textContent = title;
            if (startMobile && mode === 'storefront') {
                previewFrame.classList.add('mobile-mode');
                document.getElementById('prev-desktop-btn').classList.remove('active');
                document.getElementById('prev-mobile-btn').classList.add('active');
            } else {
                previewFrame.classList.remove('mobile-mode');
                document.getElementById('prev-desktop-btn').classList.add('active');
                document.getElementById('prev-mobile-btn').classList.remove('active');
            }
            previewPrintBtn.style.display = (mode === 'invoice') ? 'inline-block' : 'none';
            previewDeviceWrap.style.display = (mode === 'storefront') ? 'flex' : 'none';
            previewFrame.src = url;
            previewModal.classList.add('active');
        }

        const heroMobileBtn = document.getElementById('hero-preview-mobile-btn');
        if (heroMobileBtn) {
            heroMobileBtn.addEventListener('click', () => {
                if (!checkShop()) return;
                openInAppPreview(`/s/${currentShop.subdomain}`, `📱 Mobile App Preview — ${currentShop.name} (/s/${currentShop.subdomain})`, 'storefront', true);
            });
        }

        function closeInAppPreview() {
            previewModal.classList.remove('active');
            previewFrame.src = 'about:blank';
        }

        document.getElementById('inapp-preview-close').addEventListener('click', closeInAppPreview);
        previewModal.addEventListener('click', (e) => { if (e.target === previewModal) closeInAppPreview(); });
        document.getElementById('inapp-preview-reload').addEventListener('click', () => {
            if (previewFrame.src && previewFrame.src !== 'about:blank') previewFrame.src = previewFrame.src;
        });
        previewPrintBtn.addEventListener('click', () => {
            if (previewFrame.contentWindow) previewFrame.contentWindow.print();
        });
        document.getElementById('prev-desktop-btn').addEventListener('click', () => {
            previewFrame.classList.remove('mobile-mode');
            document.getElementById('prev-desktop-btn').classList.add('active');
            document.getElementById('prev-mobile-btn').classList.remove('active');
        });
        document.getElementById('prev-mobile-btn').addEventListener('click', () => {
            previewFrame.classList.add('mobile-mode');
            document.getElementById('prev-mobile-btn').classList.add('active');
            document.getElementById('prev-desktop-btn').classList.remove('active');
        });
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && previewModal.classList.contains('active')) closeInAppPreview();
        });

        function updateHeaderLinks() {
            const visitBtn = document.getElementById('header-visit-store');
            if (currentShop) {
                visitBtn.style.display = 'inline-flex';
                visitBtn.onclick = (e) => {
                    e.preventDefault();
                    openInAppPreview(`/s/${currentShop.subdomain}`, `🛍️ Live Storefront — ${currentShop.name} (/s/${currentShop.subdomain})`, 'storefront');
                };
            } else {
                visitBtn.style.display = 'none';
            }
        }

        // Shop Selector (attach listener once!)
        const shopSelector = document.getElementById('active-shop-selector');
        shopSelector.addEventListener('change', (e) => {
            currentShop = allShops.find(s => s.id === e.target.value) || null;
            renderShopsTable();
            refreshActiveView();
        });

        async function fetchShops(keepSelectedId = null) {
            const res = await fetch('/api/shops');
            const data = await res.json();
            allShops = data.shops || [];

            const targetId = keepSelectedId || (currentShop ? currentShop.id : null);
            currentShop = allShops.find(s => s.id === targetId) || allShops[0] || null;

            populateShopSelector();
            renderShopsTable();
            refreshActiveView();
        }

        function populateShopSelector() {
            shopSelector.innerHTML = '';
            if (allShops.length === 0) {
                shopSelector.innerHTML = '<option value="">No shops yet</option>';
                return;
            }
            allShops.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s.id;
                opt.textContent = `${s.name} (/s/${s.subdomain})`;
                if (currentShop && s.id === currentShop.id) opt.selected = true;
                shopSelector.appendChild(opt);
            });
        }

        function renderShopsTable() {
            const tbody = document.querySelector('#shops-table tbody');
            tbody.innerHTML = '';
            if (allShops.length === 0) {
                tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:#64748b;">No shops created yet. Click "+ Create New Shop" to get started.</td></tr>';
                return;
            }
            allShops.forEach(shop => {
                const isSelected = currentShop && currentShop.id === shop.id;
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${shop.name}</strong> ${isSelected ? '<span class="pill pill-purple">Active</span>' : ''}</td>
                    <td><span class="pill pill-blue">${shop.theme || 'stolen'}</span></td>
                    <td><a href="#" class="open-store-inapp" data-sub="${shop.subdomain}" data-name="${shop.name}" style="color:var(--brand);font-weight:600;">/s/${shop.subdomain}</a></td>
                    <td style="display:flex;gap:6px;">
                        <button type="button" class="btn-outline select-shop-btn" data-id="${shop.id}">${isSelected ? 'Selected' : 'Manage'}</button>
                        <button type="button" class="btn-dark open-store-inapp" data-sub="${shop.subdomain}" data-name="${shop.name}">Preview Store</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
            document.querySelectorAll('.open-store-inapp').forEach(el => {
                el.addEventListener('click', (e) => {
                    e.preventDefault();
                    const sub = el.getAttribute('data-sub');
                    const sname = el.getAttribute('data-name');
                    openInAppPreview(`/s/${sub}`, `🛍️ Live Storefront — ${sname} (/s/${sub})`, 'storefront');
                });
            });
            document.querySelectorAll('.select-shop-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    const id = btn.getAttribute('data-id');
                    currentShop = allShops.find(s => s.id === id) || null;
                    shopSelector.value = id;
                    renderShopsTable();
                    refreshActiveView();
                    showToast(`Switched to ${currentShop.name}`);
                });
            });
        }

        // Analytics KPIs + Pure-Python SVG Charts
        async function fetchAnalytics() {
            if (!currentShop) return;
            const res = await fetch(`/api/analytics?shop_id=${encodeURIComponent(currentShop.id)}`);
            if (!res.ok) return;
            const data = await res.json();
            const a = data.analytics || {};
            document.getElementById('kpi-revenue').textContent = `৳${Number(a.total_revenue || 0).toFixed(2)}`;
            document.getElementById('kpi-revenue-sub').textContent = `Delivered: ৳${Number(a.delivered_revenue || 0).toFixed(2)} | AOV: ৳${Number(a.average_order_value || 0).toFixed(2)}`;
            document.getElementById('kpi-orders').textContent = a.total_orders || 0;
            document.getElementById('kpi-orders-sub').textContent = `Pending: ${a.pending_orders || 0} • Delivered: ${a.delivered_orders || 0} • Cancelled: ${a.cancelled_orders || 0}`;
            document.getElementById('kpi-products').textContent = a.total_products || 0;
            document.getElementById('kpi-products-sub').textContent = `In Stock: ${a.in_stock_products || 0} • Low: ${a.low_stock_products || 0} • Out: ${a.out_of_stock_products || 0}`;
            document.getElementById('kpi-inventory').textContent = `৳${Number(a.total_inventory_value || 0).toFixed(2)}`;
            document.getElementById('kpi-inventory-sub').textContent = `${a.total_inventory_units || 0} units in stock • ${a.total_items_sold || 0} items sold`;
            if (data.charts) {
                document.getElementById('chart-order-status').innerHTML = data.charts.order_status_svg || '';
                document.getElementById('chart-revenue-breakdown').innerHTML = data.charts.revenue_breakdown_svg || '';
            }
            const lowAlert = document.getElementById('low-stock-alert');
            const lowCount = (a.low_stock_products || 0) + (a.out_of_stock_products || 0);
            if (lowAlert) {
                if (lowCount > 0) {
                    document.getElementById('low-stock-msg').textContent = `⚠️ Inventory Alert: ${a.out_of_stock_products || 0} out-of-stock and ${a.low_stock_products || 0} low-stock product(s) in ${currentShop.name}.`;
                    lowAlert.style.display = 'flex';
                } else {
                    lowAlert.style.display = 'none';
                }
            }
        }

        // Coupons Management
        async function fetchCoupons() {
            if (!currentShop) return;
            const res = await fetch(`/api/coupons?shop_id=${encodeURIComponent(currentShop.id)}`);
            if (!res.ok) return;
            const data = await res.json();
            const tbody = document.querySelector('#coupons-table tbody');
            tbody.innerHTML = '';
            const coupons = data.coupons || [];
            if (coupons.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#64748b;">No coupons created yet.</td></tr>';
                return;
            }
            coupons.forEach(c => {
                const discLabel = c.type === 'fixed' ? `৳${Number(c.value).toFixed(2)} OFF` : `${c.value}% OFF`;
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong style="font-family:monospace;color:var(--brand);">${c.code}</strong></td>
                    <td><span class="pill pill-purple">${discLabel}</span></td>
                    <td>৳${Number(c.min_order || 0).toFixed(2)}</td>
                    <td><span class="pill pill-green">Active</span></td>
                    <td><button type="button" class="btn-danger del-coupon-btn" data-id="${c.id}">Delete</button></td>
                `;
                tbody.appendChild(tr);
            });
            document.querySelectorAll('.del-coupon-btn').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const cid = btn.getAttribute('data-id');
                    const res = await fetch(`/api/coupons/${cid}`, { method: 'DELETE' });
                    if (res.ok) {
                        showToast('Coupon deleted');
                        fetchCoupons();
                    }
                });
            });
        }

        document.getElementById('add-coupon-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!checkShop()) return;
            const payload = {
                shop_id: currentShop.id,
                code: document.getElementById('coupon-code').value.trim().toUpperCase(),
                type: document.getElementById('coupon-type').value,
                value: parseFloat(document.getElementById('coupon-value').value),
                min_order: parseFloat(document.getElementById('coupon-min-order').value || '0')
            };
            const res = await fetch('/api/coupons', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.ok) {
                showToast(`Coupon ${payload.code} created!`);
                couponModal.classList.remove('active');
                e.target.reset();
                fetchCoupons();
            } else {
                showToast(data.error || 'Could not create coupon');
            }
        });

        // Subscribers Management
        async function fetchSubscribers() {
            if (!currentShop) return;
            const res = await fetch(`/api/subscribers?shop_id=${encodeURIComponent(currentShop.id)}`);
            if (!res.ok) return;
            const data = await res.json();
            const tbody = document.querySelector('#subscribers-table tbody');
            tbody.innerHTML = '';
            const subs = data.subscribers || [];
            if (subs.length === 0) {
                tbody.innerHTML = '<tr><td colspan="2" style="text-align:center;color:#64748b;">No newsletter subscribers yet.</td></tr>';
                return;
            }
            subs.forEach(s => {
                tbody.innerHTML += `<tr><td><strong>${s.email}</strong></td><td>${s.created_at || ''}</td></tr>`;
            });
        }

        // Orders Management
        document.querySelectorAll('.filter-pill').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.filter-pill').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                orderStatusFilter = btn.getAttribute('data-status');
                renderOrdersTable();
            });
        });

        async function fetchOrders() {
            if (!currentShop) return;
            const exportBtn = document.getElementById('export-orders-btn');
            if (exportBtn) exportBtn.href = `/api/export/orders?shop_id=${encodeURIComponent(currentShop.id)}`;
            const res = await fetch(`/api/orders?shop_id=${encodeURIComponent(currentShop.id)}`);
            if (!res.ok) return;
            const data = await res.json();
            currentOrders = data.orders || [];
            renderOrdersTable();
        }

        function renderOrdersTable() {
            const tbody = document.querySelector('#orders-table tbody');
            tbody.innerHTML = '';
            const filtered = orderStatusFilter === 'All'
                ? currentOrders
                : currentOrders.filter(o => o.status === orderStatusFilter);

            if (filtered.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#64748b;">No orders found for this filter.</td></tr>';
                return;
            }
            const statuses = ['Pending', 'Confirmed', 'Shipped', 'Delivered', 'Cancelled'];
            filtered.forEach(o => {
                const itemsText = (o.items || []).map(i => `${i.name}${i.variant ? ' (' + i.variant + ')' : ''} × ${i.quantity}`).join('<br>');
                const opts = statuses.map(st => `<option value="${st}" ${o.status === st ? 'selected' : ''}>${st}</option>`).join('');
                const couponLine = Number(o.coupon_discount || 0) > 0 ? `<small style="color:#16a34a;">Coupon (${o.coupon_code}): -৳${Number(o.coupon_discount).toFixed(2)}</small><br>` : '';
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong style="font-family:monospace;">${o.order_number}</strong><br><small style="color:#64748b;">${o.created_at || ''}</small></td>
                    <td><strong>${o.customer_name}</strong><br><small>${o.customer_phone}</small><br><small style="color:#64748b;">${o.customer_address}</small></td>
                    <td>${itemsText}</td>
                    <td>
                        <small>Sub: ৳${Number(o.subtotal || 0).toFixed(2)}</small><br>
                        ${couponLine}
                        <small>Ship: ৳${Number(o.shipping || 0).toFixed(2)}</small><br>
                        <strong>Total: ৳${Number(o.grand_total || 0).toFixed(2)}</strong>
                    </td>
                    <td>
                        <select class="form-control order-status-select" data-id="${o.id}" style="padding:6px 8px;min-width:120px;">${opts}</select>
                    </td>
                    <td>
                        <button type="button" class="btn-outline open-invoice-inapp" data-oid="${o.id}" data-ono="${o.order_number}">🧾 Invoice</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });

            document.querySelectorAll('.open-invoice-inapp').forEach(btn => {
                btn.addEventListener('click', () => {
                    const oid = btn.getAttribute('data-oid');
                    const ono = btn.getAttribute('data-ono');
                    openInAppPreview(`/invoice/${oid}?embed=1`, `🧾 Official Invoice — ${ono}`, 'invoice');
                });
            });

            document.querySelectorAll('.order-status-select').forEach(sel => {
                sel.addEventListener('change', async (e) => {
                    const oid = e.target.getAttribute('data-id');
                    const newStatus = e.target.value;
                    const res = await fetch(`/api/orders/${oid}/status`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ status: newStatus })
                    });
                    if (res.ok) {
                        showToast(`Order status updated to ${newStatus}`);
                        fetchOrders();
                        fetchAnalytics();
                    } else {
                        showToast('Failed to update order status');
                    }
                });
            });
        }

        // Create Shop
        document.getElementById('create-shop-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                name: document.getElementById('shop-name').value.trim(),
                subdomain: document.getElementById('shop-subdomain').value.trim().toLowerCase(),
                email: document.getElementById('shop-email').value.trim(),
                theme: document.getElementById('shop-theme').value
            };
            const res = await fetch('/api/shops', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (res.ok) {
                showToast('Shop created successfully!');
                shopModal.classList.remove('active');
                e.target.reset();
                fetchShops(data.shop ? data.shop.id : null);
            } else {
                showToast(data.error || 'Error creating shop');
            }
        });

        // Multi-Theme Selector & Settings Customizer
        const availableThemes = [
            { id: 'stolen', name: 'Stolen Streetwear', desc: 'Bold brand-colored navbar, high-impact cards & vibrant outlet section.', bg: 'linear-gradient(135deg,#ffe000,#f59e0b)', color: '#111' },
            { id: 'minimal', name: 'Minimalist White', desc: 'Clean editorial layout with crisp white surfaces and refined borders.', bg: 'linear-gradient(135deg,#ffffff,#e2e8f0)', color: '#0f172a' },
            { id: 'dark', name: 'Dark Tech Studio', desc: 'Sleek obsidian dark mode with high-contrast product cards.', bg: 'linear-gradient(135deg,#0f172a,#1e293b)', color: '#38bdf8' }
        ];

        const settingConfigs = [
            { id: 'header', title: 'Header & Banner', desc: 'Configure hero banner image, headline, and subtitle.', icon: '🖼️', fields: [
                { key: 'banner_url', label: 'Banner Image URL', type: 'text' },
                { key: 'hero_title', label: 'Hero Title', type: 'text' },
                { key: 'hero_subtitle', label: 'Hero Subtitle', type: 'text' }
            ]},
            { id: 'home', title: 'Brand Colors', desc: 'Set your storefront primary brand & accent color.', icon: '🎨', fields: [
                { key: 'primary_color', label: 'Primary Brand Color', type: 'color' }
            ]},
            { id: 'footer', title: 'Footer', desc: 'Customize storefront footer copyright & tagline.', icon: '📝', fields: [
                { key: 'footer_text', label: 'Footer Text', type: 'text' }
            ]},
            { id: 'category', title: 'Category Collection', desc: 'Manage storefront category cards and thumbnails.', icon: '🗂️', fields: [
                { key: 'categories', label: 'Categories', type: 'category_builder' }
            ]},
            { id: 'contact', title: 'Contact Us & Outlets', desc: 'Manage physical outlet locations & map directions.', icon: '📍', fields: [
                { key: 'outlets', label: 'Outlets', type: 'outlets_builder' }
            ]}
        ];

        function renderThemeWorkspace() {
            if (!currentShop) return;
            const themesGrid = document.getElementById('themes-grid');
            themesGrid.innerHTML = availableThemes.map(t => {
                const isActive = (currentShop.theme || 'stolen') === t.id;
                return `
                    <div class="theme-card ${isActive ? 'active-theme' : ''}">
                        <div class="theme-swatch" style="background:${t.bg};color:${t.color};">${t.name}</div>
                        <h4>${t.name} ${isActive ? '<span class="pill pill-purple">Active</span>' : ''}</h4>
                        <p>${t.desc}</p>
                        <button type="button" class="${isActive ? 'btn-outline' : 'btn-primary'} apply-theme-btn" data-theme="${t.id}" style="width:100%;">
                            ${isActive ? 'Currently Active' : 'Apply Theme'}
                        </button>
                    </div>
                `;
            }).join('');

            document.querySelectorAll('.apply-theme-btn').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const themeId = btn.getAttribute('data-theme');
                    const res = await fetch(`/api/shops/${currentShop.id}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ theme: themeId })
                    });
                    if (res.ok) {
                        currentShop.theme = themeId;
                        showToast(`Theme switched to ${themeId}`);
                        renderThemeWorkspace();
                        renderShopsTable();
                    }
                });
            });

            const grid = document.getElementById('settings-grid');
            grid.innerHTML = '';
            settingConfigs.forEach(conf => {
                const card = document.createElement('div');
                card.className = 'setting-card';
                card.innerHTML = `
                    <div class="setting-header">
                        <div class="setting-title">${conf.title}</div>
                        <div class="setting-desc">${conf.desc}</div>
                    </div>
                    <div class="setting-action">
                        <div class="setting-icon">${conf.icon}</div>
                        <button type="button" class="btn-dark change-setting-btn" data-id="${conf.id}">Edit Setting</button>
                    </div>
                `;
                grid.appendChild(card);
            });

            document.querySelectorAll('.change-setting-btn').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const conf = settingConfigs.find(c => c.id === e.target.getAttribute('data-id'));
                    openSettingModal(conf);
                });
            });
        }

        function openSettingModal(conf) {
            currentEditSetting = conf;
            document.getElementById('setting-modal-title').textContent = conf.title;
            const container = document.getElementById('setting-dynamic-fields');
            container.innerHTML = '';
            const settings = currentShop.settings || {};

            conf.fields.forEach(f => {
                const div = document.createElement('div');
                div.className = 'form-group';
                div.innerHTML = `<label>${f.label}</label>`;
                let val = settings[f.key] || '';

                if (f.type === 'category_builder') {
                    let catList = Array.isArray(val) ? val : [];
                    let builderHtml = '<div id="categories-container">';
                    catList.forEach(c => {
                        builderHtml += `
                            <div class="category-item" style="border:1px solid #e2e8f0;padding:10px;margin-bottom:10px;border-radius:8px;background:#f8fafc;position:relative;">
                                <span class="remove-category" style="position:absolute;top:5px;right:10px;cursor:pointer;color:#ef4444;font-weight:bold;">&times;</span>
                                <input type="text" class="form-control cat-name" value="${getCategoryName(c)}" placeholder="Category Name" style="margin-bottom:6px;">
                                <input type="text" class="form-control cat-image" value="${getCategoryImage(c)}" placeholder="Image URL">
                            </div>
                        `;
                    });
                    builderHtml += '</div><button type="button" class="btn-dark" id="add-category-item-btn" style="width:100%;">+ Add Category</button>';
                    div.innerHTML += builderHtml;
                } else if (f.type === 'outlets_builder') {
                    let outletsList = Array.isArray(val) ? val : [];
                    let builderHtml = '<div id="outlets-container">';
                    outletsList.forEach(o => {
                        builderHtml += `
                            <div class="outlet-item" style="border:1px solid #e2e8f0;padding:10px;margin-bottom:10px;border-radius:8px;background:#f8fafc;position:relative;">
                                <span class="remove-outlet" style="position:absolute;top:5px;right:10px;cursor:pointer;color:#ef4444;font-weight:bold;">&times;</span>
                                <input type="text" class="form-control out-name" value="${o.name || ''}" placeholder="Outlet Name" style="margin-bottom:6px;">
                                <input type="text" class="form-control out-address" value="${o.address || ''}" placeholder="Address" style="margin-bottom:6px;">
                                <input type="text" class="form-control out-phone" value="${o.phone || ''}" placeholder="Phone">
                            </div>
                        `;
                    });
                    builderHtml += '</div><button type="button" class="btn-dark" id="add-outlet-btn" style="width:100%;">+ Add Outlet</button>';
                    div.innerHTML += builderHtml;
                } else if (f.type === 'color') {
                    div.innerHTML += `<input type="color" id="field-${f.key}" value="${val || '#ffe000'}" style="width:100%;height:42px;border:1px solid #cbd5e1;border-radius:8px;">`;
                } else {
                    div.innerHTML += `<input type="text" id="field-${f.key}" class="form-control" value="${val}">`;
                }
                container.appendChild(div);
            });

            settingModal.classList.add('active');

            const addOutBtn = document.getElementById('add-outlet-btn');
            if (addOutBtn) {
                addOutBtn.addEventListener('click', () => {
                    const outContainer = document.getElementById('outlets-container');
                    const item = document.createElement('div');
                    item.className = 'outlet-item';
                    item.style = 'border:1px solid #e2e8f0;padding:10px;margin-bottom:10px;border-radius:8px;background:#f8fafc;position:relative;';
                    item.innerHTML = `
                        <span class="remove-outlet" style="position:absolute;top:5px;right:10px;cursor:pointer;color:#ef4444;font-weight:bold;">&times;</span>
                        <input type="text" class="form-control out-name" placeholder="Outlet Name" style="margin-bottom:6px;">
                        <input type="text" class="form-control out-address" placeholder="Address" style="margin-bottom:6px;">
                        <input type="text" class="form-control out-phone" placeholder="Phone">
                    `;
                    outContainer.appendChild(item);
                    attachRemoveItemEvents('.remove-outlet');
                });
                attachRemoveItemEvents('.remove-outlet');
            }

            const addCatBtn = document.getElementById('add-category-item-btn');
            if (addCatBtn) {
                addCatBtn.addEventListener('click', () => {
                    const catContainer = document.getElementById('categories-container');
                    const item = document.createElement('div');
                    item.className = 'category-item';
                    item.style = 'border:1px solid #e2e8f0;padding:10px;margin-bottom:10px;border-radius:8px;background:#f8fafc;position:relative;';
                    item.innerHTML = `
                        <span class="remove-category" style="position:absolute;top:5px;right:10px;cursor:pointer;color:#ef4444;font-weight:bold;">&times;</span>
                        <input type="text" class="form-control cat-name" placeholder="Category Name" style="margin-bottom:6px;">
                        <input type="text" class="form-control cat-image" placeholder="Image URL">
                    `;
                    catContainer.appendChild(item);
                    attachRemoveItemEvents('.remove-category');
                });
                attachRemoveItemEvents('.remove-category');
            }
        }

        function attachRemoveItemEvents(selector) {
            document.querySelectorAll(selector).forEach(btn => {
                btn.onclick = function() { this.parentElement.remove(); };
            });
        }

        document.getElementById('edit-setting-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!currentShop || !currentEditSetting) return;
            let newSettings = { ...(currentShop.settings || {}) };

            currentEditSetting.fields.forEach(f => {
                if (f.type === 'outlets_builder') {
                    let outlets = [];
                    document.querySelectorAll('.outlet-item').forEach(el => {
                        const name = el.querySelector('.out-name').value.trim();
                        if (name) {
                            outlets.push({
                                name,
                                address: el.querySelector('.out-address').value.trim(),
                                phone: el.querySelector('.out-phone').value.trim()
                            });
                        }
                    });
                    newSettings[f.key] = outlets;
                } else if (f.type === 'category_builder') {
                    let categories = [];
                    document.querySelectorAll('.category-item').forEach(el => {
                        const name = el.querySelector('.cat-name').value.trim();
                        const img = el.querySelector('.cat-image').value.trim();
                        if (name) {
                            categories.push({ name, image: img, image_url: img });
                        }
                    });
                    newSettings[f.key] = categories;
                } else {
                    newSettings[f.key] = document.getElementById(`field-${f.key}`).value;
                }
            });

            const res = await fetch(`/api/shops/${currentShop.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ settings: newSettings })
            });
            if (res.ok) {
                currentShop.settings = newSettings;
                showToast('Theme settings saved!');
                settingModal.classList.remove('active');
                fetchShops(currentShop.id);
            } else {
                showToast('Error updating settings');
            }
        });

        // Store Settings View (including Custom Shipping Rules)
        function populateStoreSettingsForm() {
            if (!currentShop) return;
            const st = currentShop.settings || {};
            document.getElementById('set-shop-name').value = currentShop.name || '';
            document.getElementById('set-shop-subdomain').value = currentShop.subdomain || '';
            document.getElementById('set-shop-email').value = currentShop.email || '';
            document.getElementById('set-shop-status').value = currentShop.status || 'active';
            document.getElementById('set-shipping-fee').value = (st.shipping_fee !== undefined && st.shipping_fee !== null) ? st.shipping_fee : 60;
            document.getElementById('set-free-ship').value = (st.free_shipping_threshold !== undefined && st.free_shipping_threshold !== null) ? st.free_shipping_threshold : 1500;
        }

        document.getElementById('store-settings-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!checkShop()) return;
            const newSettings = {
                ...(currentShop.settings || {}),
                shipping_fee: Math.max(0, parseFloat(document.getElementById('set-shipping-fee').value || '60')),
                free_shipping_threshold: Math.max(0, parseFloat(document.getElementById('set-free-ship').value || '1500'))
            };
            const payload = {
                name: document.getElementById('set-shop-name').value.trim(),
                subdomain: document.getElementById('set-shop-subdomain').value.trim().toLowerCase(),
                email: document.getElementById('set-shop-email').value.trim(),
                status: document.getElementById('set-shop-status').value,
                settings: newSettings
            };
            const res = await fetch(`/api/shops/${currentShop.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                showToast('Store settings updated!');
                fetchShops(currentShop.id);
            } else {
                showToast('Error updating store settings');
            }
        });

        // Brand, Label, Category CRUD (fixed pluralization & object handling!)
        const keyMap = { brand: 'brands', label: 'labels', category: 'categories' };

        function renderSettingsList(type) {
            if (!currentShop) return;
            const settingsKey = keyMap[type];
            const list = (currentShop.settings && currentShop.settings[settingsKey]) || [];
            const tbody = document.querySelector(`#${settingsKey}-table tbody`);
            tbody.innerHTML = '';
            if (list.length === 0) {
                tbody.innerHTML = `<tr><td colspan="3" style="color:#64748b;">No ${settingsKey} found.</td></tr>`;
                return;
            }
            list.forEach((item, idx) => {
                const label = type === 'category' ? getCategoryName(item) : String(item);
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${label}</strong></td>
                    <td><span class="pill pill-green">Active</span></td>
                    <td><button type="button" class="btn-danger del-setting-item" data-type="${type}" data-idx="${idx}">Delete</button></td>
                `;
                tbody.appendChild(tr);
            });
            document.querySelectorAll('.del-setting-item').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const t = btn.getAttribute('data-type');
                    const idx = parseInt(btn.getAttribute('data-idx'), 10);
                    const sKey = keyMap[t];
                    let newSettings = { ...(currentShop.settings || {}) };
                    let arr = [...(newSettings[sKey] || [])];
                    arr.splice(idx, 1);
                    newSettings[sKey] = arr;
                    const res = await fetch(`/api/shops/${currentShop.id}`, {
                        method: 'PUT',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ settings: newSettings })
                    });
                    if (res.ok) {
                        currentShop.settings = newSettings;
                        showToast(`${t} removed`);
                        renderSettingsList(t);
                    }
                });
            });
        }

        async function saveSettingItem(type, val, imgUrl = '') {
            if (!checkShop()) return false;
            const settingsKey = keyMap[type];
            let newSettings = { ...(currentShop.settings || {}) };
            let list = [...(newSettings[settingsKey] || [])];
            if (type === 'category') {
                list.push({
                    name: val,
                    image: imgUrl || 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop',
                    image_url: imgUrl || 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop'
                });
            } else {
                list.push(val);
            }
            newSettings[settingsKey] = list;
            const res = await fetch(`/api/shops/${currentShop.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ settings: newSettings })
            });
            if (res.ok) {
                currentShop.settings = newSettings;
                showToast(`${type} added!`);
                renderSettingsList(type);
                return true;
            }
            showToast(`Error adding ${type}`);
            return false;
        }

        document.getElementById('add-brand-btn').addEventListener('click', () => { if (checkShop()) brandModal.classList.add('active'); });
        document.getElementById('add-label-btn').addEventListener('click', () => { if (checkShop()) labelModal.classList.add('active'); });
        document.getElementById('add-category-btn').addEventListener('click', () => { if (checkShop()) categoryModal.classList.add('active'); });

        document.getElementById('add-brand-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (await saveSettingItem('brand', document.getElementById('brand-name').value.trim())) {
                brandModal.classList.remove('active');
                e.target.reset();
            }
        });
        document.getElementById('add-label-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (await saveSettingItem('label', document.getElementById('label-name').value.trim())) {
                labelModal.classList.remove('active');
                e.target.reset();
            }
        });
        document.getElementById('add-category-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const cName = document.getElementById('category-name').value.trim();
            const cImg = document.getElementById('category-image-url').value.trim();
            if (await saveSettingItem('category', cName, cImg)) {
                categoryModal.classList.remove('active');
                e.target.reset();
            }
        });

        // Products CRUD + Stock
        function populateProductDropdowns() {
            const brandSel = document.getElementById('prod-brand');
            const catSel = document.getElementById('prod-category');
            brandSel.innerHTML = '<option value="">None</option>';
            catSel.innerHTML = '<option value="">None</option>';
            ((currentShop.settings && currentShop.settings.brands) || []).forEach(b => {
                brandSel.innerHTML += `<option value="${b}">${b}</option>`;
            });
            ((currentShop.settings && currentShop.settings.categories) || []).forEach(c => {
                const name = getCategoryName(c);
                if (name) catSel.innerHTML += `<option value="${name}">${name}</option>`;
            });
        }

        document.getElementById('add-product-btn').addEventListener('click', () => {
            if (!checkShop()) return;
            editingProductId = null;
            editingProductExistingImage = '';
            document.querySelector('#product-modal h2').textContent = 'Add New Product';
            document.querySelector('#add-product-form button[type="submit"]').textContent = 'Add Product';
            document.getElementById('add-product-form').reset();
            document.getElementById('prod-stock').value = '10';
            populateProductDropdowns();
            productModal.classList.add('active');
        });

        document.getElementById('add-product-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            if (!checkShop()) return;
            const submitBtn = e.target.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.textContent = 'Saving...';

            let imageUrl = document.getElementById('prod-image-url').value.trim();
            const fileInput = document.getElementById('prod-image-file');

            if (fileInput.files && fileInput.files[0]) {
                const reader = new FileReader();
                reader.readAsDataURL(fileInput.files[0]);
                reader.onload = async () => {
                    await submitProduct(reader.result);
                    submitBtn.disabled = false;
                    submitBtn.textContent = editingProductId ? 'Update Product' : 'Add Product';
                };
                reader.onerror = () => {
                    showToast('Error reading image file');
                    submitBtn.disabled = false;
                    submitBtn.textContent = editingProductId ? 'Update Product' : 'Add Product';
                };
            } else {
                const finalImage = imageUrl || editingProductExistingImage || 'https://images.unsplash.com/photo-1556821840-3a63f95609a7?q=80&w=600&auto=format&fit=crop';
                await submitProduct(finalImage);
                submitBtn.disabled = false;
                submitBtn.textContent = editingProductId ? 'Update Product' : 'Add Product';
            }
        });

        async function submitProduct(imageUrl) {
            const regPrice = parseFloat(document.getElementById('prod-reg-price').value);
            const salePriceVal = document.getElementById('prod-sale-price').value;
            const salePrice = salePriceVal !== '' ? parseFloat(salePriceVal) : null;
            const stockVal = parseInt(document.getElementById('prod-stock').value || '0', 10);

            if (salePrice !== null && salePrice > regPrice) {
                showToast('Sale price cannot be greater than regular price.');
                return;
            }

            const rawVariants = (document.getElementById('prod-variants').value || '').trim();
            const variantsList = rawVariants ? rawVariants.split(',').map(v => v.trim()).filter(Boolean) : [];

            const payload = {
                shop_id: currentShop.id,
                name: document.getElementById('prod-name').value.trim(),
                price: (salePrice !== null && !isNaN(salePrice)) ? salePrice : regPrice,
                old_price: (salePrice !== null && !isNaN(salePrice)) ? regPrice : null,
                brand: document.getElementById('prod-brand').value,
                category: document.getElementById('prod-category').value,
                badge: document.getElementById('prod-badge').value.trim(),
                stock: isNaN(stockVal) ? 0 : Math.max(0, stockVal),
                variants: variantsList,
                image_url: imageUrl,
                description: document.getElementById('prod-desc').value.trim()
            };

            const method = editingProductId ? 'PUT' : 'POST';
            const url = editingProductId ? `/api/products/${editingProductId}` : '/api/products';
            const res = await fetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                showToast(editingProductId ? 'Product updated!' : 'Product added!');
                productModal.classList.remove('active');
                document.getElementById('add-product-form').reset();
                editingProductId = null;
                editingProductExistingImage = '';
                fetchProducts();
                fetchAnalytics();
            } else {
                showToast('Error saving product');
            }
        }

        async function fetchProducts() {
            if (!currentShop) return;
            const exportProdBtn = document.getElementById('export-products-btn');
            if (exportProdBtn) exportProdBtn.href = `/api/export/products?shop_id=${encodeURIComponent(currentShop.id)}`;
            const res = await fetch(`/api/products?shop_id=${encodeURIComponent(currentShop.id)}`);
            if (!res.ok) return;
            const data = await res.json();
            const tbody = document.querySelector('#products-table tbody');
            tbody.innerHTML = '';
            const products = data.products || [];
            if (products.length === 0) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#64748b;">No products in this shop yet.</td></tr>';
                return;
            }
            products.forEach(p => {
                const brandCatStr = [p.brand, p.category].filter(Boolean).join(' | ');
                const brandCatHtml = brandCatStr ? `<br><small style="color:var(--brand);">${brandCatStr}</small>` : '';
                const varHtml = (p.variants && p.variants.length) ? `<br><small style="color:#0ea5e9;">Sizes/Variants: ${p.variants.join(', ')}</small>` : '';
                const stock = (p.stock !== undefined && p.stock !== null) ? parseInt(p.stock, 10) : 10;
                const stockPill = stock <= 0
                    ? '<span class="pill pill-red">Out of Stock</span>'
                    : stock <= 5
                        ? `<span class="pill pill-amber">Low (${stock})</span>`
                        : `<span class="pill pill-green">${stock} in stock</span>`;

                const priceHtml = p.old_price
                    ? `<span style="text-decoration:line-through;color:#94a3b8;font-size:12px;">৳${Number(p.old_price).toFixed(2)}</span> <strong style="color:var(--brand);">৳${Number(p.price).toFixed(2)}</strong>`
                    : `<strong>৳${Number(p.price).toFixed(2)}</strong>`;

                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><img src="${p.image_url}" style="width:48px;height:48px;object-fit:cover;border-radius:8px;"></td>
                    <td><strong>${p.name}</strong><br><small style="color:#64748b;">${p.description || ''}</small>${brandCatHtml}${varHtml}</td>
                    <td>${priceHtml}</td>
                    <td>
                        <div class="stock-quick">
                            <button type="button" class="stock-mini-btn quick-stock-btn" data-id="${p.id}" data-delta="-1" title="Decrease stock">−</button>
                            ${stockPill}
                            <button type="button" class="stock-mini-btn quick-stock-btn" data-id="${p.id}" data-delta="1" title="Increase stock">+</button>
                        </div>
                    </td>
                    <td>
                        <button type="button" class="btn-dark edit-prod-btn" data-id="${p.id}">Edit</button>
                        <button type="button" class="btn-danger del-prod-btn" data-id="${p.id}" style="margin-left:4px;">Delete</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });

            document.querySelectorAll('.quick-stock-btn').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const pid = btn.getAttribute('data-id');
                    const delta = parseInt(btn.getAttribute('data-delta'), 10);
                    const res = await fetch(`/api/products/${pid}/stock`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ delta })
                    });
                    if (res.ok) {
                        fetchProducts();
                        fetchAnalytics();
                    }
                });
            });

            document.querySelectorAll('.del-prod-btn').forEach(btn => {
                btn.addEventListener('click', async (e) => {
                    if (!confirm('Are you sure you want to delete this product?')) return;
                    const pid = e.target.getAttribute('data-id');
                    const res = await fetch(`/api/products/${pid}`, { method: 'DELETE' });
                    if (res.ok) {
                        showToast('Product deleted');
                        fetchProducts();
                        fetchAnalytics();
                    }
                });
            });

            document.querySelectorAll('.edit-prod-btn').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const pid = e.target.getAttribute('data-id');
                    const product = products.find(x => x.id === pid);
                    if (product) openEditProductModal(product);
                });
            });
        }

        function openEditProductModal(product) {
            editingProductId = product.id;
            editingProductExistingImage = product.image_url || '';
            populateProductDropdowns();
            document.getElementById('prod-name').value = product.name || '';
            document.getElementById('prod-brand').value = product.brand || '';
            document.getElementById('prod-category').value = product.category || '';
            document.getElementById('prod-badge').value = product.badge || '';
            document.getElementById('prod-stock').value = (product.stock !== undefined && product.stock !== null) ? product.stock : 10;
            document.getElementById('prod-variants').value = Array.isArray(product.variants) ? product.variants.join(', ') : (product.variants || '');

            if (product.old_price) {
                document.getElementById('prod-reg-price').value = product.old_price;
                document.getElementById('prod-sale-price').value = product.price;
            } else {
                document.getElementById('prod-reg-price').value = product.price;
                document.getElementById('prod-sale-price').value = '';
            }
            document.getElementById('prod-image-url').value = (product.image_url || '').startsWith('data:') ? '' : (product.image_url || '');
            document.getElementById('prod-image-file').value = '';
            document.getElementById('prod-desc').value = product.description || '';

            document.querySelector('#product-modal h2').textContent = 'Edit Product';
            document.querySelector('#add-product-form button[type="submit"]').textContent = 'Update Product';
            productModal.classList.add('active');
        }

        // Mobile Drawer, Android Bottom Nav & Native Back/Print Bridge
        const mobSidebar = document.querySelector('.sidebar');
        const mobBackdrop = document.getElementById('mob-sidebar-backdrop');
        const mobMenuBtn = document.getElementById('mob-menu-btn');
        const closeMobSidebar = () => {
            if (mobSidebar) mobSidebar.classList.remove('mob-open');
            if (mobBackdrop) mobBackdrop.classList.remove('active');
        };
        const toggleMobSidebar = () => {
            if (!mobSidebar || !mobBackdrop) return;
            const open = mobSidebar.classList.toggle('mob-open');
            mobBackdrop.classList.toggle('active', open);
        };
        if (mobMenuBtn) mobMenuBtn.addEventListener('click', toggleMobSidebar);
        if (mobBackdrop) mobBackdrop.addEventListener('click', closeMobSidebar);
        if (mobSidebar) {
            mobSidebar.querySelectorAll('.nav-item, .sub-menu-item').forEach(a => {
                if (a.id !== 'nav-products-toggle') a.addEventListener('click', closeMobSidebar);
            });
        }

        const setBnavActive = (targetId) => {
            document.querySelectorAll('.mob-bnav-btn').forEach(b => {
                b.classList.toggle('active', b.getAttribute('data-target') === targetId);
            });
        };
        document.querySelectorAll('.mob-bnav-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const target = btn.getAttribute('data-target');
                if (target === 'MENU') {
                    toggleMobSidebar();
                    return;
                }
                closeMobSidebar();
                const el = document.getElementById(target);
                if (el) el.click();
                setBnavActive(target);
            });
        });
        ['nav-dashboard', 'nav-orders', 'nav-product-list', 'nav-theme'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener('click', () => setBnavActive(id));
        });

        const pBtn = document.getElementById('inapp-preview-print');
        if (pBtn && window.AndroidBridge) {
            pBtn.addEventListener('click', (e) => {
                e.stopImmediatePropagation();
                window.AndroidBridge.printPage('ZeroBuildStdio_Invoice');
            }, true);
        }

        window.__handleAndroidBack = () => {
            const prev = document.getElementById('inapp-preview-modal');
            if (prev && prev.classList.contains('active')) {
                prev.classList.remove('active');
                const fr = document.getElementById('inapp-preview-frame');
                if (fr) fr.src = 'about:blank';
                return true;
            }
            const openModal = document.querySelector('.modal.active');
            if (openModal) {
                openModal.classList.remove('active');
                return true;
            }
            if (mobSidebar && mobSidebar.classList.contains('mob-open')) {
                closeMobSidebar();
                return true;
            }
            return false;
        };

        checkAuthSession();
    });
    """

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
        <title>ZeroBuildStdio — SaaS Dashboard</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>{css}</style>
    </head>
    <body>
        <!-- SaaS Authentication Gate -->
        <div class="auth-gate" id="auth-gate">
            <div class="auth-card">
                <div class="auth-logo" id="ui-login-heading">⚡ ZeroBuildStdio SaaS</div>
                <div class="auth-sub" id="ui-login-tagline">Sign in as a User to build & unlock features, or sign in as Admin for full access.</div>
                <div class="auth-tabs">
                    <button type="button" class="auth-tab active" data-auth-tab="login">User Login</button>
                    <button type="button" class="auth-tab" data-auth-tab="register">User Register</button>
                    <button type="button" class="auth-tab" data-auth-tab="admin">👑 Admin</button>
                </div>
                <div class="auth-error" id="auth-error-box"></div>

                <form id="form-user-login">
                    <div class="form-group"><label>User Email</label><input type="email" id="login-email" class="form-control" required placeholder="you@example.com"></div>
                    <div class="form-group"><label>Password</label><input type="password" id="login-password" class="form-control" required placeholder="Enter your password"></div>
                    <button type="submit" class="btn-primary" style="width:100%;padding:11px;">Login as User</button>
                </form>

                <form id="form-user-register" style="display:none;">
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                        <div class="form-group"><label>Full Name</label><input type="text" id="reg-name" class="form-control" required placeholder="Shirajul Islam"></div>
                        <div class="form-group"><label>Email Address</label><input type="email" id="reg-email" class="form-control" required placeholder="you@example.com"></div>
                    </div>
                    <div class="form-group"><label>Password</label><input type="password" id="reg-password" class="form-control" required minlength="4" placeholder="At least 4 characters"></div>
                    <div style="border-top:1px dashed #e2e8f0;margin:12px 0 10px;padding-top:10px;">
                        <div style="font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.4px;color:var(--brand);margin-bottom:8px;">⚡ Auto-Build Your Store &amp; App (No Code)</div>
                        <div class="form-group"><label>Your Shop Name</label><input type="text" id="reg-shop-name" class="form-control" required placeholder="e.g. Dhaka Fashion Hub"></div>
                        <div class="form-group">
                            <label>Store Link (Auto-generated)</label>
                            <div class="input-prefix-wrap"><span>/s/</span><input type="text" id="reg-shop-subdomain" class="form-control" required placeholder="dhaka-fashion-hub"></div>
                        </div>
                        <div style="display:grid;grid-template-columns:1.5fr 1fr;gap:10px;">
                            <div class="form-group">
                                <label>Store Theme</label>
                                <select id="reg-shop-theme" class="form-control">
                                    <option value="stolen">Stolen Streetwear</option>
                                    <option value="minimal">Minimalist White</option>
                                    <option value="dark">Dark Tech Studio</option>
                                </select>
                            </div>
                            <div class="form-group">
                                <label>Brand Color</label>
                                <input type="color" id="reg-shop-color" value="#ffe000" style="width:100%;height:39px;border:1px solid #cbd5e1;border-radius:9px;padding:2px;">
                            </div>
                        </div>
                    </div>
                    <button type="submit" class="btn-primary" style="width:100%;padding:11px;">Create Account &amp; Auto-Build App</button>
                </form>

                <form id="form-admin-login" style="display:none;">
                    <div class="form-group"><label>Admin Email</label><input type="email" id="admin-email" class="form-control" value="admin@zerobuild.com" required></div>
                    <div class="form-group"><label>Admin Password</label><input type="password" id="admin-password" class="form-control" required placeholder="Enter hardcoded admin password"></div>
                    <button type="submit" class="btn-dark" style="width:100%;padding:11px;font-size:13px;">👑 Login as Admin (All Features)</button>
                </form>
            </div>
        </div>

        <div class="app-container" id="app-shell" style="display:none;">
            <aside class="sidebar">
                <div class="brand-bar" id="ui-brand-name">⚡ ZeroBuildStdio</div>
                <div class="search-box">
                    <input type="text" id="sidebar-search" placeholder="🔍 Search menu...">
                </div>
                <nav class="nav-menu">
                    <div class="nav-section-label">Overview</div>
                    <a href="#" class="nav-item active" id="nav-dashboard">
                        <div class="nav-item-content"><span>🏠</span> Dashboard</div>
                    </a>
                    <a href="#" class="nav-item" id="nav-feature-store">
                        <div class="nav-item-content"><span>💎</span> Feature Store</div>
                    </a>
                    <a href="#" class="nav-item" id="nav-platform-editor" style="display:none;">
                        <div class="nav-item-content"><span>🎛️</span> Platform Editor</div>
                    </a>

                    <div class="nav-section-label">Commerce</div>
                    <a href="#" class="nav-item" id="nav-orders">
                        <div class="nav-item-content"><span>📦</span> Orders</div>
                    </a>
                    <div class="nav-dropdown">
                        <a href="#" class="nav-item" id="nav-products-toggle">
                            <div class="nav-item-content"><span>🛍️</span> Products</div>
                            <span style="font-size:10px;">▼</span>
                        </a>
                        <div class="sub-menu active" id="products-sub-menu">
                            <a href="#" class="sub-menu-item" id="nav-product-list">
                                <div class="sub-menu-circle"></div> Product Catalog
                            </a>
                            <a href="#" class="sub-menu-item" id="nav-category">
                                <div class="sub-menu-circle"></div> Category
                            </a>
                            <a href="#" class="sub-menu-item" id="nav-brand">
                                <div class="sub-menu-circle"></div> Brand
                            </a>
                            <a href="#" class="sub-menu-item" id="nav-label">
                                <div class="sub-menu-circle"></div> Label
                            </a>
                        </div>
                    </div>

                    <div class="nav-section-label">Marketing</div>
                    <a href="#" class="nav-item" id="nav-coupons">
                        <div class="nav-item-content"><span>🎟️</span> Coupons</div>
                        <span class="lock-badge" id="lock-coupons"></span>
                    </a>
                    <a href="#" class="nav-item" id="nav-subscribers">
                        <div class="nav-item-content"><span>📧</span> Subscribers</div>
                        <span class="lock-badge" id="lock-subscribers"></span>
                    </a>

                    <div class="nav-section-label">Storefront</div>
                    <a href="#" class="nav-item" id="nav-theme">
                        <div class="nav-item-content"><span>🎨</span> Theme Customize</div>
                        <span class="lock-badge" id="lock-theme"></span>
                    </a>
                    <a href="#" class="nav-item" id="nav-store-setting">
                        <div class="nav-item-content"><span>⚙️</span> Store Setting</div>
                    </a>
                </nav>
            </aside>

            <main class="main-content">
                <div class="announcement-bar" id="ui-announcement-bar"></div>
                <header class="top-header">
                    <button type="button" id="mob-menu-btn" class="mob-menu-btn" aria-label="Menu">☰</button>
                    <div class="shop-switcher">
                        <label for="active-shop-selector"><span class="status-dot"></span> Active Shop</label>
                        <select id="active-shop-selector"></select>
                    </div>
                    <div class="header-actions">
                        <button type="button" id="header-visit-store" class="btn-outline" style="display:none;">🛍️ Preview Storefront</button>
                        <div id="user-role-badge"></div>
                        <button type="button" id="open-profile-btn" class="btn-outline" style="display:none;">👤 Profile</button>
                        <button type="button" id="logout-btn" class="btn-outline">Logout</button>
                    </div>
                </header>

                <!-- Dashboard & Analytics View -->
                <div class="content-wrapper" id="view-dashboard">
                    <div class="page-title">
                        <div>
                            <h1 id="ui-dashboard-heading">Dashboard & Analytics</h1>
                            <div class="breadcrumb"><span>Home</span> › Dashboard</div>
                        </div>
                        <button type="button" class="btn-primary" id="add-shop-btn">+ Create New Shop</button>
                    </div>

                    <div class="welcome-hero">
                        <div>
                            <h2>Manage Your Multi-Tenant Commerce Hub</h2>
                            <p>Track revenue, fulfill customer orders, customize storefronts, and scale inventory from one place.</p>
                        </div>
                        <div class="quick-actions-row">
                            <button type="button" class="qa-btn qa-btn-accent" id="hero-preview-mobile-btn">📱 Preview Mobile App</button>
                            <button type="button" class="qa-btn" onclick="document.getElementById('nav-product-list').click()">+ Manage Products</button>
                            <button type="button" class="qa-btn" onclick="document.getElementById('nav-orders').click()">📦 View Orders</button>
                            <button type="button" class="qa-btn" onclick="document.getElementById('nav-theme').click()">🎨 Customize Theme</button>
                        </div>
                    </div>

                    <div class="low-stock-alert" id="low-stock-alert">
                        <span id="low-stock-msg"></span>
                        <button type="button" class="btn-danger" onclick="document.getElementById('nav-product-list').click()">Restock Now →</button>
                    </div>

                    <div class="kpi-grid">
                        <div class="kpi-card">
                            <div class="kpi-top">
                                <div class="kpi-label">Total Revenue</div>
                                <div class="kpi-icon kpi-icon-purple">💰</div>
                            </div>
                            <div class="kpi-value" id="kpi-revenue">৳0.00</div>
                            <div class="kpi-sub" id="kpi-revenue-sub">Delivered: ৳0.00</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-top">
                                <div class="kpi-label">Total Orders</div>
                                <div class="kpi-icon kpi-icon-blue">📦</div>
                            </div>
                            <div class="kpi-value" id="kpi-orders">0</div>
                            <div class="kpi-sub" id="kpi-orders-sub">Pending: 0 • Delivered: 0</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-top">
                                <div class="kpi-label">Catalog Products</div>
                                <div class="kpi-icon kpi-icon-green">🛍️</div>
                            </div>
                            <div class="kpi-value" id="kpi-products">0</div>
                            <div class="kpi-sub" id="kpi-products-sub">In Stock: 0 • Out: 0</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-top">
                                <div class="kpi-label">Inventory Value</div>
                                <div class="kpi-icon kpi-icon-amber">📊</div>
                            </div>
                            <div class="kpi-value" id="kpi-inventory">৳0.00</div>
                            <div class="kpi-sub" id="kpi-inventory-sub">0 units in stock</div>
                        </div>
                    </div>

                    <div class="charts-grid" id="dashboard-charts-section">
                        <div class="chart-card" id="chart-order-status"></div>
                        <div class="chart-card" id="chart-revenue-breakdown"></div>
                    </div>
                    <div class="lock-banner" id="dashboard-charts-lock" style="display:none;margin-bottom:24px;">
                        <h3>📊 SVG Analytics, Invoices & CSV Exports Locked</h3>
                        <p style="font-size:13px;color:#64748b;margin:8px 0 14px;">Unlock visual revenue charts, printable customer invoices, and CSV exports in the Feature Store.</p>
                        <button type="button" class="btn-primary go-feature-store">Unlock in Feature Store →</button>
                    </div>

                    <div class="table-container">
                        <h3 style="margin-bottom:14px;">Your Multi-Tenant Shops</h3>
                        <table id="shops-table">
                            <thead><tr><th>Shop Name</th><th>Theme</th><th>Storefront URL</th><th>Actions</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                </div>

                <!-- SaaS Feature Store & Billing View -->
                <div class="content-wrapper" id="view-feature-store" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1 id="ui-feature-store-heading">SaaS Feature Store & Billing</h1>
                            <div class="breadcrumb"><span>Home</span> > Feature Store</div>
                        </div>
                    </div>
                    <div class="bundle-banner" id="saas-bundle-banner"></div>
                    <div class="feature-store-grid" id="saas-features-grid"></div>

                    <div class="table-container" id="admin-users-section" style="display:none;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                            <h3>👑 Registered SaaS Users</h3>
                            <strong id="admin-saas-revenue" style="color:var(--brand);"></strong>
                        </div>
                        <table id="admin-users-table">
                            <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Unlocked Features</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>

                    <div class="table-container">
                        <h3 style="margin-bottom:14px;">Feature Purchase History & Receipts</h3>
                        <table id="saas-purchases-table">
                            <thead><tr><th>Receipt #</th><th>User</th><th>Feature / Bundle</th><th>Amount & Method</th><th>Status</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                </div>

                <!-- Admin-Only White-Label Platform Editor View -->
                <div class="content-wrapper" id="view-platform-editor" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>🎛️ Platform White-Label Editor (Admin)</h1>
                            <div class="breadcrumb"><span>Home</span> > Platform Editor</div>
                        </div>
                        <button type="button" class="btn-outline" id="reset-platform-config-btn">Reset to Defaults</button>
                    </div>
                    <form id="platform-config-form">
                        <div class="table-container">
                            <h3 style="margin-bottom:14px;">Platform Branding & User-Facing Text</h3>
                            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;">
                                <div class="form-group"><label>Platform Brand Name</label><input type="text" id="cfg-platform-name" class="form-control"></div>
                                <div class="form-group"><label>Login Screen Heading</label><input type="text" id="cfg-login-heading" class="form-control"></div>
                                <div class="form-group"><label>Dashboard Heading</label><input type="text" id="cfg-dashboard-heading" class="form-control"></div>
                                <div class="form-group"><label>Feature Store Heading</label><input type="text" id="cfg-feature-store-heading" class="form-control"></div>
                                <div class="form-group"><label>Store Maintenance Title</label><input type="text" id="cfg-maintenance-title" class="form-control"></div>
                                <div class="form-group"><label>Top Announcement Banner (Optional)</label><input type="text" id="cfg-announcement-banner" class="form-control" placeholder="e.g. Eid Sale: 33% OFF Pro Bundle!"></div>
                            </div>
                            <div class="form-group"><label>Login Screen Tagline</label><input type="text" id="cfg-platform-tagline" class="form-control"></div>
                            <div class="form-group"><label>Store Maintenance Message</label><input type="text" id="cfg-maintenance-message" class="form-control"></div>
                        </div>

                        <div class="table-container">
                            <h3 style="margin-bottom:14px;">Platform Theme Colors (Applied to All Users)</h3>
                            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;">
                                <div class="form-group"><label>Primary Brand Color</label><div class="color-picker-wrap"><input type="color" id="cfg-primary-color"><span class="color-hex-badge" id="hex-primary-color">#7C3AED</span></div></div>
                                <div class="form-group"><label>Accent Color</label><div class="color-picker-wrap"><input type="color" id="cfg-accent-color"><span class="color-hex-badge" id="hex-accent-color">#FFE000</span></div></div>
                                <div class="form-group"><label>Sidebar Background</label><div class="color-picker-wrap"><input type="color" id="cfg-sidebar-bg"><span class="color-hex-badge" id="hex-sidebar-bg">#FFFFFF</span></div></div>
                                <div class="form-group"><label>Page Background</label><div class="color-picker-wrap"><input type="color" id="cfg-page-bg"><span class="color-hex-badge" id="hex-page-bg">#F1F5F9</span></div></div>
                                <div class="form-group"><label>Login Gradient Start</label><div class="color-picker-wrap"><input type="color" id="cfg-auth-start"><span class="color-hex-badge" id="hex-auth-start">#0F172A</span></div></div>
                                <div class="form-group"><label>Login Gradient End</label><div class="color-picker-wrap"><input type="color" id="cfg-auth-end"><span class="color-hex-badge" id="hex-auth-end">#581C87</span></div></div>
                            </div>
                        </div>

                        <div class="table-container">
                            <h3 style="margin-bottom:14px;">Editable SaaS Feature Packs & Bundle Pricing</h3>
                            <div style="display:flex;gap:12px;margin-bottom:10px;">
                                <div class="form-group" style="flex:2;"><label>Pro Bundle Name</label><input type="text" id="cfg-bundle-name" class="form-control"></div>
                                <div class="form-group" style="flex:1;"><label>Pro Bundle Price (৳)</label><input type="number" step="0.01" min="0" id="cfg-bundle-price" class="form-control"></div>
                            </div>
                            <div class="form-group"><label>Pro Bundle Description</label><input type="text" id="cfg-bundle-desc" class="form-control"></div>
                            <div id="cfg-features-editor" style="margin-top:14px;"></div>
                            <button type="submit" class="btn-primary" style="margin-top:12px;padding:11px 24px;">Save Platform Changes</button>
                        </div>
                    </form>
                </div>

                <!-- Orders Management View -->
                <div class="content-wrapper" id="view-orders" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>Order Management</h1>
                            <div class="breadcrumb"><span>Home</span> > Orders</div>
                        </div>
                        <a href="/api/export/orders" id="export-orders-btn" class="btn-outline">↓ Export Orders CSV</a>
                    </div>
                    <div class="status-filter-bar">
                        <button type="button" class="filter-pill active" data-status="All">All</button>
                        <button type="button" class="filter-pill" data-status="Pending">Pending</button>
                        <button type="button" class="filter-pill" data-status="Confirmed">Confirmed</button>
                        <button type="button" class="filter-pill" data-status="Shipped">Shipped</button>
                        <button type="button" class="filter-pill" data-status="Delivered">Delivered</button>
                        <button type="button" class="filter-pill" data-status="Cancelled">Cancelled</button>
                    </div>
                    <div class="table-container">
                        <table id="orders-table">
                            <thead><tr><th>Order #</th><th>Customer</th><th>Items</th><th>Totals (৳)</th><th>Status</th><th>Invoice</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                </div>

                <!-- Coupons View -->
                <div class="content-wrapper" id="view-coupons" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>Coupons & Promo Codes</h1>
                            <div class="breadcrumb"><span>Home</span> > Coupons</div>
                        </div>
                        <button type="button" class="btn-primary" id="add-coupon-btn">+ Create Coupon</button>
                    </div>
                    <div id="coupons-unlocked-body">
                        <div class="table-container">
                            <table id="coupons-table">
                                <thead><tr><th>Code</th><th>Discount</th><th>Min Order (৳)</th><th>Status</th><th>Action</th></tr></thead>
                                <tbody></tbody>
                            </table>
                        </div>
                    </div>
                    <div class="lock-banner" id="coupons-locked-banner" style="display:none;">
                        <h3>🎟️ Coupons & Marketing Locked</h3>
                        <p style="font-size:13px;color:#64748b;margin:8px 0 14px;">Purchase the Coupons & Newsletter Marketing pack to create promo codes and grow subscribers.</p>
                        <button type="button" class="btn-primary go-feature-store">Unlock in Feature Store →</button>
                    </div>
                </div>

                <!-- Subscribers View -->
                <div class="content-wrapper" id="view-subscribers" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>Newsletter Subscribers</h1>
                            <div class="breadcrumb"><span>Home</span> > Subscribers</div>
                        </div>
                    </div>
                    <div id="subscribers-unlocked-body">
                        <div class="table-container">
                            <table id="subscribers-table">
                                <thead><tr><th>Email Address</th><th>Subscribed At</th></tr></thead>
                                <tbody></tbody>
                            </table>
                        </div>
                    </div>
                    <div class="lock-banner" id="subscribers-locked-banner" style="display:none;">
                        <h3>📧 Newsletter Subscribers Locked</h3>
                        <p style="font-size:13px;color:#64748b;margin:8px 0 14px;">Unlock the Coupons & Newsletter Marketing pack in the Feature Store to view and manage subscribers.</p>
                        <button type="button" class="btn-primary go-feature-store">Unlock in Feature Store →</button>
                    </div>
                </div>

                <!-- Theme Customizer View -->
                <div class="content-wrapper" id="view-theme" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>Themes & Customizer</h1>
                            <div class="breadcrumb"><span>Home</span> > Theme Customize</div>
                        </div>
                    </div>
                    <div id="theme-unlocked-body">
                        <div class="themes-grid" id="themes-grid"></div>
                        <h3 style="margin-bottom:14px;">Storefront Section Settings</h3>
                        <div class="settings-grid" id="settings-grid"></div>
                    </div>
                    <div class="lock-banner" id="theme-locked-banner" style="display:none;">
                        <h3>🎨 Multi-Theme & Live Customizer Locked</h3>
                        <p style="font-size:13px;color:#64748b;margin:8px 0 14px;">Unlock Minimalist White, Dark Tech Studio, and full storefront branding customization.</p>
                        <button type="button" class="btn-primary go-feature-store">Unlock in Feature Store →</button>
                    </div>
                </div>

                <!-- Store Settings View -->
                <div class="content-wrapper" id="view-store-setting" style="display:none;">
                    <div class="page-title">
                        <div>
                            <h1>Store Settings</h1>
                            <div class="breadcrumb"><span>Home</span> > Store Setting</div>
                        </div>
                    </div>
                    <div class="table-container" style="max-width:740px;">
                        <form id="store-settings-form">
                            <div class="form-group">
                                <label>Shop Name</label>
                                <input type="text" id="set-shop-name" class="form-control" required>
                            </div>
                            <div class="form-group">
                                <label>Storefront Subdomain URL</label>
                                <div class="input-prefix-wrap">
                                    <span>/s/</span>
                                    <input type="text" id="set-shop-subdomain" class="form-control" required>
                                </div>
                            </div>
                            <div class="form-group">
                                <label>Owner Email</label>
                                <input type="email" id="set-shop-email" class="form-control" required>
                            </div>
                            <div class="form-group">
                                <label>Status</label>
                                <select id="set-shop-status" class="form-control">
                                    <option value="active">Active</option>
                                    <option value="inactive">Inactive</option>
                                </select>
                            </div>
                            <div id="custom-shipping-fields" style="display:flex;gap:12px;">
                                <div class="form-group" style="flex:1;">
                                    <label>Shipping Fee (৳)</label>
                                    <input type="number" step="0.01" min="0" id="set-shipping-fee" class="form-control" value="60">
                                </div>
                                <div class="form-group" style="flex:1;">
                                    <label>Free Shipping Threshold (৳)</label>
                                    <input type="number" step="0.01" min="0" id="set-free-ship" class="form-control" value="1500">
                                </div>
                            </div>
                            <div id="custom-shipping-lock" style="display:none;padding:10px 12px;border-radius:8px;background:#fef3c7;color:#92400e;font-size:12px;margin-bottom:14px;">
                                🔒 Custom Shipping Rules require the <strong>Variants & Custom Shipping Rules</strong> feature pack.
                            </div>
                            <button type="submit" class="btn-primary">Save Store Settings</button>
                        </form>
                    </div>
                </div>

                <!-- Brand View -->
                <div class="content-wrapper" id="view-brand" style="display:none;">
                    <div class="page-title">
                        <div><h1>Brand</h1><div class="breadcrumb"><span>Home</span> > Products > Brand</div></div>
                        <button type="button" class="btn-primary" id="add-brand-btn">+ Add New Brand</button>
                    </div>
                    <div class="table-container">
                        <table id="brands-table"><thead><tr><th>Brand Name</th><th>Status</th><th>Action</th></tr></thead><tbody></tbody></table>
                    </div>
                </div>

                <!-- Label View -->
                <div class="content-wrapper" id="view-label" style="display:none;">
                    <div class="page-title">
                        <div><h1>Label</h1><div class="breadcrumb"><span>Home</span> > Products > Label</div></div>
                        <button type="button" class="btn-primary" id="add-label-btn">+ Add New Label</button>
                    </div>
                    <div class="table-container">
                        <table id="labels-table"><thead><tr><th>Label Name</th><th>Status</th><th>Action</th></tr></thead><tbody></tbody></table>
                    </div>
                </div>

                <!-- Category View -->
                <div class="content-wrapper" id="view-category" style="display:none;">
                    <div class="page-title">
                        <div><h1>Category</h1><div class="breadcrumb"><span>Home</span> > Products > Category</div></div>
                        <button type="button" class="btn-primary" id="add-category-btn">+ Add New Category</button>
                    </div>
                    <div class="table-container">
                        <table id="categories-table"><thead><tr><th>Category Name</th><th>Status</th><th>Action</th></tr></thead><tbody></tbody></table>
                    </div>
                </div>

                <!-- Product Catalog View -->
                <div class="content-wrapper" id="view-product-list" style="display:none;">
                    <div class="page-title">
                        <div><h1>Product Catalog & Stock</h1><div class="breadcrumb"><span>Home</span> > Products > Catalog</div></div>
                        <div style="display:flex;gap:8px;">
                            <a href="/api/export/products" id="export-products-btn" class="btn-outline">↓ Export CSV</a>
                            <button type="button" class="btn-primary" id="add-product-btn">+ Add New Product</button>
                        </div>
                    </div>
                    <div class="table-container">
                        <table id="products-table">
                            <thead><tr><th>Image</th><th>Product</th><th>Price (৳)</th><th>Stock</th><th>Actions</th></tr></thead>
                            <tbody></tbody>
                        </table>
                    </div>
                </div>
            </main>
        </div>

        <!-- Modals -->
        <div id="shop-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-create">&times;</span>
                <h2>Create New Shop</h2>
                <form id="create-shop-form" style="margin-top:15px;">
                    <div class="form-group"><label>Shop Name</label><input type="text" id="shop-name" class="form-control" required placeholder="e.g. Dhaka Streetwear"></div>
                    <div class="form-group"><label>Subdomain</label><input type="text" id="shop-subdomain" class="form-control" required placeholder="e.g. dhakastreet"></div>
                    <div class="form-group"><label>Owner Email</label><input type="email" id="shop-email" class="form-control" required placeholder="owner@shop.com"></div>
                    <div class="form-group">
                        <label>Initial Theme</label>
                        <select id="shop-theme" class="form-control">
                            <option value="stolen">Stolen Streetwear</option>
                            <option value="minimal">Minimalist White</option>
                            <option value="dark">Dark Tech Studio</option>
                        </select>
                    </div>
                    <button type="submit" class="btn-primary" style="width:100%;">Create Shop</button>
                </form>
            </div>
        </div>

        <div id="brand-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-brand">&times;</span>
                <h2>Add New Brand</h2>
                <form id="add-brand-form" style="margin-top:15px;">
                    <div class="form-group"><label>Brand Name</label><input type="text" id="brand-name" class="form-control" required></div>
                    <button type="submit" class="btn-primary" style="width:100%;">Save Brand</button>
                </form>
            </div>
        </div>

        <div id="label-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-label">&times;</span>
                <h2>Add New Label</h2>
                <form id="add-label-form" style="margin-top:15px;">
                    <div class="form-group"><label>Label Name</label><input type="text" id="label-name" class="form-control" required></div>
                    <button type="submit" class="btn-primary" style="width:100%;">Save Label</button>
                </form>
            </div>
        </div>

        <div id="category-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-category">&times;</span>
                <h2>Add New Category</h2>
                <form id="add-category-form" style="margin-top:15px;">
                    <div class="form-group"><label>Category Name</label><input type="text" id="category-name" class="form-control" required></div>
                    <div class="form-group"><label>Category Image URL (Optional)</label><input type="url" id="category-image-url" class="form-control" placeholder="https://..."></div>
                    <button type="submit" class="btn-primary" style="width:100%;">Save Category</button>
                </form>
            </div>
        </div>

        <div id="edit-setting-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-setting">&times;</span>
                <h2 id="setting-modal-title">Edit Setting</h2>
                <form id="edit-setting-form" style="margin-top:15px;">
                    <div id="setting-dynamic-fields"></div>
                    <button type="submit" class="btn-primary" style="width:100%;margin-top:14px;">Save Changes</button>
                </form>
            </div>
        </div>

        <div id="product-modal" class="modal">
            <div class="modal-content" style="width:600px;">
                <span class="close-btn" id="close-product">&times;</span>
                <h2>Add New Product</h2>
                <form id="add-product-form" style="margin-top:14px;">
                    <div class="form-group">
                        <label>Product Name</label>
                        <input type="text" id="prod-name" class="form-control" placeholder="e.g. Premium Graphic Tee" required>
                    </div>
                    <div style="display:flex;gap:12px;">
                        <div class="form-group" style="flex:1;"><label>Brand</label><select id="prod-brand" class="form-control"></select></div>
                        <div class="form-group" style="flex:1;"><label>Category</label><select id="prod-category" class="form-control"></select></div>
                    </div>
                    <div style="display:flex;gap:12px;">
                        <div class="form-group" style="flex:1;"><label>Regular Price (৳)</label><input type="number" step="0.01" min="0" id="prod-reg-price" class="form-control" placeholder="0.00" required></div>
                        <div class="form-group" style="flex:1;"><label>Sale Price (৳)</label><input type="number" step="0.01" min="0" id="prod-sale-price" class="form-control" placeholder="Optional"></div>
                        <div class="form-group" style="flex:1;"><label>Stock Qty</label><input type="number" step="1" min="0" id="prod-stock" class="form-control" value="10" required></div>
                    </div>
                    <div style="display:flex;gap:12px;">
                        <div class="form-group" style="flex:1;">
                            <label>Badge (Optional)</label>
                            <input type="text" id="prod-badge" class="form-control" placeholder="e.g. NEW, HOT, stolen">
                        </div>
                        <div class="form-group" style="flex:1;">
                            <label>Variants / Sizes (Comma-separated)</label>
                            <input type="text" id="prod-variants" class="form-control" placeholder="e.g. S, M, L, XL">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Product Image</label>
                        <input type="url" id="prod-image-url" class="form-control" placeholder="Paste image URL (https://...)" style="margin-bottom:6px;">
                        <input type="file" id="prod-image-file" class="form-control" accept="image/*">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="prod-desc" class="form-control" rows="2" placeholder="Short description of the product..."></textarea>
                    </div>
                    <button type="submit" class="btn-primary" style="width:100%;padding:11px;">Add Product</button>
                </form>
            </div>
        </div>

        <div id="coupon-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-coupon">&times;</span>
                <h2>Create Promo Coupon</h2>
                <form id="add-coupon-form" style="margin-top:15px;">
                    <div class="form-group"><label>Coupon Code</label><input type="text" id="coupon-code" class="form-control" required placeholder="e.g. SAVE10 or EID100" style="text-transform:uppercase;"></div>
                    <div style="display:flex;gap:12px;">
                        <div class="form-group" style="flex:1;">
                            <label>Discount Type</label>
                            <select id="coupon-type" class="form-control">
                                <option value="percent">Percentage (%)</option>
                                <option value="fixed">Fixed Amount (৳)</option>
                            </select>
                        </div>
                        <div class="form-group" style="flex:1;">
                            <label>Discount Value</label>
                            <input type="number" step="0.01" min="1" id="coupon-value" class="form-control" required placeholder="e.g. 10">
                        </div>
                    </div>
                    <div class="form-group"><label>Minimum Order Amount (৳)</label><input type="number" step="0.01" min="0" id="coupon-min-order" class="form-control" value="0"></div>
                    <button type="submit" class="btn-primary" style="width:100%;">Create Coupon</button>
                </form>
            </div>
        </div>

        <div id="purchase-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-purchase">&times;</span>
                <h2>Complete Feature Purchase</h2>
                <p style="font-size:13px;color:#64748b;margin:8px 0 16px;">Unlock this SaaS feature immediately for your account.</p>
                <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:14px;margin-bottom:16px;display:flex;justify-content:space-between;align-items:center;">
                    <strong id="purchase-item-name">Feature</strong>
                    <strong id="purchase-item-price" style="font-size:18px;color:var(--brand);">৳0.00</strong>
                </div>
                <form id="confirm-purchase-form">
                    <div class="form-group">
                        <label>Payment Method</label>
                        <select id="purchase-payment-method" class="form-control">
                            <option value="bKash">bKash</option>
                            <option value="Nagad">Nagad</option>
                            <option value="Card">Visa / Mastercard</option>
                        </select>
                    </div>
                    <button type="submit" class="btn-primary" style="width:100%;padding:11px;">Pay & Unlock Now</button>
                </form>
            </div>
        </div>

        <div id="profile-modal" class="modal">
            <div class="modal-content">
                <span class="close-btn" id="close-profile">&times;</span>
                <h2>My Profile & Password</h2>
                <form id="profile-form" style="margin-top:14px;">
                    <div class="form-group"><label>Full Name</label><input type="text" id="prof-name" class="form-control" required></div>
                    <div class="form-group"><label>Email</label><input type="email" id="prof-email" class="form-control" disabled></div>
                    <hr style="border:none;border-top:1px solid #e2e8f0;margin:14px 0;">
                    <div class="form-group"><label>Current Password (only to change password)</label><input type="password" id="prof-cur-pass" class="form-control" placeholder="Leave blank to keep current password"></div>
                    <div class="form-group"><label>New Password</label><input type="password" id="prof-new-pass" class="form-control" minlength="4" placeholder="At least 4 characters"></div>
                    <button type="submit" class="btn-primary" style="width:100%;">Save Profile</button>
                </form>
            </div>
        </div>

        <!-- In-App Preview Modal (Storefront & Invoice without opening new tabs) -->
        <div id="inapp-preview-modal" class="preview-modal">
            <div class="preview-shell">
                <div class="preview-bar">
                    <div class="preview-bar-title" id="inapp-preview-title">Preview</div>
                    <div class="preview-bar-actions">
                        <div id="inapp-device-toggles" style="display:flex;gap:6px;">
                            <button type="button" class="preview-btn active" id="prev-desktop-btn">🖥️ Desktop</button>
                            <button type="button" class="preview-btn" id="prev-mobile-btn">📱 Mobile</button>
                        </div>
                        <button type="button" class="preview-btn-print" id="inapp-preview-print" style="display:none;">🖨️ Print / Save PDF</button>
                        <button type="button" class="preview-btn" id="inapp-preview-reload" title="Reload">↻ Refresh</button>
                        <button type="button" class="preview-btn" id="inapp-preview-close">✕ Close</button>
                    </div>
                </div>
                <div class="preview-stage">
                    <iframe id="inapp-preview-frame" class="preview-frame" src="about:blank"></iframe>
                </div>
            </div>
        </div>

        <div class="mob-sidebar-backdrop" id="mob-sidebar-backdrop"></div>
        <nav class="mob-bottom-nav" id="mob-bottom-nav" aria-label="Mobile Navigation">
            <button type="button" class="mob-bnav-btn active" data-target="nav-dashboard"><span class="bnav-ic">🏠</span><span>Home</span></button>
            <button type="button" class="mob-bnav-btn" data-target="nav-orders"><span class="bnav-ic">📦</span><span>Orders</span></button>
            <button type="button" class="mob-bnav-btn" data-target="nav-product-list"><span class="bnav-ic">🛍️</span><span>Products</span></button>
            <button type="button" class="mob-bnav-btn" data-target="nav-theme"><span class="bnav-ic">🎨</span><span>Theme</span></button>
            <button type="button" class="mob-bnav-btn" data-target="MENU"><span class="bnav-ic">☰</span><span>More</span></button>
        </nav>

        <div class="toast" id="toast"></div>
        <script>{js}</script>
    </body>
    </html>
    """
    return html
