"""Dynamic Server-Side Storefront Renderer (100% Python) with 3 completely distinct
professional storefront designs:
  1. 'stolen'  -> Bold Streetwear Drop (vibrant navbar, full-bleed hero, photo categories)
  2. 'minimal' -> Editorial Luxury Minimalist (serif Playfair Display, 50/50 split hero, gallery cards, light stone footer)
  3. 'dark'    -> Modern Dark Tech Studio (Space Grotesk, glassmorphic navbar, glowing bento hero & dark neon cards)
Plus generic fallback for backward compatibility.
"""

import html as html_lib
import json
from urllib.parse import quote_plus

from utils.calculator import (
    calculate_discount_percent,
    calculate_product_rating,
    filter_and_sort_products,
    DEFAULT_SHIPPING_FEE,
    FREE_SHIPPING_THRESHOLD,
)


def _esc(value):
    return html_lib.escape(str(value or ""), quote=True)


def _shared_overlays_and_script(products_json, shop_meta_json, surface_bg, surface_alt, text_dark, text_muted, input_bg, input_text, accent, accent_text, card_border):
    """Shared interactive drawers, modals, and JS logic that work identically across all 3 themes."""
    return f"""
        <div class="overlay-backdrop" id="backdrop"></div>

        <!-- Shopping Cart Drawer -->
        <aside class="drawer" id="cart-drawer">
            <div class="drawer-header">
                <h3>Your Cart (<span id="drawer-cart-count">0</span>)</h3>
                <button type="button" class="close-x" data-close-all>&times;</button>
            </div>
            <div class="drawer-body">
                <div id="cart-items-list"></div>
                <div id="checkout-section" style="display:none; margin-top:18px; padding-top:14px; border-top:1px solid #e2e8f0;">
                    <h4 style="margin-bottom:10px;">Checkout Details</h4>
                    <form id="checkout-form">
                        <div class="field"><label>Full Name *</label><input type="text" id="chk-name" required placeholder="e.g. Shirajul Islam"></div>
                        <div class="field"><label>Phone Number *</label><input type="text" id="chk-phone" required placeholder="e.g. +8801700000000"></div>
                        <div class="field"><label>Delivery Address *</label><textarea id="chk-address" rows="2" required placeholder="House, Road, Area, City"></textarea></div>
                        <div class="field"><label>Order Notes (Optional)</label><input type="text" id="chk-notes" placeholder="Any delivery instructions"></div>
                        <button type="submit" class="btn-full" id="place-order-btn">Place Order (Cash on Delivery)</button>
                    </form>
                </div>
                <div id="order-success-box" style="display:none; padding:16px; border-radius:10px; background:#ecfdf5; color:#065f46; margin-top:14px;"></div>
            </div>
            <div class="drawer-footer" id="cart-summary-footer">
                <div class="free-ship-note" id="free-ship-note"></div>
                <div style="display:flex;gap:6px;margin-bottom:8px;">
                    <input type="text" id="coupon-input" placeholder="Promo / Coupon code" style="flex:1;padding:7px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12px;text-transform:uppercase;background:{input_bg};color:{input_text};">
                    <button type="button" id="apply-coupon-btn" class="btn-add-cart" style="flex:0 0 auto;padding:7px 12px;">Apply</button>
                    <button type="button" id="clear-coupon-btn" class="btn-view-detail" style="display:none;padding:7px 10px;">×</button>
                </div>
                <div id="coupon-msg" style="font-size:11px;margin-bottom:8px;display:none;"></div>
                <div class="summary-row"><span>Subtotal</span><span id="sum-subtotal">৳0.00</span></div>
                <div class="summary-row" id="sum-coupon-row" style="color:#7c3aed;display:none;"><span id="sum-coupon-label">Coupon</span><span id="sum-coupon">-৳0.00</span></div>
                <div class="summary-row" id="sum-savings-row" style="color:#16a34a;display:none;"><span>Total Savings</span><span id="sum-savings">-৳0.00</span></div>
                <div class="summary-row"><span>Shipping</span><span id="sum-shipping">৳0.00</span></div>
                <div class="summary-row total"><span>Grand Total</span><span id="sum-grand">৳0.00</span></div>
                <button type="button" class="btn-full" id="proceed-checkout-btn" style="margin-top:10px;">Proceed to Checkout</button>
            </div>
        </aside>

        <!-- Wishlist Drawer -->
        <aside class="drawer" id="wishlist-drawer">
            <div class="drawer-header">
                <h3>Wishlist (<span id="drawer-wish-count">0</span>)</h3>
                <button type="button" class="close-x" data-close-all>&times;</button>
            </div>
            <div class="drawer-body" id="wishlist-items-list"></div>
        </aside>

        <!-- Product Detail Modal -->
        <div class="modal-box" id="detail-modal">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                <h3 id="detail-title">Product Details</h3>
                <button type="button" class="close-x" data-close-all>&times;</button>
            </div>
            <div id="detail-body"></div>
        </div>

        <!-- Track Order Modal -->
        <div class="modal-box" id="track-modal">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                <h3>Track Your Order</h3>
                <button type="button" class="close-x" data-close-all>&times;</button>
            </div>
            <form id="track-order-form" style="display:flex;gap:8px;margin-bottom:16px;">
                <input type="text" id="track-order-input" placeholder="Enter Order Number (e.g. ZB-20261211-XXXXXX)" required style="flex:1;padding:10px;border:1px solid #cbd5e1;border-radius:8px;background:{input_bg};color:{input_text};">
                <button type="submit" class="btn-add-cart" style="flex:0 0 auto;padding:10px 18px;">Track</button>
            </form>
            <div id="track-order-result"></div>
        </div>

        <!-- In-App Invoice Modal -->
        <div class="modal-box" id="invoice-modal" style="width:900px;max-width:95vw;height:88vh;padding:0;overflow:hidden;flex-direction:column;">
            <div style="background:#0f172a;color:#fff;padding:12px 18px;display:flex;justify-content:space-between;align-items:center;">
                <strong id="sf-inv-title" style="font-size:13.5px;">🧾 Official Invoice</strong>
                <div style="display:flex;gap:8px;align-items:center;">
                    <button type="button" onclick="document.getElementById('sf-inv-frame').contentWindow.print()" style="background:#ffe000;color:#0f172a;border:none;padding:6px 14px;border-radius:7px;font-weight:700;font-size:12px;cursor:pointer;">🖨️ Print / Save PDF</button>
                    <button type="button" class="close-x" data-close-all style="color:#fff;">&times;</button>
                </div>
            </div>
            <iframe id="sf-inv-frame" src="about:blank" style="width:100%;height:calc(88vh - 50px);border:none;background:#eef2f6;"></iframe>
        </div>

        <div class="toast" id="toast"></div>

        <script>
            const STORE_PRODUCTS = {products_json};
            const SHOP_META = {shop_meta_json};
            const CART_KEY = 'zb_cart_' + SHOP_META.subdomain;
            const WISH_KEY = 'zb_wish_' + SHOP_META.subdomain;

            let cart = JSON.parse(localStorage.getItem(CART_KEY) || '[]');
            let wishlist = JSON.parse(localStorage.getItem(WISH_KEY) || '[]');

            function showToast(msg) {{
                const t = document.getElementById('toast');
                t.textContent = msg;
                t.classList.add('show');
                clearTimeout(window._toastTimer);
                window._toastTimer = setTimeout(() => t.classList.remove('show'), 2600);
            }}

            function saveState() {{
                localStorage.setItem(CART_KEY, JSON.stringify(cart));
                localStorage.setItem(WISH_KEY, JSON.stringify(wishlist));
            }}

            function findProduct(id) {{
                return STORE_PRODUCTS.find(p => p.id === id);
            }}

            function closeAllOverlays() {{
                document.getElementById('backdrop').classList.remove('active');
                document.getElementById('cart-drawer').classList.remove('active');
                document.getElementById('wishlist-drawer').classList.remove('active');
                document.getElementById('detail-modal').classList.remove('active');
                document.getElementById('track-modal').classList.remove('active');
                document.getElementById('invoice-modal').classList.remove('active');
                document.getElementById('sf-inv-frame').src = 'about:blank';
            }}

            function openInvoiceInApp(orderId, orderNo) {{
                closeAllOverlays();
                document.getElementById('sf-inv-title').textContent = '🧾 Official Invoice — ' + (orderNo || '');
                document.getElementById('sf-inv-frame').src = '/invoice/' + orderId + '?embed=1';
                document.getElementById('backdrop').classList.add('active');
                document.getElementById('invoice-modal').classList.add('active');
            }}

            document.getElementById('backdrop').addEventListener('click', closeAllOverlays);
            document.querySelectorAll('[data-close-all]').forEach(btn => btn.addEventListener('click', closeAllOverlays));

            function updateWishlistUI() {{
                document.getElementById('wishlist-count').textContent = wishlist.length;
                document.getElementById('drawer-wish-count').textContent = wishlist.length;
                document.querySelectorAll('[data-wishlist]').forEach(btn => {{
                    const id = btn.getAttribute('data-wishlist');
                    const active = wishlist.includes(id);
                    btn.classList.toggle('wished', active);
                    btn.innerHTML = active ? '&#9829;' : '&#9825;';
                }});
                const listEl = document.getElementById('wishlist-items-list');
                if (wishlist.length === 0) {{
                    listEl.innerHTML = '<p style="color:#64748b;text-align:center;margin-top:30px;">Your wishlist is empty.</p>';
                    return;
                }}
                listEl.innerHTML = wishlist.map(id => {{
                    const p = findProduct(id);
                    if (!p) return '';
                    return `
                        <div class="cart-item">
                            <img src="${{p.image_url}}" alt="${{p.name}}">
                            <div style="flex:1;">
                                <div style="font-size:13px;font-weight:600;">${{p.name}}</div>
                                <div style="font-size:13px;font-weight:700;">৳${{p.price.toFixed(2)}}</div>
                                <div style="display:flex;gap:8px;margin-top:6px;">
                                    <button type="button" class="btn-add-cart" style="padding:5px 10px;" onclick="addToCart('${{p.id}}', 1)">Add to Cart</button>
                                    <button type="button" class="btn-view-detail" style="padding:5px 10px;" onclick="toggleWishlist('${{p.id}}')">Remove</button>
                                </div>
                            </div>
                        </div>`;
                }}).join('');
            }}

            function toggleWishlist(id) {{
                if (wishlist.includes(id)) {{
                    wishlist = wishlist.filter(x => x !== id);
                    showToast('Removed from wishlist');
                }} else {{
                    wishlist.push(id);
                    showToast('Added to wishlist ♥');
                }}
                saveState();
                updateWishlistUI();
            }}

            let calcSeq = 0;
            let appliedCouponCode = '';

            async function syncCartTotalsFromPython() {{
                const mySeq = ++calcSeq;
                const res = await fetch('/api/calculate-cart', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{
                        shop_id: SHOP_META.id,
                        items: cart,
                        coupon_code: appliedCouponCode,
                        shipping_rate: SHOP_META.shipping_fee,
                        free_shipping_threshold: SHOP_META.free_shipping_threshold
                    }})
                }});
                if (!res.ok || mySeq !== calcSeq) return;
                const totals = await res.json();
                if (mySeq !== calcSeq) return;
                document.getElementById('cart-count').textContent = totals.item_count;
                document.getElementById('drawer-cart-count').textContent = totals.item_count;
                document.getElementById('sum-subtotal').textContent = '৳' + totals.subtotal.toFixed(2);
                document.getElementById('sum-shipping').textContent = totals.shipping === 0 && totals.item_count > 0 ? 'FREE' : '৳' + totals.shipping.toFixed(2);
                document.getElementById('sum-grand').textContent = '৳' + totals.grand_total.toFixed(2);

                const couponRow = document.getElementById('sum-coupon-row');
                const couponMsg = document.getElementById('coupon-msg');
                const clearBtn = document.getElementById('clear-coupon-btn');
                if (totals.coupon_discount > 0) {{
                    couponRow.style.display = 'flex';
                    document.getElementById('sum-coupon-label').textContent = 'Coupon (' + totals.coupon_code + ')';
                    document.getElementById('sum-coupon').textContent = '-৳' + totals.coupon_discount.toFixed(2);
                    couponMsg.style.display = 'block';
                    couponMsg.style.color = '#16a34a';
                    couponMsg.textContent = '✓ Coupon "' + totals.coupon_code + '" applied!';
                    clearBtn.style.display = 'inline-block';
                }} else {{
                    couponRow.style.display = 'none';
                    if (totals.coupon_error && appliedCouponCode) {{
                        couponMsg.style.display = 'block';
                        couponMsg.style.color = '#ef4444';
                        couponMsg.textContent = totals.coupon_error;
                        clearBtn.style.display = 'inline-block';
                    }} else {{
                        couponMsg.style.display = 'none';
                        clearBtn.style.display = 'none';
                    }}
                }}

                const savRow = document.getElementById('sum-savings-row');
                if (totals.total_savings > 0) {{
                    savRow.style.display = 'flex';
                    document.getElementById('sum-savings').textContent = '-৳' + totals.total_savings.toFixed(2);
                }} else {{
                    savRow.style.display = 'none';
                }}

                const shipNote = document.getElementById('free-ship-note');
                if (totals.item_count === 0) {{
                    shipNote.textContent = 'Free shipping on orders ৳' + totals.free_shipping_threshold.toFixed(0) + '+';
                }} else if (totals.shipping === 0) {{
                    shipNote.textContent = '🎉 You unlocked FREE shipping!';
                }} else {{
                    shipNote.textContent = 'Add ৳' + totals.amount_for_free_shipping.toFixed(2) + ' more for FREE shipping!';
                }}
            }}

            document.getElementById('apply-coupon-btn').addEventListener('click', () => {{
                const code = document.getElementById('coupon-input').value.trim().toUpperCase();
                if (!code) return;
                appliedCouponCode = code;
                syncCartTotalsFromPython();
            }});
            document.getElementById('clear-coupon-btn').addEventListener('click', () => {{
                appliedCouponCode = '';
                document.getElementById('coupon-input').value = '';
                syncCartTotalsFromPython();
            }});

            function renderCartDrawer() {{
                const listEl = document.getElementById('cart-items-list');
                const footerEl = document.getElementById('cart-summary-footer');
                const checkoutSec = document.getElementById('checkout-section');
                if (cart.length === 0) {{
                    listEl.innerHTML = '<p style="color:#64748b;text-align:center;margin-top:30px;">Your shopping cart is empty.</p>';
                    checkoutSec.style.display = 'none';
                    document.getElementById('proceed-checkout-btn').style.display = 'none';
                    document.getElementById('cart-count').textContent = '0';
                    document.getElementById('drawer-cart-count').textContent = '0';
                    document.getElementById('sum-subtotal').textContent = '৳0.00';
                    document.getElementById('sum-shipping').textContent = '৳0.00';
                    document.getElementById('sum-grand').textContent = '৳0.00';
                    document.getElementById('sum-savings-row').style.display = 'none';
                    document.getElementById('sum-coupon-row').style.display = 'none';
                }} else {{
                    document.getElementById('proceed-checkout-btn').style.display = 'block';
                    listEl.innerHTML = cart.map((item, idx) => `
                        <div class="cart-item">
                            <img src="${{item.image_url}}" alt="${{item.name}}">
                            <div style="flex:1;">
                                <div style="font-size:13px;font-weight:600;">${{item.name}}${{item.variant ? ' <span style="font-size:11px;color:#7c3aed;">(' + item.variant + ')</span>' : ''}}</div>
                                <div style="font-size:12px;color:#64748b;">৳${{Number(item.price).toFixed(2)}} × ${{item.quantity}} = <strong>৳${{(Number(item.price) * item.quantity).toFixed(2)}}</strong></div>
                                <div class="qty-controls">
                                    <button type="button" class="qty-btn" onclick="changeCartQty(${{idx}}, -1)">−</button>
                                    <span style="font-size:13px;font-weight:600;">${{item.quantity}}</span>
                                    <button type="button" class="qty-btn" onclick="changeCartQty(${{idx}}, 1)">+</button>
                                    <button type="button" style="margin-left:10px;border:none;background:none;color:#ef4444;font-size:12px;cursor:pointer;" onclick="removeCartItem(${{idx}})">Remove</button>
                                </div>
                            </div>
                        </div>
                    `).join('');
                }}
                footerEl.style.display = 'block';
                syncCartTotalsFromPython();
            }}

            function addToCart(productId, qty, variant) {{
                const p = findProduct(productId);
                if (!p) return;
                if (p.stock <= 0) {{
                    showToast('Sorry, this item is out of stock');
                    return;
                }}
                const chosenVariant = variant || ((p.variants && p.variants.length > 0) ? p.variants[0] : '');
                const existing = cart.find(i => i.product_id === p.id && (i.variant || '') === chosenVariant);
                const totalForProd = cart.filter(i => i.product_id === p.id).reduce((acc, i) => acc + i.quantity, 0);
                if (totalForProd + (qty || 1) > p.stock) {{
                    showToast('Only ' + p.stock + ' item(s) available in stock');
                    return;
                }}
                if (existing) {{
                    existing.quantity += (qty || 1);
                }} else {{
                    cart.push({{
                        product_id: p.id,
                        name: p.name,
                        variant: chosenVariant,
                        price: p.price,
                        old_price: p.old_price,
                        image_url: p.image_url,
                        quantity: qty || 1
                    }});
                }}
                saveState();
                renderCartDrawer();
                showToast('Added "' + p.name + (chosenVariant ? ' (' + chosenVariant + ')' : '') + '" to cart');
            }}

            function changeCartQty(idx, delta) {{
                const item = cart[idx];
                if (!item) return;
                const p = findProduct(item.product_id);
                const maxStock = p ? p.stock : 99;
                const next = item.quantity + delta;
                if (next <= 0) {{
                    cart.splice(idx, 1);
                }} else if (next > maxStock) {{
                    showToast('Only ' + maxStock + ' available in stock');
                    return;
                }} else {{
                    item.quantity = next;
                }}
                saveState();
                renderCartDrawer();
            }}

            function removeCartItem(idx) {{
                cart.splice(idx, 1);
                saveState();
                renderCartDrawer();
            }}

            async function loadProductReviews(productId) {{
                const listEl = document.getElementById('detail-reviews-list');
                if (!listEl) return;
                const res = await fetch('/api/reviews?product_id=' + encodeURIComponent(productId));
                if (!res.ok) return;
                const data = await res.json();
                const reviews = data.reviews || [];
                const sum = data.summary || {{ average: 0, count: 0 }};
                const heading = document.getElementById('detail-reviews-heading');
                if (heading) {{
                    heading.textContent = sum.count > 0 ? `Customer Reviews (${{sum.average}} ★ • ${{sum.count}})` : 'Customer Reviews (Be the first!)';
                }}
                if (reviews.length === 0) {{
                    listEl.innerHTML = '<p style="font-size:12px;color:{text_muted};">No reviews yet for this product.</p>';
                    return;
                }}
                listEl.innerHTML = reviews.map(r => `
                    <div style="border-bottom:1px solid #e2e8f0;padding:8px 0;font-size:12px;">
                        <div style="display:flex;justify-content:space-between;">
                            <strong>${{r.customer_name}}</strong>
                            <span style="color:#f59e0b;">${{'★'.repeat(r.rating)}}${{'☆'.repeat(5 - r.rating)}}</span>
                        </div>
                        <p style="color:{text_muted};margin-top:3px;">${{r.comment || ''}}</p>
                    </div>
                `).join('');
            }}

            function openProductDetail(productId) {{
                const p = findProduct(productId);
                if (!p) return;
                closeAllOverlays();
                document.getElementById('detail-title').textContent = p.name;
                const savings = (p.old_price && p.old_price > p.price) ? (p.old_price - p.price).toFixed(2) : null;
                const variantSelectHtml = (p.variants && p.variants.length > 0)
                    ? `<div style="margin-bottom:12px;"><label style="display:block;font-size:12px;font-weight:600;margin-bottom:4px;">Select Variant / Size</label><select id="detail-variant" style="width:100%;padding:9px;border:1px solid #cbd5e1;border-radius:8px;background:{input_bg};color:{input_text};">${{p.variants.map(v => `<option value="${{v}}">${{v}}</option>`).join('')}}</select></div>`
                    : '';

                document.getElementById('detail-body').innerHTML = `
                    <img src="${{p.image_url}}" alt="${{p.name}}" style="width:100%;height:240px;object-fit:cover;border-radius:10px;margin-bottom:14px;">
                    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
                        ${{p.brand ? `<span class="stock-tag" style="background:#e0e7ff;color:#3730a3;">Brand: ${{p.brand}}</span>` : ''}}
                        ${{p.category ? `<span class="stock-tag" style="background:#f1f5f9;color:#334155;">Category: ${{p.category}}</span>` : ''}}
                        <span class="stock-tag ${{p.stock <= 0 ? 'stock-out' : p.stock <= 5 ? 'stock-low' : 'stock-ok'}}">${{p.stock <= 0 ? 'Out of Stock' : 'Stock: ' + p.stock}}</span>
                    </div>
                    <p style="font-size:13px;color:{text_muted};margin-bottom:12px;">${{p.description || 'Quality product from ' + SHOP_META.name + '.'}}</p>
                    <div style="display:flex;align-items:baseline;gap:10px;margin-bottom:14px;">
                        <span style="font-size:24px;font-weight:800;">৳${{p.price.toFixed(2)}}</span>
                        ${{p.old_price ? `<span class="old-price" style="font-size:15px;">৳${{p.old_price.toFixed(2)}}</span>` : ''}}
                        ${{savings ? `<span style="font-size:12px;font-weight:700;color:#16a34a;">Save ৳${{savings}} (${{p.discount_pct}}% OFF)</span>` : ''}}
                    </div>
                    ${{variantSelectHtml}}
                    <div style="display:flex;gap:10px;align-items:center;margin-bottom:18px;">
                        <input type="number" id="detail-qty" value="1" min="1" max="${{Math.max(1, p.stock)}}" style="width:80px;padding:10px;border:1px solid #cbd5e1;border-radius:8px;background:{input_bg};color:{input_text};" ${{p.stock <= 0 ? 'disabled' : ''}}>
                        <button type="button" class="btn-full" ${{p.stock <= 0 ? 'disabled style="background:#94a3b8;cursor:not-allowed;"' : ''}} onclick="addToCart('${{p.id}}', parseInt(document.getElementById('detail-qty').value || '1', 10), document.getElementById('detail-variant') ? document.getElementById('detail-variant').value : ''); closeAllOverlays();">
                            ${{p.stock <= 0 ? 'Out of Stock' : '+ Add to Cart'}}
                        </button>
                    </div>
                    <div style="border-top:1px solid #e2e8f0;padding-top:14px;">
                        <h4 id="detail-reviews-heading" style="font-size:14px;margin-bottom:8px;">Customer Reviews</h4>
                        <div id="detail-reviews-list" style="max-height:130px;overflow-y:auto;margin-bottom:12px;"></div>
                        <form id="review-form" style="display:flex;flex-direction:column;gap:8px;">
                            <div style="display:flex;gap:8px;">
                                <input type="text" id="rev-name" placeholder="Your name" required style="flex:1;padding:8px;border:1px solid #cbd5e1;border-radius:6px;font-size:12px;background:{input_bg};color:{input_text};">
                                <select id="rev-rating" style="padding:8px;border:1px solid #cbd5e1;border-radius:6px;font-size:12px;background:{input_bg};color:{input_text};">
                                    <option value="5">5 ★</option><option value="4">4 ★</option><option value="3">3 ★</option><option value="2">2 ★</option><option value="1">1 ★</option>
                                </select>
                            </div>
                            <input type="text" id="rev-comment" placeholder="Write a short review..." style="padding:8px;border:1px solid #cbd5e1;border-radius:6px;font-size:12px;background:{input_bg};color:{input_text};">
                            <button type="submit" class="btn-view-detail" style="width:fit-content;">Submit Review</button>
                        </form>
                    </div>
                `;
                document.getElementById('backdrop').classList.add('active');
                document.getElementById('detail-modal').classList.add('active');
                loadProductReviews(p.id);

                document.getElementById('review-form').addEventListener('submit', async (ev) => {{
                    ev.preventDefault();
                    const res = await fetch('/api/reviews', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            shop_id: SHOP_META.id,
                            product_id: p.id,
                            customer_name: document.getElementById('rev-name').value.trim(),
                            rating: parseInt(document.getElementById('rev-rating').value, 10),
                            comment: document.getElementById('rev-comment').value.trim()
                        }})
                    }});
                    if (res.ok) {{
                        showToast('Review submitted! Thank you.');
                        ev.target.reset();
                        loadProductReviews(p.id);
                    }}
                }});
            }}

            document.querySelectorAll('[data-add-cart]').forEach(btn => btn.addEventListener('click', () => addToCart(btn.getAttribute('data-add-cart'), 1)));
            document.querySelectorAll('[data-wishlist]').forEach(btn => btn.addEventListener('click', () => toggleWishlist(btn.getAttribute('data-wishlist'))));
            document.querySelectorAll('[data-open-detail]').forEach(el => el.addEventListener('click', () => openProductDetail(el.getAttribute('data-open-detail'))));

            document.getElementById('open-cart-btn').addEventListener('click', () => {{
                closeAllOverlays();
                document.getElementById('order-success-box').style.display = 'none';
                renderCartDrawer();
                document.getElementById('backdrop').classList.add('active');
                document.getElementById('cart-drawer').classList.add('active');
            }});
            document.getElementById('open-wishlist-btn').addEventListener('click', () => {{
                closeAllOverlays();
                updateWishlistUI();
                document.getElementById('backdrop').classList.add('active');
                document.getElementById('wishlist-drawer').classList.add('active');
            }});
            document.getElementById('proceed-checkout-btn').addEventListener('click', () => {{
                if (cart.length === 0) return;
                document.getElementById('checkout-section').style.display = 'block';
                document.getElementById('chk-name').focus();
            }});

            document.getElementById('checkout-form').addEventListener('submit', async (e) => {{
                e.preventDefault();
                if (cart.length === 0) return;
                const btn = document.getElementById('place-order-btn');
                btn.disabled = true;
                btn.textContent = 'Placing Order...';
                try {{
                    const res = await fetch('/api/orders', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            shop_id: SHOP_META.id,
                            customer_name: document.getElementById('chk-name').value.trim(),
                            customer_phone: document.getElementById('chk-phone').value.trim(),
                            customer_address: document.getElementById('chk-address').value.trim(),
                            customer_notes: document.getElementById('chk-notes').value.trim(),
                            coupon_code: appliedCouponCode,
                            items: cart
                        }})
                    }});
                    const data = await res.json();
                    if (res.ok) {{
                        const order = data.order;
                        cart = [];
                        saveState();
                        renderCartDrawer();
                        document.getElementById('checkout-form').reset();
                        document.getElementById('checkout-section').style.display = 'none';
                        const box = document.getElementById('order-success-box');
                        box.style.display = 'block';
                        box.innerHTML = `
                            <strong>🎉 Order Confirmed!</strong><br>
                            Order No: <strong style="font-family:monospace;">${{order.order_number}}</strong><br>
                            Total Payable: <strong>৳${{Number(order.grand_total).toFixed(2)}}</strong><br>
                            <div style="margin-top:8px;">
                                <button type="button" onclick="openInvoiceInApp('${{order.id}}', '${{order.order_number}}')" style="background:#0f172a;color:#fff;border:none;padding:7px 14px;border-radius:6px;cursor:pointer;font-size:12px;font-weight:600;">🧾 View / Print Invoice</button>
                            </div>
                        `;
                        showToast('Order ' + order.order_number + ' placed!');
                    }} else {{
                        showToast(data.error || 'Could not place order');
                    }}
                }} finally {{
                    btn.disabled = false;
                    btn.textContent = 'Place Order (Cash on Delivery)';
                }}
            }});

            function openTrackModal() {{
                closeAllOverlays();
                document.getElementById('backdrop').classList.add('active');
                document.getElementById('track-modal').classList.add('active');
            }}
            document.getElementById('open-track-btn').addEventListener('click', openTrackModal);
            const ftLink = document.getElementById('footer-track-link');
            if (ftLink) ftLink.addEventListener('click', (e) => {{ e.preventDefault(); openTrackModal(); }});

            document.getElementById('track-order-form').addEventListener('submit', async (e) => {{
                e.preventDefault();
                const orderNo = document.getElementById('track-order-input').value.trim();
                const out = document.getElementById('track-order-result');
                out.innerHTML = '<p style="font-size:13px;">Checking order status...</p>';
                const res = await fetch('/api/orders?order_number=' + encodeURIComponent(orderNo));
                const data = await res.json();
                const found = (data.orders || [])[0];
                if (!found) {{
                    out.innerHTML = '<p style="color:#ef4444;font-size:13px;">No order found with that number.</p>';
                    return;
                }}
                const itemsHtml = (found.items || []).map(i => `<li>${{i.name}} × ${{i.quantity}} — ৳${{Number(i.line_total).toFixed(2)}}</li>`).join('');
                out.innerHTML = `
                    <div style="border:1px solid #cbd5e1;border-radius:10px;padding:14px;font-size:13px;">
                        <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
                            <strong>${{found.order_number}}</strong>
                            <span class="stock-tag stock-ok">${{found.status}}</span>
                        </div>
                        <p><strong>Customer:</strong> ${{found.customer_name}} (${{found.customer_phone}})</p>
                        <p><strong>Address:</strong> ${{found.customer_address}}</p>
                        <ul style="margin:10px 0 10px 18px;">${{itemsHtml}}</ul>
                        <p>Subtotal: ৳${{Number(found.subtotal).toFixed(2)}} | Shipping: ৳${{Number(found.shipping).toFixed(2)}}</p>
                        <p style="font-size:15px;font-weight:700;margin-top:4px;">Grand Total: ৳${{Number(found.grand_total).toFixed(2)}}</p>
                        <div style="margin-top:10px;">
                            <button type="button" onclick="openInvoiceInApp('${{found.id}}', '${{found.order_number}}')" style="background:#0f172a;color:#fff;border:none;padding:7px 14px;border-radius:6px;cursor:pointer;font-size:12px;font-weight:600;">🧾 View / Print Invoice</button>
                        </div>
                    </div>
                `;
            }});

            const nlForm = document.getElementById('newsletter-form');
            if (nlForm) {{
                nlForm.addEventListener('submit', async (e) => {{
                    e.preventDefault();
                    const emailInput = document.getElementById('newsletter-email');
                    const email = emailInput.value.trim();
                    if (!email) return;
                    const res = await fetch('/api/subscribers', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ shop_id: SHOP_META.id, email }})
                    }});
                    const data = await res.json();
                    if (res.ok) {{
                        showToast(data.message || ('Subscribed ' + email + ' successfully!'));
                        emailInput.value = '';
                    }} else {{
                        showToast(data.error || 'Subscription failed');
                    }}
                }});
            }}

            updateWishlistUI();
            syncCartTotalsFromPython();
        </script>
    """


def _shared_overlay_css(surface, surface_alt, text_dark, input_bg, input_text, accent, accent_text, card_border):
    return f"""
        .overlay-backdrop {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.58); z-index: 900; backdrop-filter: blur(3px); }}
        .overlay-backdrop.active {{ display: block; }}
        .drawer {{ display: none; position: fixed; top: 0; right: 0; width: 420px; max-width: 95vw; height: 100vh; background: {surface}; color: {text_dark}; z-index: 950; flex-direction: column; box-shadow: -8px 0 30px rgba(0,0,0,0.25); }}
        .drawer.active {{ display: flex; }}
        .drawer-header {{ padding: 18px 20px; border-bottom: {card_border}; display: flex; justify-content: space-between; align-items: center; }}
        .drawer-body {{ flex: 1; overflow-y: auto; padding: 18px 20px; }}
        .drawer-footer {{ padding: 16px 20px; border-top: {card_border}; background: {surface_alt}; }}
        .close-x {{ background: none; border: none; font-size: 24px; cursor: pointer; color: {text_dark}; }}
        .cart-item {{ display: flex; gap: 12px; padding: 12px 0; border-bottom: {card_border}; align-items: center; }}
        .cart-item img {{ width: 58px; height: 58px; object-fit: cover; border-radius: 8px; }}
        .qty-controls {{ display: inline-flex; align-items: center; gap: 8px; margin-top: 6px; }}
        .qty-btn {{ width: 26px; height: 26px; border-radius: 6px; border: 1px solid #cbd5e1; background: {surface}; color: {text_dark}; font-weight: 700; cursor: pointer; }}
        .summary-row {{ display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 6px; }}
        .summary-row.total {{ font-size: 16px; font-weight: 700; border-top: 1px dashed #cbd5e1; padding-top: 8px; margin-top: 8px; }}
        .free-ship-note {{ font-size: 12px; padding: 8px 10px; border-radius: 8px; background: #ecfdf5; color: #065f46; margin-bottom: 10px; }}
        .modal-box {{ display: none; position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 560px; max-width: 94vw; max-height: 90vh; overflow-y: auto; background: {surface}; color: {text_dark}; border-radius: 14px; padding: 24px 24px 32px; z-index: 960; box-shadow: 0 20px 50px rgba(0,0,0,0.35); }}
        .modal-box.active {{ display: block; }}
        .field {{ margin-bottom: 12px; }}
        .field label {{ display: block; font-size: 12px; font-weight: 600; margin-bottom: 4px; }}
        .field input, .field textarea {{ width: 100%; padding: 10px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 13px; background: {input_bg}; color: {input_text}; }}
        .btn-full {{ width: 100%; background: {accent}; color: {accent_text}; border: none; padding: 11px; border-radius: 8px; font-weight: 700; font-size: 14px; cursor: pointer; }}
        .toast {{ position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%); background: #0f172a; color: #fff; padding: 10px 20px; border-radius: 999px; font-size: 13px; font-weight: 500; z-index: 1100; display: none; box-shadow: 0 10px 25px rgba(0,0,0,0.25); }}
        .toast.show {{ display: block; }}
        .stock-tag {{ font-size: 10px; font-weight: 600; padding: 2px 7px; border-radius: 999px; }}
        .stock-ok {{ background: #dcfce7; color: #166534; }}
        .stock-low {{ background: #fef3c7; color: #92400e; }}
        .stock-out {{ background: #fee2e2; color: #991b1b; }}
        .old-price {{ font-size: 13px; font-weight: 500; color: #ef4444; text-decoration: line-through; }}
        html, body {{ overflow-x: hidden; max-width: 100vw; }}
        .count-badge {{ position: absolute; top: -4px; right: -2px; background: #ef4444; color: #fff; font-size: 10px; font-weight: 700; min-width: 17px; height: 17px; border-radius: 999px; display: inline-flex; align-items: center; justify-content: center; padding: 0 4px; }}
        .icon-btn {{ position: relative; background: transparent; border: none; font-size: 20px; cursor: pointer; padding: 4px 6px; display: inline-flex; align-items: center; color: inherit; }}
    """


def render_storefront(shop, products=None, query="", category="", sort="default"):
    """Render complete server-side storefront HTML with 3 completely distinct themes."""
    products = list(products or [])
    theme = shop.get("theme", "stolen")
    settings = shop.get("settings") or {}
    shop_id = shop.get("id", "")
    shop_name = shop.get("name", "stolen.")
    subdomain = shop.get("subdomain", "shop")
    contact_email = shop.get("email") or f"admin@{subdomain}.com"

    primary_color = settings.get("primary_color", "#ffe000")
    hero_title = settings.get("hero_title", f"Welcome to {shop_name}")
    hero_subtitle = settings.get("hero_subtitle", "We have the best products.")
    banner_url = settings.get(
        "banner_url",
        "https://images.unsplash.com/photo-1542291026-7eec264c27ff?q=80&w=1200&auto=format&fit=crop",
    )
    footer_text = settings.get("footer_text", f"© 2026 {shop_name}")
    categories = settings.get("categories") or []
    outlets = settings.get("outlets") or []
    shipping_fee = float(settings.get("shipping_fee", DEFAULT_SHIPPING_FEE))
    free_ship_threshold = float(settings.get("free_shipping_threshold", FREE_SHIPPING_THRESHOLD))

    # Generic fallback theme preserved for backward compatibility (e.g. "classic")
    if theme not in ("stolen", "minimal", "dark"):
        fallback_cards = ""
        for p in products:
            fallback_cards += (
                f'<div class="product-card" style="border: 1px solid #ccc; padding: 1rem; text-align: center;">'
                f'<img src="{_esc(p.get("image_url"))}" alt="{_esc(p.get("name"))}" style="width:100%; height:200px; object-fit:cover;">'
                f'<h3>{_esc(p.get("name"))}</h3>'
                f'<p><strong>৳{p.get("price")}</strong></p>'
                f'<button class="btn" onclick="alert(\'Added to cart!\')">Buy Now</button>'
                f'</div>'
            )
        if not fallback_cards:
            fallback_cards = "<p style='text-align:center;width:100%;'>No products available right now.</p>"
        return f"<html><body><h1>{_esc(shop_name)}</h1>{fallback_cards}</body></html>"

    # Load dynamic reviews for this shop
    reviews_by_product = {}
    if shop_id:
        try:
            from controllers.store_extras_controller import get_reviews_list
            for r in get_reviews_list(shop_id=shop_id):
                reviews_by_product.setdefault(r.get("product_id"), []).append(r)
        except Exception:
            reviews_by_product = {}

    visible_products = filter_and_sort_products(products, query=query, category=category, sort=sort)

    # Normalize product payload for client-side cart / detail modal
    client_products = []
    for idx, p in enumerate(products):
        pid = p.get("id") or f"prod-{idx}"
        price_val = float(p.get("price") or 0)
        old_val = float(p.get("old_price")) if p.get("old_price") not in (None, "") else None
        stock_val = int(p.get("stock", 10)) if p.get("stock") not in (None, "") else 10
        discount_pct = calculate_discount_percent(price_val, old_val)
        raw_variants = p.get("variants") or []
        variants_list = (
            [v.strip() for v in raw_variants.split(",") if v.strip()]
            if isinstance(raw_variants, str)
            else [str(v).strip() for v in raw_variants if str(v).strip()]
        )
        rating_info = calculate_product_rating(reviews_by_product.get(pid, []))
        client_products.append({
            "id": pid,
            "name": p.get("name", "Product"),
            "price": round(price_val, 2),
            "old_price": round(old_val, 2) if old_val is not None else None,
            "discount_pct": discount_pct,
            "image_url": p.get("image_url", ""),
            "badge": p.get("badge", ""),
            "brand": p.get("brand", ""),
            "category": p.get("category", ""),
            "description": p.get("description", ""),
            "stock": max(0, stock_val),
            "variants": variants_list,
            "rating_avg": rating_info["average"],
            "rating_count": rating_info["count"],
        })

    products_json = json.dumps(client_products).replace("</", "<\\/")
    shop_meta_json = json.dumps({
        "id": shop_id,
        "name": shop_name,
        "subdomain": subdomain,
        "shipping_fee": shipping_fee,
        "free_shipping_threshold": free_ship_threshold,
    }).replace("</", "<\\/")

    sort_options = [
        ("default", "Sort: Featured"),
        ("price_asc", "Price: Low to High"),
        ("price_desc", "Price: High to Low"),
        ("discount_desc", "Biggest Discount"),
        ("name_asc", "Name: A–Z"),
    ]
    sort_options_html = "".join(
        f'<option value="{val}"{" selected" if sort == val else ""}>{label}</option>'
        for val, label in sort_options
    )

    active_filter_banner = ""
    if query or category:
        parts = []
        if category:
            parts.append(f"Category: <strong>{_esc(category)}</strong>")
        if query:
            parts.append(f"Search: <strong>{_esc(query)}</strong>")
        active_filter_banner = (
            f'<div class="active-filter-bar">'
            f'<span>Showing {len(visible_products)} result(s) for {" &bull; ".join(parts)}</span>'
            f'<a href="/s/{_esc(subdomain)}" class="clear-filter-link">Clear ×</a>'
            f'</div>'
        )

    bag_svg = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>'

    # ==========================================================================
    # THEME 2: EDITORIAL LUXURY MINIMALIST ('minimal')
    # ==========================================================================
    if theme == "minimal":
        cat_pills = f'<a href="/s/{_esc(subdomain)}" class="min-pill{" active" if not category else ""}">All ({len(products)})</a>'
        for c in categories:
            c_name = c.get("name", "") if isinstance(c, dict) else str(c)
            if not c_name:
                continue
            rc = sum(1 for p in products if (p.get("category") or "").strip().lower() == c_name.strip().lower())
            is_act = " active" if category.lower() == c_name.lower() else ""
            cat_pills += f'<a href="/s/{_esc(subdomain)}?category={quote_plus(c_name)}" class="min-pill{is_act}">{_esc(c_name)}{f" ({rc})" if rc else ""}</a>'

        cards_html = ""
        for idx, p in enumerate(visible_products):
            pid = p.get("id") or f"prod-{idx}"
            name = p.get("name", "Product")
            price_val = float(p.get("price") or 0)
            old_val = float(p.get("old_price")) if p.get("old_price") not in (None, "") else None
            stock_val = int(p.get("stock", 10)) if p.get("stock") not in (None, "") else 10
            disc = calculate_discount_percent(price_val, old_val)
            old_html = f'<span class="old-price">৳{old_val:.2f}</span>' if old_val is not None else ""
            disc_html = f'<span class="min-disc">-{disc}%</span>' if disc > 0 else ""
            if stock_val <= 0:
                btn_html = '<button type="button" class="btn-add-cart disabled" disabled>Out of Stock</button>'
            else:
                btn_html = f'<button type="button" class="btn-add-cart" data-add-cart="{_esc(pid)}">Add to Bag</button>'
            cards_html += f"""
            <article class="min-card">
                <div class="min-img-box">
                    <button type="button" class="min-wish" data-wishlist="{_esc(pid)}" title="Wishlist">&#9825;</button>
                    {disc_html}
                    <img src="{_esc(p.get('image_url'))}" alt="{_esc(name)}" data-open-detail="{_esc(pid)}">
                </div>
                <div class="min-info">
                    <div class="min-cat">{_esc(p.get('category') or 'Collection')} • {"Out of Stock" if stock_val <= 0 else f"{stock_val} left"}</div>
                    <h3 data-open-detail="{_esc(pid)}">{_esc(name)}</h3>
                    <div class="min-price-row"><span>৳{price_val:.2f}</span> {old_html}</div>
                    <div class="min-btn-row">
                        {btn_html}
                        <button type="button" class="btn-view-detail" data-open-detail="{_esc(pid)}">Quick View</button>
                    </div>
                </div>
            </article>"""
        if not cards_html:
            cards_html = "<p style='grid-column:1/-1;text-align:center;color:#78716c;padding:40px;'>No products available right now.</p>"

        outlets_rows = ""
        for o in outlets:
            maps_url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(o.get('address') or o.get('name', ''))}"
            outlets_rows += f"""
            <div class="min-outlet-row">
                <div><strong>{_esc(o.get('name'))}</strong><div style="font-size:13px;color:#57534e;margin-top:3px;">{_esc(o.get('address'))} • {_esc(o.get('phone'))}</div></div>
                <a href="{maps_url}" target="_blank" rel="noopener" class="min-dir-link">Directions ↗</a>
            </div>"""

        overlay_css = _shared_overlay_css("#ffffff", "#fafaf9", "#1c1917", "#f5f5f4", "#1c1917", "#1c1917", "#ffffff", "1px solid #e7e5e4")
        overlays_js = _shared_overlays_and_script(products_json, shop_meta_json, "#ffffff", "#fafaf9", "#1c1917", "#78716c", "#f5f5f4", "#1c1917", "#1c1917", "#ffffff", "1px solid #e7e5e4")

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="theme-color" content="{_esc(primary_color)}">
<link rel="manifest" href="/s/{_esc(subdomain)}/manifest.json">
<title>{_esc(shop_name)}</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{ --primary: {_esc(primary_color)}; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{ font-family: 'Inter', sans-serif; background: #ffffff; color: #1c1917; }}
  .top-strip {{ background: #1c1917; color: #fafaf9; text-align: center; font-size: 11px; letter-spacing: 1.4px; text-transform: uppercase; padding: 8px 16px; }}
  .min-nav {{ position: sticky; top: 0; z-index: 100; background: rgba(255,255,255,0.95); backdrop-filter: blur(8px); border-bottom: 1px solid #e7e5e4; padding: 16px 48px; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px; }}
  .min-links {{ display: flex; gap: 22px; font-size: 12px; letter-spacing: 0.9px; text-transform: uppercase; font-weight: 500; align-items: center; }}
  .min-links a, .min-links button {{ text-decoration: none; color: #44403c; background: none; border: none; font: inherit; text-transform: uppercase; letter-spacing: 0.9px; cursor: pointer; }}
  .min-links a:hover, .min-links button:hover {{ color: #1c1917; }}
  .min-logo {{ font-family: 'Playfair Display', serif; font-size: 26px; font-weight: 700; text-decoration: none; color: #1c1917; letter-spacing: 0.5px; }}
  .min-right {{ display: flex; justify-content: flex-end; align-items: center; gap: 14px; }}
  .min-search input {{ border: none; border-bottom: 1px solid #d6d3d1; padding: 6px 8px; font-size: 12.5px; outline: none; width: 170px; background: transparent; }}
  .min-search input:focus {{ border-bottom-color: #1c1917; }}

  /* 50/50 Editorial Split Hero */
  .min-hero {{ max-width: 1280px; margin: 0 auto; display: grid; grid-template-columns: 1fr 1fr; min-height: 440px; border-bottom: 1px solid #e7e5e4; }}
  .min-hero-text {{ padding: 60px 56px; display: flex; flex-direction: column; justify-content: center; background: #fafaf9; }}
  .min-eyebrow {{ font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: #78716c; margin-bottom: 14px; font-weight: 600; }}
  .min-hero-text h1 {{ font-family: 'Playfair Display', serif; font-size: 42px; line-height: 1.15; font-weight: 600; margin-bottom: 16px; color: #1c1917; }}
  .min-hero-text p {{ font-size: 14.5px; color: #57534e; line-height: 1.7; max-width: 440px; margin-bottom: 28px; }}
  .min-cta {{ display: inline-block; width: fit-content; background: #1c1917; color: #fff; padding: 13px 30px; font-size: 12px; letter-spacing: 1.5px; text-transform: uppercase; text-decoration: none; font-weight: 600; }}
  .min-hero-img {{ overflow: hidden; background: #f5f5f4; }}
  .min-hero-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

  .min-wrap {{ max-width: 1280px; margin: 0 auto; padding: 48px 48px; }}
  .min-cat-bar {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; justify-content: space-between; margin-bottom: 34px; border-bottom: 1px solid #e7e5e4; padding-bottom: 18px; }}
  .min-pills {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .min-pill {{ text-decoration: none; font-size: 12px; letter-spacing: 0.5px; padding: 7px 16px; border: 1px solid #d6d3d1; color: #44403c; transition: all 0.15s; }}
  .min-pill:hover, .min-pill.active {{ background: #1c1917; color: #fff; border-color: #1c1917; }}
  .sort-select {{ border: 1px solid #d6d3d1; padding: 7px 12px; font-size: 12px; background: #fff; color: #1c1917; }}
  .active-filter-bar {{ background: #fafaf9; border: 1px solid #e7e5e4; padding: 10px 16px; margin-bottom: 24px; display: flex; justify-content: space-between; font-size: 12.5px; }}
  .clear-filter-link {{ color: #1c1917; font-weight: 600; }}

  .min-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 28px 22px; }}
  .min-card {{ display: flex; flex-direction: column; }}
  .min-img-box {{ position: relative; aspect-ratio: 4 / 5; overflow: hidden; background: #f5f5f4; margin-bottom: 14px; }}
  .min-img-box img {{ width: 100%; height: 100%; object-fit: cover; object-position: center top; cursor: pointer; transition: transform 0.35s ease; }}
  .min-card:hover .min-img-box img {{ transform: scale(1.04); }}
  .min-wish {{ position: absolute; top: 12px; right: 12px; background: rgba(255,255,255,0.9); border: none; width: 32px; height: 32px; cursor: pointer; font-size: 16px; }}
  .min-wish.wished {{ color: #dc2626; }}
  .min-disc {{ position: absolute; top: 12px; left: 12px; background: #1c1917; color: #fff; font-size: 10px; letter-spacing: 1px; padding: 4px 8px; font-weight: 600; }}
  .min-cat {{ font-size: 11px; text-transform: uppercase; letter-spacing: 1px; color: #78716c; margin-bottom: 5px; }}
  .min-info h3 {{ font-family: 'Playfair Display', serif; font-size: 16px; font-weight: 600; margin-bottom: 6px; cursor: pointer; }}
  .min-price-row {{ font-size: 14px; font-weight: 600; margin-bottom: 12px; display: flex; gap: 8px; align-items: center; }}
  .min-btn-row {{ display: flex; gap: 8px; margin-top: auto; }}
  .btn-add-cart {{ flex: 1; background: #1c1917; color: #fff; border: 1px solid #1c1917; padding: 9px 10px; font-size: 11px; letter-spacing: 0.9px; text-transform: uppercase; font-weight: 600; cursor: pointer; }}
  .btn-add-cart:hover {{ background: #44403c; }}
  .btn-add-cart.disabled {{ background: #d6d3d1; border-color: #d6d3d1; color: #78716c; cursor: not-allowed; }}
  .btn-view-detail {{ background: transparent; color: #1c1917; border: 1px solid #d6d3d1; padding: 9px 10px; font-size: 11px; letter-spacing: 0.8px; text-transform: uppercase; font-weight: 600; cursor: pointer; }}
  .btn-view-detail:hover {{ border-color: #1c1917; }}

  .min-outlets {{ background: #fafaf9; border-top: 1px solid #e7e5e4; padding: 54px 0; }}
  .min-outlets-inner {{ max-width: 1280px; margin: 0 auto; padding: 0 48px; }}
  .min-outlets h2 {{ font-family: 'Playfair Display', serif; font-size: 28px; margin-bottom: 24px; }}
  .min-outlet-row {{ display: flex; justify-content: space-between; align-items: center; padding: 18px 0; border-bottom: 1px solid #e7e5e4; gap: 16px; }}
  .min-dir-link {{ text-decoration: none; color: #1c1917; font-size: 12px; font-weight: 600; letter-spacing: 0.8px; text-transform: uppercase; border-bottom: 1px solid #1c1917; padding-bottom: 2px; }}

  footer {{ background: #f5f5f4; color: #1c1917; border-top: 1px solid #e7e5e4; padding: 54px 48px 24px; }}
  .min-foot-grid {{ max-width: 1280px; margin: 0 auto; display: grid; grid-template-columns: 1.6fr 1fr 1fr; gap: 40px; }}
  .min-nl {{ display: flex; gap: 8px; margin-top: 12px; }}
  .min-nl input {{ flex: 1; padding: 10px 12px; border: 1px solid #d6d3d1; background: #fff; font-size: 13px; }}
  .min-nl button {{ background: #1c1917; color: #fff; border: none; padding: 10px 20px; font-size: 11.5px; letter-spacing: 1px; text-transform: uppercase; cursor: pointer; }}
  .min-foot-bottom {{ max-width: 1280px; margin: 36px auto 0; padding-top: 18px; border-top: 1px solid #e7e5e4; font-size: 12px; color: #78716c; text-align: center; }}

  {overlay_css}
  .count-badge {{ background: #1c1917; color: #fff; }}
  @media (max-width: 1024px) {{ .min-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (max-width: 900px) {{ .min-hero, .min-foot-grid {{ grid-template-columns: 1fr; }} .min-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }} .min-nav {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; padding: 12px 14px; gap: 10px; }} .min-brand {{ font-size: 18px; white-space: nowrap; text-align: left; }} .min-links {{ display: none; }} .min-actions {{ gap: 10px; }} .min-search {{ display: none; }} .min-wrap, .min-outlets-inner {{ padding: 20px 14px; }} }}
</style>
</head>
<body>
  <div class="top-strip">Complimentary Delivery on Orders ৳{free_ship_threshold:.0f}+ • Standard Shipping ৳{shipping_fee:.0f}</div>
  <header class="min-nav">
    <nav class="min-links">
      <a href="#products-section">Collection</a>
      <a href="#outlets-section">Boutiques</a>
      <button type="button" id="open-track-btn">Track Order</button>
    </nav>
    <a href="/s/{_esc(subdomain)}" class="min-logo">{_esc(shop_name)}</a>
    <div class="min-right">
      <form class="min-search" method="GET" action="/s/{_esc(subdomain)}">
        <input type="text" name="q" value="{_esc(query)}" placeholder="Search...">
      </form>
      <button type="button" class="icon-btn" id="open-wishlist-btn" title="Wishlist">♡ <span class="count-badge" id="wishlist-count">0</span></button>
      <button type="button" class="icon-btn" id="open-cart-btn" title="Bag">{bag_svg} <span class="count-badge" id="cart-count">0</span></button>
    </div>
  </header>

  <section class="min-hero">
    <div class="min-hero-text">
      <div class="min-eyebrow">Curated Edition • {_esc(shop_name)}</div>
      <h1>{_esc(hero_title)}</h1>
      <p>{_esc(hero_subtitle)}</p>
      <a href="#products-section" class="min-cta">Explore Collection</a>
    </div>
    <div class="min-hero-img"><img src="{_esc(banner_url)}" alt="Editorial Banner"></div>
  </section>

  <main class="min-wrap" id="products-section">
    <div class="min-cat-bar" id="categories-section">
      <div class="min-pills">{cat_pills}</div>
      <form method="GET" action="/s/{_esc(subdomain)}">
        {f'<input type="hidden" name="q" value="{_esc(query)}">' if query else ''}
        {f'<input type="hidden" name="category" value="{_esc(category)}">' if category else ''}
        <select name="sort" class="sort-select" onchange="this.form.submit()">{sort_options_html}</select>
      </form>
    </div>
    {active_filter_banner}
    <div class="min-grid">{cards_html}</div>
  </main>

  <section class="min-outlets" id="outlets-section">
    <div class="min-outlets-inner">
      <h2>Our Boutiques &amp; Studios</h2>
      {outlets_rows}
    </div>
  </section>

  <footer>
    <div class="min-foot-grid">
      <div>
        <div class="min-logo" style="font-size:22px;">{_esc(shop_name)}</div>
        <p style="font-size:13px;color:#57534e;margin-top:8px;">Receive private previews and new release announcements.</p>
        <form class="min-nl" id="newsletter-form">
          <input type="email" id="newsletter-email" placeholder="Email address" required>
          <button type="submit">Join</button>
        </form>
      </div>
      <div>
        <h4 style="font-size:12px;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;">Client Care</h4>
        <div style="display:flex;flex-direction:column;gap:8px;font-size:13px;">
          <a href="#products-section" style="color:#57534e;text-decoration:none;">Shop All</a>
          <a href="#outlets-section" style="color:#57534e;text-decoration:none;">Boutiques</a>
          <a href="#" id="footer-track-link" style="color:#57534e;text-decoration:none;">Track Order</a>
        </div>
      </div>
      <div>
        <h4 style="font-size:12px;text-transform:uppercase;letter-spacing:1px;margin-bottom:12px;">Contact</h4>
        <p style="font-size:13px;color:#57534e;">✉️ {_esc(contact_email)}</p>
      </div>
    </div>
    <div class="min-foot-bottom">{_esc(footer_text)}</div>
  </footer>
  {overlays_js}
</body>
</html>"""

    # ==========================================================================
    # THEME 3: MODERN DARK TECH STUDIO ('dark')
    # ==========================================================================
    if theme == "dark":
        neon = "#38bdf8" if primary_color.lower() in ("#ffe000", "#ffffff", "#000000") else primary_color
        cat_chips = f'<a href="/s/{_esc(subdomain)}" class="dk-chip{" active" if not category else ""}"><span class="dk-dot"></span> All Gear ({len(products)})</a>'
        for c in categories:
            c_name = c.get("name", "") if isinstance(c, dict) else str(c)
            if not c_name:
                continue
            rc = sum(1 for p in products if (p.get("category") or "").strip().lower() == c_name.strip().lower())
            is_act = " active" if category.lower() == c_name.lower() else ""
            cat_chips += f'<a href="/s/{_esc(subdomain)}?category={quote_plus(c_name)}" class="dk-chip{is_act}"><span class="dk-dot"></span> {_esc(c_name)}{f" ({rc})" if rc else ""}</a>'

        dk_cards = ""
        for idx, p in enumerate(visible_products):
            pid = p.get("id") or f"prod-{idx}"
            name = p.get("name", "Product")
            price_val = float(p.get("price") or 0)
            old_val = float(p.get("old_price")) if p.get("old_price") not in (None, "") else None
            stock_val = int(p.get("stock", 10)) if p.get("stock") not in (None, "") else 10
            disc = calculate_discount_percent(price_val, old_val)
            old_html = f'<span class="old-price">৳{old_val:.2f}</span>' if old_val is not None else ""
            disc_html = f'<span class="dk-disc">-{disc}%</span>' if disc > 0 else ""
            btn_html = (
                '<button type="button" class="btn-add-cart disabled" disabled>Out of Stock</button>'
                if stock_val <= 0
                else f'<button type="button" class="btn-add-cart" data-add-cart="{_esc(pid)}">+ Add</button>'
            )
            dk_cards += f"""
            <div class="dk-card">
                <div class="dk-img">
                    <button type="button" class="dk-wish" data-wishlist="{_esc(pid)}">&#9825;</button>
                    {disc_html}
                    <img src="{_esc(p.get('image_url'))}" alt="{_esc(name)}" data-open-detail="{_esc(pid)}">
                </div>
                <div class="dk-body">
                    <div class="dk-meta"><span>{_esc(p.get('category') or 'Featured')}</span><span class="dk-stock">{"OUT" if stock_val <= 0 else f"QTY {stock_val}"}</span></div>
                    <h3 data-open-detail="{_esc(pid)}">{_esc(name)}</h3>
                    <div class="dk-price"><span>৳{price_val:.2f}</span> {old_html}</div>
                    <div class="dk-actions">
                        {btn_html}
                        <button type="button" class="btn-view-detail" data-open-detail="{_esc(pid)}">Specs</button>
                    </div>
                </div>
            </div>"""
        if not dk_cards:
            dk_cards = "<p style='grid-column:1/-1;text-align:center;color:#94a3b8;padding:40px;'>No products available right now.</p>"

        dk_outlets = ""
        for o in outlets:
            maps_url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(o.get('address') or o.get('name', ''))}"
            dk_outlets += f"""
            <div class="dk-outlet">
                <h4>{_esc(o.get('name'))}</h4>
                <p><strong style="color:#cbd5e1;">Address:</strong> {_esc(o.get('address'))}</p>
                <p><strong style="color:#cbd5e1;">Phone:</strong> {_esc(o.get('phone'))}</p>
                <a href="{maps_url}" target="_blank" rel="noopener" class="dk-nav-btn">Navigate ↗</a>
            </div>"""

        overlay_css = _shared_overlay_css("#0f172a", "#1e293b", "#f8fafc", "#1e293b", "#f8fafc", neon, "#020617", "1px solid #1e293b")
        overlays_js = _shared_overlays_and_script(products_json, shop_meta_json, "#0f172a", "#1e293b", "#f8fafc", "#94a3b8", "#1e293b", "#f8fafc", neon, "#020617", "1px solid #1e293b")

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="theme-color" content="{_esc(primary_color)}">
<link rel="manifest" href="/s/{_esc(subdomain)}/manifest.json">
<title>{_esc(shop_name)}</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{ --primary: {_esc(primary_color)}; --neon: {_esc(neon)}; }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{ font-family: 'Inter', sans-serif; background: #060913; color: #f8fafc; }}
  .dk-nav-wrap {{ position: sticky; top: 12px; z-index: 100; padding: 0 28px; margin-top: 12px; }}
  .dk-nav {{ max-width: 1240px; margin: 0 auto; background: rgba(6,9,19,0.95); backdrop-filter: blur(18px); border: 1px solid rgba(148,163,184,0.22); border-radius: 16px; padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; gap: 18px; box-shadow: 0 12px 32px rgba(0,0,0,0.45); }}
  .dk-logo {{ font-family: 'Space Grotesk', sans-serif; font-size: 22px; font-weight: 700; color: #fff; text-decoration: none; display: flex; align-items: center; gap: 8px; }}
  .dk-logo-dot {{ width: 10px; height: 10px; border-radius: 50%; background: var(--neon); box-shadow: 0 0 12px var(--neon); }}
  .dk-links {{ display: flex; gap: 20px; font-size: 13px; font-weight: 500; }}
  .dk-links a, .dk-links button {{ color: #cbd5e1; text-decoration: none; background: none; border: none; font: inherit; cursor: pointer; }}
  .dk-links a:hover, .dk-links button:hover {{ color: var(--neon); }}
  .dk-search input {{ background: rgba(30,41,59,0.9); border: 1px solid #334155; color: #fff; padding: 8px 16px; border-radius: 10px; font-size: 13px; width: 230px; outline: none; }}
  .dk-search input:focus {{ border-color: var(--neon); }}

  /* Asymmetric Glowing Bento Hero */
  .dk-hero {{ max-width: 1240px; margin: 26px auto 0; padding: 0 28px; }}
  .dk-hero-box {{ position: relative; border-radius: 22px; background: radial-gradient(circle at 80% 20%, rgba(56,189,248,0.18), transparent 50%), #0f172a; border: 1px solid rgba(148,163,184,0.16); padding: 42px; display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 36px; align-items: center; overflow: hidden; }}
  .dk-badge-pill {{ display: inline-flex; align-items: center; gap: 8px; background: rgba(56,189,248,0.12); color: var(--neon); border: 1px solid rgba(56,189,248,0.3); padding: 5px 14px; border-radius: 999px; font-size: 11.5px; font-weight: 600; margin-bottom: 16px; }}
  .dk-hero-box h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 42px; line-height: 1.12; margin-bottom: 14px; }}
  .dk-hero-box p {{ color: #94a3b8; font-size: 14.5px; line-height: 1.65; margin-bottom: 24px; max-width: 480px; }}
  .dk-cta {{ display: inline-block; background: var(--neon); color: #020617; padding: 12px 26px; border-radius: 10px; font-weight: 700; font-size: 13.5px; text-decoration: none; box-shadow: 0 0 24px rgba(56,189,248,0.35); }}
  .dk-stats {{ display: flex; gap: 16px; margin-top: 26px; flex-wrap: wrap; }}
  .dk-stat {{ background: rgba(2,6,23,0.6); border: 1px solid #1e293b; border-radius: 10px; padding: 10px 14px; font-size: 12px; color: #cbd5e1; }}
  .dk-hero-visual {{ border-radius: 16px; overflow: hidden; border: 1px solid rgba(148,163,184,0.2); height: 320px; }}
  .dk-hero-visual img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

  .dk-container {{ max-width: 1240px; margin: 0 auto; padding: 40px 28px; }}
  .dk-toolbar {{ display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; margin-bottom: 26px; }}
  .dk-chips {{ display: flex; gap: 10px; flex-wrap: wrap; }}
  .dk-chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 15px; border-radius: 10px; background: #0f172a; border: 1px solid #1e293b; color: #cbd5e1; text-decoration: none; font-size: 12.5px; font-weight: 600; transition: all 0.15s; }}
  .dk-chip:hover, .dk-chip.active {{ border-color: var(--neon); color: #fff; box-shadow: 0 0 14px rgba(56,189,248,0.2); }}
  .dk-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--neon); }}
  .sort-select {{ background: #0f172a; color: #f8fafc; border: 1px solid #334155; padding: 8px 14px; border-radius: 10px; font-size: 12.5px; }}
  .active-filter-bar {{ background: #0f172a; border: 1px solid #334155; padding: 10px 16px; border-radius: 10px; margin-bottom: 20px; display: flex; justify-content: space-between; font-size: 13px; }}
  .clear-filter-link {{ color: var(--neon); text-decoration: none; font-weight: 600; }}

  .dk-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 22px; }}
  .dk-card {{ background: #0f172a; border: 1px solid rgba(148,163,184,0.15); border-radius: 16px; overflow: hidden; display: flex; flex-direction: column; transition: transform 0.18s, border-color 0.18s; }}
  .dk-card:hover {{ transform: translateY(-4px); border-color: var(--neon); }}
  .dk-img {{ position: relative; height: 230px; background: #1e293b; overflow: hidden; }}
  .dk-img::after {{ content: ''; position: absolute; inset: auto 0 0 0; height: 48px; background: linear-gradient(transparent, rgba(15,23,42,0.75)); pointer-events: none; }}
  .dk-img img {{ width: 100%; height: 100%; object-fit: cover; object-position: center top; cursor: pointer; display: block; }}
  .dk-wish {{ position: absolute; top: 10px; right: 10px; width: 32px; height: 32px; border-radius: 10px; background: rgba(2,6,23,0.75); color: #fff; border: 1px solid #334155; cursor: pointer; font-size: 16px; }}
  .dk-wish.wished {{ color: #fb7185; border-color: #fb7185; }}
  .dk-disc {{ position: absolute; top: 10px; left: 10px; background: var(--neon); color: #020617; font-size: 11px; font-weight: 800; padding: 3px 9px; border-radius: 8px; }}
  .dk-body {{ padding: 16px; display: flex; flex-direction: column; flex: 1; }}
  .dk-meta {{ display: flex; justify-content: space-between; font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px; }}
  .dk-stock {{ color: var(--neon); font-weight: 700; }}
  .dk-body h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 16px; margin-bottom: 8px; cursor: pointer; }}
  .dk-price {{ font-size: 18px; font-weight: 700; color: #fff; display: flex; gap: 8px; align-items: center; margin-bottom: 14px; }}
  .dk-actions {{ display: flex; gap: 8px; margin-top: auto; }}
  .btn-add-cart {{ flex: 1; background: var(--neon); color: #020617; border: none; padding: 9px 12px; border-radius: 9px; font-weight: 700; font-size: 12.5px; cursor: pointer; }}
  .btn-add-cart.disabled {{ background: #334155; color: #94a3b8; cursor: not-allowed; }}
  .btn-view-detail {{ background: rgba(148,163,184,0.12); color: #e2e8f0; border: 1px solid #334155; padding: 9px 14px; border-radius: 9px; font-size: 12px; font-weight: 600; cursor: pointer; }}

  .dk-outlets-sec {{ max-width: 1240px; margin: 10px auto 50px; padding: 0 28px; }}
  .dk-outlets-sec h2 {{ font-family: 'Space Grotesk', sans-serif; font-size: 24px; margin-bottom: 18px; }}
  .dk-outlets-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }}
  .dk-outlet {{ background: #0f172a; border: 1px solid #1e293b; border-left: 3px solid var(--neon); border-radius: 12px; padding: 20px; }}
  .dk-outlet h4 {{ font-size: 16px; margin-bottom: 8px; }}
  .dk-outlet p {{ font-size: 13px; color: #94a3b8; margin-bottom: 6px; }}
  .dk-nav-btn {{ display: inline-block; margin-top: 8px; color: var(--neon); text-decoration: none; font-size: 12.5px; font-weight: 700; }}

  footer {{ background: #020617; border-top: 1px solid #1e293b; padding: 48px 28px 24px; }}
  .dk-foot {{ max-width: 1240px; margin: 0 auto; display: grid; grid-template-columns: 1.6fr 1fr 1fr; gap: 36px; }}
  .dk-nl {{ display: flex; gap: 8px; margin-top: 12px; }}
  .dk-nl input {{ flex: 1; padding: 10px 14px; border-radius: 10px; border: 1px solid #334155; background: #0f172a; color: #fff; font-size: 13px; }}
  .dk-nl button {{ background: var(--neon); color: #020617; border: none; padding: 10px 18px; border-radius: 10px; font-weight: 700; font-size: 12px; cursor: pointer; }}
  .dk-foot-bottom {{ max-width: 1240px; margin: 32px auto 0; padding-top: 18px; border-top: 1px solid #1e293b; text-align: center; font-size: 12px; color: #64748b; }}

  {overlay_css}
  .count-badge {{ background: var(--neon); color: #020617; }}
  @media (max-width: 860px) {{ .dk-hero-box, .dk-foot {{ grid-template-columns: 1fr; }} .dk-links {{ display: none; }} }}
</style>
</head>
<body>
  <div class="dk-nav-wrap">
    <header class="dk-nav">
      <a href="/s/{_esc(subdomain)}" class="dk-logo"><span class="dk-logo-dot"></span>{_esc(shop_name)}</a>
      <nav class="dk-links">
        <a href="#products-section">Catalog</a>
        <a href="#outlets-section">Hubs</a>
        <button type="button" id="open-track-btn">Track Order</button>
      </nav>
      <div style="display:flex;align-items:center;gap:12px;">
        <form class="dk-search" method="GET" action="/s/{_esc(subdomain)}">
          <input type="text" name="q" value="{_esc(query)}" placeholder="Search catalog...">
        </form>
        <button type="button" class="icon-btn" id="open-wishlist-btn" title="Wishlist">♡ <span class="count-badge" id="wishlist-count">0</span></button>
        <button type="button" class="icon-btn" id="open-cart-btn" title="Cart">{bag_svg} <span class="count-badge" id="cart-count">0</span></button>
      </div>
    </header>
  </div>

  <section class="dk-hero">
    <div class="dk-hero-box">
      <div>
        <div class="dk-badge-pill"><span class="dk-dot"></span> NEXT-GEN STOREFRONT • LIVE</div>
        <h1>{_esc(hero_title)}</h1>
        <p>{_esc(hero_subtitle)}</p>
        <a href="#products-section" class="dk-cta">Explore Drops →</a>
        <div class="dk-stats">
          <div class="dk-stat"><strong style="color:var(--neon);">FREE</strong> Delivery ৳{free_ship_threshold:.0f}+</div>
          <div class="dk-stat"><strong style="color:var(--neon);">{len(products)}</strong> Live Items</div>
          <div class="dk-stat"><strong style="color:var(--neon);">COD</strong> Available</div>
        </div>
      </div>
      <div class="dk-hero-visual"><img src="{_esc(banner_url)}" alt="Tech Banner"></div>
    </div>
  </section>

  <main class="dk-container" id="products-section">
    <div class="dk-toolbar" id="categories-section">
      <div class="dk-chips">{cat_chips}</div>
      <form method="GET" action="/s/{_esc(subdomain)}">
        {f'<input type="hidden" name="q" value="{_esc(query)}">' if query else ''}
        {f'<input type="hidden" name="category" value="{_esc(category)}">' if category else ''}
        <select name="sort" class="sort-select" onchange="this.form.submit()">{sort_options_html}</select>
      </form>
    </div>
    {active_filter_banner}
    <div class="dk-grid">{dk_cards}</div>
  </main>

  <section class="dk-outlets-sec" id="outlets-section">
    <h2>Physical Hubs &amp; Outlets</h2>
    <div class="dk-outlets-grid">{dk_outlets}</div>
  </section>

  <footer>
    <div class="dk-foot">
      <div>
        <div class="dk-logo" style="margin-bottom:8px;"><span class="dk-logo-dot"></span>{_esc(shop_name)}</div>
        <p style="font-size:13px;color:#94a3b8;">Get early access to limited drops &amp; exclusive codes.</p>
        <form class="dk-nl" id="newsletter-form">
          <input type="email" id="newsletter-email" placeholder="you@domain.com" required>
          <button type="submit">Subscribe</button>
        </form>
      </div>
      <div>
        <h4 style="font-size:13px;margin-bottom:12px;">Navigation</h4>
        <div style="display:flex;flex-direction:column;gap:8px;font-size:13px;">
          <a href="#products-section" style="color:#94a3b8;text-decoration:none;">All Products</a>
          <a href="#outlets-section" style="color:#94a3b8;text-decoration:none;">Outlets</a>
          <a href="#" id="footer-track-link" style="color:#94a3b8;text-decoration:none;">Track Order</a>
        </div>
      </div>
      <div>
        <h4 style="font-size:13px;margin-bottom:12px;">Support</h4>
        <p style="font-size:13px;color:#94a3b8;margin-bottom:8px;">Email: {_esc(contact_email)}</p>
        <p style="font-size:13px;color:#94a3b8;">Free shipping on ৳{free_ship_threshold:.0f}+ (Std: ৳{shipping_fee:.0f})</p>
      </div>
    </div>
    <div class="dk-foot-bottom">{_esc(footer_text)}</div>
  </footer>
  {overlays_js}
</body>
</html>"""

    # ==========================================================================
    # THEME 1: BOLD STREETWEAR DROP ('stolen' — default)
    # ==========================================================================
    products_html = ""
    for idx, p in enumerate(visible_products):
        pid = p.get("id") or f"prod-{idx}"
        name = p.get("name", "Product")
        price_val = float(p.get("price") or 0)
        old_val = float(p.get("old_price")) if p.get("old_price") not in (None, "") else None
        stock_val = int(p.get("stock", 10)) if p.get("stock") not in (None, "") else 10
        discount_pct = calculate_discount_percent(price_val, old_val)

        badge_html = f'<div class="badge">{_esc(p.get("badge"))}</div>' if p.get("badge") else ""
        discount_pill = f'<div class="discount-pill">-{discount_pct}%</div>' if discount_pct > 0 else ""
        old_price_html = f'<span class="old-price">৳{old_val:.2f}</span>' if old_val is not None else ""

        if stock_val <= 0:
            stock_html = '<span class="stock-tag stock-out">Out of Stock</span>'
            cart_btn_html = '<button type="button" class="btn-add-cart disabled" disabled>Out of Stock</button>'
        elif stock_val <= 5:
            stock_html = f'<span class="stock-tag stock-low">Only {stock_val} left</span>'
            cart_btn_html = f'<button type="button" class="btn-add-cart" data-add-cart="{_esc(pid)}">+ Add to Cart</button>'
        else:
            stock_html = f'<span class="stock-tag stock-ok">In Stock ({stock_val})</span>'
            cart_btn_html = f'<button type="button" class="btn-add-cart" data-add-cart="{_esc(pid)}">+ Add to Cart</button>'

        cat_label = f'<span class="prod-meta">{_esc(p.get("category"))}</span>' if p.get("category") else ""
        r_info = calculate_product_rating(reviews_by_product.get(pid, []))
        if r_info["count"] > 0:
            filled = int(round(r_info["average"]))
            stars_html = f'{"★" * filled}{"☆" * (5 - filled)} <span style="color:#666;font-size:11px;">{r_info["average"]} ({r_info["count"]})</span>'
        else:
            stars_html = '★★★★★ <span style="color:#666;font-size:11px;">New</span>'

        products_html += f"""
            <div class="product-card" data-product-id="{_esc(pid)}" data-category="{_esc(p.get('category', ''))}">
                <div class="card-image-wrap">
                    <button type="button" class="heart-icon" data-wishlist="{_esc(pid)}" title="Add to Wishlist">&#9825;</button>
                    {discount_pill}
                    <img src="{_esc(p.get('image_url'))}" alt="{_esc(name)}" data-open-detail="{_esc(pid)}" style="cursor:pointer;">
                    {badge_html}
                </div>
                <div class="card-details">
                    <div class="card-top-meta">{cat_label}{stock_html}</div>
                    <h3 data-open-detail="{_esc(pid)}" style="cursor:pointer;">{_esc(name)}</h3>
                    <div class="stars">{stars_html}</div>
                    <div class="price-wrap">
                        <span class="price">৳{price_val:.2f}</span>
                        {old_price_html}
                    </div>
                    <div class="card-actions">
                        {cart_btn_html}
                        <button type="button" class="btn-view-detail" data-open-detail="{_esc(pid)}">Details</button>
                    </div>
                </div>
            </div>
        """

    if not products_html:
        if query or category:
            products_html = (
                f"<div class='empty-state'><p>No products matched your filter.</p>"
                f"<a href='/s/{_esc(subdomain)}' class='btn-reset'>Reset Filters</a></div>"
            )
        else:
            products_html = "<p style='text-align:center;width:100%;'>No products available right now.</p>"

    cats_html = ""
    if categories:
        all_active = " cat-active" if not category else ""
        cats_html += f"""
        <a href="/s/{_esc(subdomain)}" class="cat-card{all_active}" style="text-decoration:none;color:inherit;">
            <div class="cat-all-icon">✨</div>
            <h4>All Products</h4>
            <p>{len(products)} Items</p>
        </a>"""
    for c in categories:
        if isinstance(c, dict):
            c_name = c.get("name", "")
            c_img = c.get("image") or c.get("image_url") or "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop"
            if "photo-1628036987140-5e589e4722de" in c_img:
                c_img = "https://images.unsplash.com/photo-1542272604-787c3835535d?q=80&w=200&auto=format&fit=crop"
            real_count = sum(1 for p in products if (p.get("category") or "").strip().lower() == c_name.strip().lower())
            c_count = f"{real_count} Products" if real_count > 0 else (c.get("count") or "Browse")
        else:
            c_name = str(c)
            c_img = "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop"
            real_count = sum(1 for p in products if (p.get("category") or "").strip().lower() == c_name.strip().lower())
            c_count = f"{real_count} Products" if real_count > 0 else "Browse"
        if not c_name:
            continue
        is_active = " cat-active" if category.lower() == c_name.lower() else ""
        cat_href = f"/s/{_esc(subdomain)}?category={quote_plus(c_name)}"
        cats_html += f"""
        <a href="{cat_href}" class="cat-card{is_active}" style="text-decoration:none;color:inherit;">
            <img src="{_esc(c_img)}" alt="{_esc(c_name)}" onerror="this.onerror=null;this.src='https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?q=80&w=200&auto=format&fit=crop';">
            <h4>{_esc(c_name)}</h4>
            <p>{_esc(c_count)}</p>
        </a>"""

    outlets_html = ""
    for o in outlets:
        o_name = o.get("name", "Outlet")
        o_addr = o.get("address", "")
        o_phone = o.get("phone", "")
        maps_url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(o_addr or o_name)}"
        outlets_html += f"""
        <div class="outlet-card">
            <h4>{_esc(o_name)}</h4>
            <p>📍 {_esc(o_addr)}</p>
            <p>📞 {_esc(o_phone)}</p>
            <a href="{maps_url}" target="_blank" rel="noopener" class="btn-directions" style="display:inline-block;text-decoration:none;">Get Directions ↗</a>
        </div>"""

    overlay_css = _shared_overlay_css("#ffffff", "#f3f4f6", "#111111", "#ffffff", "#111111", primary_color or "#ffe000", "#111111", "1px solid rgba(0,0,0,0.08)")
    overlays_js = _shared_overlays_and_script(products_json, shop_meta_json, "#ffffff", "#f3f4f6", "#111111", "#666666", "#ffffff", "#111111", primary_color or "#ffe000", "#111111", "1px solid rgba(0,0,0,0.08)")

    return f"""<!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="theme-color" content="{_esc(primary_color)}">
        <link rel="manifest" href="/s/{_esc(subdomain)}/manifest.json">
        <title>{_esc(shop_name)}</title>
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {{ --primary: {_esc(primary_color)}; --text-dark: #111; --text-muted: #666; }}
            * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Poppins', sans-serif; }}
            html {{ scroll-behavior: smooth; }}
            body {{ background-color: #f9f9f9; color: #111; }}
            .navbar {{ background-color: var(--primary); color: #111; padding: 12px 40px; display: flex; align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 100; gap: 20px; flex-wrap: wrap; }}
            .navbar-left {{ display: flex; align-items: center; gap: 28px; }}
            .logo {{ font-size: 26px; font-weight: 800; letter-spacing: -0.5px; text-decoration: none; color: #111; }}
            .nav-links {{ display: flex; gap: 18px; font-weight: 600; font-size: 14px; }}
            .nav-links a, .nav-links button {{ text-decoration: none; color: #111; background: none; border: none; font: inherit; cursor: pointer; }}
            .navbar-center {{ flex: 1; display: flex; justify-content: center; min-width: 220px; }}
            .search-form {{ width: 100%; max-width: 480px; display: flex; position: relative; }}
            .search-bar {{ width: 100%; padding: 10px 44px 10px 18px; border-radius: 50px; border: none; outline: none; font-size: 13px; background: #fff; color: #111; }}
            .search-submit {{ position: absolute; right: 6px; top: 50%; transform: translateY(-50%); background: transparent; border: none; font-size: 16px; cursor: pointer; padding: 4px 10px; }}
            .navbar-right {{ display: flex; gap: 16px; align-items: center; }}

            .banner-container {{ padding: 20px 40px; max-width: 1280px; margin: 0 auto; }}
            .hero-wrap {{ position: relative; border-radius: 14px; overflow: hidden; }}
            .banner {{ width: 100%; display: block; object-fit: cover; height: 320px; }}
            .hero-overlay {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0.15) 70%); display: flex; flex-direction: column; justify-content: center; padding: 36px; color: #fff; }}
            .hero-overlay h1 {{ font-size: 34px; font-weight: 800; max-width: 580px; line-height: 1.2; margin-bottom: 10px; }}
            .hero-overlay p {{ font-size: 15px; opacity: 0.92; max-width: 480px; margin-bottom: 18px; }}
            .hero-cta {{ display: inline-block; width: fit-content; background: var(--primary); color: #111; padding: 10px 24px; border-radius: 50px; font-weight: 700; font-size: 13px; text-decoration: none; }}

            .container {{ max-width: 1280px; margin: 0 auto; padding: 20px 40px; }}
            .section-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; gap: 12px; flex-wrap: wrap; }}
            .section-title {{ font-size: 22px; font-weight: 700; }}
            .sort-select {{ padding: 8px 14px; border-radius: 8px; border: 1px solid #cbd5e1; background: #fff; color: #111; font-size: 13px; cursor: pointer; }}
            .active-filter-bar {{ background: #fff; border: 1px solid rgba(0,0,0,0.06); padding: 10px 16px; border-radius: 8px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: center; font-size: 13px; }}
            .clear-filter-link {{ color: #ef4444; text-decoration: none; font-weight: 600; }}

            .categories-wrap {{ display: flex; gap: 16px; overflow-x: auto; padding-bottom: 10px; margin-bottom: 34px; }}
            .cat-card {{ background: #fff; border: 1px solid rgba(0,0,0,0.06); border-radius: 10px; overflow: hidden; min-width: 150px; text-align: center; box-shadow: 0 2px 6px rgba(0,0,0,0.04); flex-shrink: 0; transition: transform 0.15s; }}
            .cat-card:hover {{ transform: translateY(-3px); }}
            .cat-card.cat-active {{ border: 2px solid var(--primary); }}
            .cat-card img {{ width: 100%; height: 125px; object-fit: cover; background: #e0e0e0; display: block; }}
            .cat-all-icon {{ width: 100%; height: 125px; display: flex; align-items: center; justify-content: center; font-size: 40px; background: #f3f4f6; }}
            .cat-card h4 {{ font-size: 13px; padding: 10px 8px 3px; }}
            .cat-card p {{ font-size: 11px; color: #666; padding-bottom: 10px; }}

            .products-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 22px; margin-bottom: 50px; }}
            .product-card {{ background: #fff; border: 1px solid rgba(0,0,0,0.06); border-radius: 12px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.05); display: flex; flex-direction: column; transition: transform 0.15s; }}
            .product-card:hover {{ transform: translateY(-3px); }}
            .card-image-wrap {{ position: relative; background: #f3f4f6; }}
            .card-image-wrap img {{ width: 100%; height: 240px; object-fit: cover; display: block; }}
            .heart-icon {{ position: absolute; top: 10px; right: 10px; background: rgba(255,255,255,0.92); color: #111; border: none; width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; cursor: pointer; box-shadow: 0 2px 6px rgba(0,0,0,0.12); z-index: 2; }}
            .heart-icon.wished {{ color: #ef4444; }}
            .discount-pill {{ position: absolute; top: 10px; left: 10px; background: #ef4444; color: #fff; font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 6px; z-index: 2; }}
            .badge {{ position: absolute; bottom: 10px; right: 10px; background: var(--primary); color: #000; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 4px; text-transform: uppercase; z-index: 2; }}
            .card-details {{ padding: 14px; display: flex; flex-direction: column; flex: 1; }}
            .card-top-meta {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; min-height: 20px; }}
            .prod-meta {{ font-size: 11px; color: #666; font-weight: 500; }}
            .card-details h3 {{ font-size: 14px; font-weight: 600; margin-bottom: 4px; color: #111; }}
            .stars {{ color: #facc15; font-size: 13px; margin-bottom: 8px; letter-spacing: 1px; }}
            .price-wrap {{ display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }}
            .price {{ font-size: 17px; font-weight: 700; color: #111; }}
            .card-actions {{ display: flex; gap: 8px; margin-top: auto; }}
            .btn-add-cart {{ flex: 1; background: var(--primary); color: #111; border: none; padding: 9px 12px; border-radius: 8px; font-weight: 600; font-size: 12px; cursor: pointer; }}
            .btn-add-cart.disabled {{ background: #94a3b8; color: #fff; cursor: not-allowed; }}
            .btn-view-detail {{ background: #f3f4f6; color: #111; border: 1px solid rgba(0,0,0,0.06); padding: 9px 12px; border-radius: 8px; font-weight: 600; font-size: 12px; cursor: pointer; }}
            .empty-state {{ grid-column: 1 / -1; text-align: center; padding: 40px 20px; background: #fff; border-radius: 12px; }}
            .btn-reset {{ display: inline-block; margin-top: 12px; background: var(--primary); color: #111; padding: 8px 18px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 13px; }}

            .outlets-section {{ background-color: #fefce8; border-top: 4px solid var(--primary); padding: 52px 40px; text-align: center; }}
            .outlets-section h2 {{ font-size: 26px; font-weight: 700; margin-bottom: 24px; color: #111; }}
            .outlets-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; max-width: 1200px; margin: 0 auto; }}
            .outlet-card {{ background: #fff; color: #111; padding: 22px; border-radius: 12px; text-align: left; border: 1px solid rgba(0,0,0,0.06); box-shadow: 0 5px 15px rgba(0,0,0,0.06); }}
            .outlet-card h4 {{ font-size: 16px; font-weight: 600; margin-bottom: 12px; }}
            .outlet-card p {{ font-size: 13px; color: #666; margin-bottom: 8px; }}
            .btn-directions {{ background: #d97706; color: white; border: none; padding: 9px 18px; border-radius: 50px; font-weight: 600; cursor: pointer; margin-top: 8px; font-size: 12px; }}

            footer {{ background-color: #1e1b4b; color: white; padding: 50px 40px 20px; }}
            .footer-grid {{ max-width: 1200px; margin: 0 auto; display: grid; grid-template-columns: 2fr 1fr 1fr; gap: 40px; }}
            .footer-logo {{ font-size: 28px; font-weight: 800; margin-bottom: 14px; }}
            .newsletter {{ display: flex; gap: 8px; margin-top: 10px; }}
            .newsletter input {{ flex: 1; padding: 10px 16px; border-radius: 50px; border: none; outline: none; font-size: 13px; }}
            .newsletter button {{ background: #d97706; border: none; color: white; padding: 10px 18px; border-radius: 50px; font-size: 12px; font-weight: 600; cursor: pointer; }}
            .footer-col h4 {{ font-size: 15px; font-weight: 600; margin-bottom: 14px; }}
            .footer-col ul {{ list-style: none; }}
            .footer-col ul li {{ font-size: 13px; color: #cbd5e1; margin-bottom: 10px; }}
            .footer-bottom {{ text-align: center; border-top: 1px solid rgba(255,255,255,0.1); margin-top: 40px; padding-top: 18px; font-size: 12px; color: #94a3b8; }}

            {overlay_css}
            @media (max-width: 768px) {{ .navbar, .container, .banner-container, .outlets-section, footer {{ padding-left: 14px; padding-right: 14px; }} .navbar {{ gap: 10px; }} .navbar-left {{ gap: 12px; }} .nav-links {{ display: none; }} .navbar-center {{ order: 3; flex: 1 0 100%; min-width: 0; }} .footer-grid {{ grid-template-columns: 1fr; }} }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <div class="navbar-left">
                <a href="/s/{_esc(subdomain)}" class="logo">{_esc(shop_name)}</a>
                <div class="nav-links">
                    <a href="#products-section">Shop</a>
                    <a href="#categories-section">Categories</a>
                    <a href="#outlets-section">Outlets</a>
                    <button type="button" id="open-track-btn">Track Order</button>
                </div>
            </div>
            <div class="navbar-center">
                <form class="search-form" method="GET" action="/s/{_esc(subdomain)}">
                    <input type="text" name="q" class="search-bar" value="{_esc(query)}" placeholder="Search products, brands, categories...">
                    {f'<input type="hidden" name="category" value="{_esc(category)}">' if category else ''}
                    {f'<input type="hidden" name="sort" value="{_esc(sort)}">' if sort != 'default' else ''}
                    <button type="submit" class="search-submit" title="Search">🔍</button>
                </form>
            </div>
            <div class="navbar-right">
                <button type="button" class="icon-btn" id="open-wishlist-btn" title="Wishlist">♡ <span class="count-badge" id="wishlist-count">0</span></button>
                <button type="button" class="icon-btn" id="open-cart-btn" title="Shopping Cart">{bag_svg}<span class="count-badge" id="cart-count">0</span></button>
            </div>
        </div>

        <div class="banner-container">
            <div class="hero-wrap">
                <img src="{_esc(banner_url)}" alt="Banner" class="banner">
                <div class="hero-overlay">
                    <h1>{_esc(hero_title)}</h1>
                    <p>{_esc(hero_subtitle)}</p>
                    <a href="#products-section" class="hero-cta">Shop Now →</a>
                </div>
            </div>
        </div>

        <div class="container">
            <div id="categories-section">
                <div class="section-header"><h2 class="section-title">Browse by Categories</h2></div>
                <div class="categories-wrap">{cats_html}</div>
            </div>
            <div id="products-section">
                <div class="section-header">
                    <h2 class="section-title">Most Popular</h2>
                    <form method="GET" action="/s/{_esc(subdomain)}" style="display:flex;gap:8px;align-items:center;">
                        {f'<input type="hidden" name="q" value="{_esc(query)}">' if query else ''}
                        {f'<input type="hidden" name="category" value="{_esc(category)}">' if category else ''}
                        <select name="sort" class="sort-select" onchange="this.form.submit()">{sort_options_html}</select>
                    </form>
                </div>
                {active_filter_banner}
                <div class="products-grid">{products_html}</div>
            </div>
        </div>

        <div class="outlets-section" id="outlets-section">
            <p style="font-size:13px; margin-bottom:4px; text-transform:uppercase; font-weight:700; opacity:0.8;">Visit Us</p>
            <h2>Our Outlets</h2>
            <div class="outlets-grid">{outlets_html}</div>
        </div>

        <footer>
            <div class="footer-grid">
                <div class="footer-col">
                    <div class="footer-logo">{_esc(shop_name)}</div>
                    <p style="font-size:13px; font-weight:600; margin-bottom:5px;">Subscribe to our newsletter</p>
                    <form class="newsletter" id="newsletter-form">
                        <input type="email" id="newsletter-email" placeholder="Your email address" required>
                        <button type="submit">Subscribe</button>
                    </form>
                </div>
                <div class="footer-col">
                    <h4>Support</h4>
                    <ul>
                        <li><a href="#products-section" style="color:#cbd5e1;text-decoration:none;">Shop Catalog</a></li>
                        <li><a href="#outlets-section" style="color:#cbd5e1;text-decoration:none;">Store Locations</a></li>
                        <li><a href="#" id="footer-track-link" style="color:#cbd5e1;text-decoration:none;">Track Order</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h4>Contact</h4>
                    <ul>
                        <li>✉️ {_esc(contact_email)}</li>
                        <li>🚚 Free shipping on orders ৳{free_ship_threshold:.0f}+ (Std: ৳{shipping_fee:.0f})</li>
                    </ul>
                </div>
            </div>
            <div class="footer-bottom">{_esc(footer_text)}</div>
        </footer>
        {overlays_js}
    </body>
    </html>"""
