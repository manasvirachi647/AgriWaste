import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# ==========================================================
# 1. ADD TOAST CONTAINER BEFORE </body>
# ==========================================================
toast_container_html = '''  <!-- COLORFUL ANIMATED TOAST NOTIFICATION CONTAINER -->
  <div id="app-toast-container" class="fixed top-4 left-1/2 -translate-x-1/2 z-[9999] w-[92%] max-w-sm pointer-events-none flex flex-col items-center gap-2"></div>
'''

if 'id="app-toast-container"' not in html:
    html = html.replace('</body>', toast_container_html + '\n</body>')
    print("Added app-toast-container HTML")

# ==========================================================
# 2. ADD NOTIFICATION DOT ON HAMBURGER BUTTON
# ==========================================================
old_hbtn = '''<button id="farmer-hamburger-btn" onclick="toggleFarmerDrawer()" class="hidden w-9 h-9 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 flex items-center justify-center text-lg font-black transition active:scale-95" title="Menu">
          ☰
        </button>'''

new_hbtn = '''<button id="farmer-hamburger-btn" onclick="toggleFarmerDrawer()" class="relative hidden w-9 h-9 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 flex items-center justify-center text-lg font-black transition active:scale-95" title="Menu">
          ☰
          <span id="top-drawer-badge-dot" class="absolute -top-1 -right-1 w-3 h-3 rounded-full bg-emerald-500 ring-2 ring-white animate-pulse hidden"></span>
        </button>'''

if old_hbtn in html:
    html = html.replace(old_hbtn, new_hbtn)
    print("Added top-drawer-badge-dot to hamburger button")
else:
    print("Warning: old_hbtn not found directly")

# ==========================================================
# 3. ADD NOTIFICATION DOTS TO DRAWER MENU ITEMS
# ==========================================================
# In farmer-drawer-menu:
old_farmer_menu = '''        <button onclick="handleFarmerDrawerNav('matches')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="text-base">🎯</span>
          <span>Best Matches</span>
        </button>
        <button onclick="handleFarmerDrawerNav('orders')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="text-base">📦</span>
          <span>Orders</span>
        </button>
        <button onclick="handleFarmerDrawerNav('tracking')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="text-base">🚛</span>
          <span>Live Tracking</span>
        </button>'''

new_farmer_menu = '''        <button onclick="handleFarmerDrawerNav('matches')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">🎯</span>
            <span>Best Matches</span>
          </span>
          <span id="farmer-dot-matches" class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200 animate-pulse hidden"></span>
        </button>
        <button onclick="handleFarmerDrawerNav('orders')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">📦</span>
            <span>Orders</span>
          </span>
          <span id="farmer-dot-orders" class="w-2.5 h-2.5 rounded-full bg-amber-500 ring-2 ring-amber-200 animate-pulse hidden"></span>
        </button>
        <button onclick="handleFarmerDrawerNav('tracking')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">🚛</span>
            <span>Live Tracking</span>
          </span>
          <span id="farmer-dot-tracking" class="w-2.5 h-2.5 rounded-full bg-blue-500 ring-2 ring-blue-200 animate-pulse hidden"></span>
        </button>'''

if old_farmer_menu in html:
    html = html.replace(old_farmer_menu, new_farmer_menu)
    print("Added notification dots to farmer drawer menu")

# In buyer-drawer-menu:
old_buyer_menu = '''      <!-- Buyer Drawer Menu (Home, Requirements, Suppliers, My Orders) -->
      <div id="buyer-drawer-menu" class="space-y-1 hidden">
        <button onclick="handleBuyerDrawerNav('home')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">🏠</span>
          <span>Home</span>
        </button>
        <button onclick="handleBuyerDrawerNav('requirements')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">📋</span>
          <span>Requirements</span>
        </button>
        <button onclick="handleBuyerDrawerNav('suppliers')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">🌾</span>
          <span>Suppliers</span>
        </button>
        <button onclick="handleBuyerDrawerNav('orders')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">📦</span>
          <span>My Orders</span>
        </button>
      </div>'''

new_buyer_menu = '''      <!-- Buyer Drawer Menu (Home, Requirements, Best Matches / Suppliers, My Orders) -->
      <div id="buyer-drawer-menu" class="space-y-1 hidden">
        <button onclick="handleBuyerDrawerNav('home')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">🏠</span>
          <span>Home</span>
        </button>
        <button onclick="handleBuyerDrawerNav('requirements')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="text-base">📋</span>
          <span>Requirements</span>
        </button>
        <button onclick="handleBuyerDrawerNav('suppliers')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">🎯</span>
            <span>Best Matches / Suppliers</span>
          </span>
          <span id="buyer-dot-suppliers" class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200 animate-pulse hidden"></span>
        </button>
        <button onclick="handleBuyerDrawerNav('orders')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-amber-50 hover:text-harvest-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">📦</span>
            <span>My Orders</span>
          </span>
          <span id="buyer-dot-orders" class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200 animate-pulse hidden"></span>
        </button>
      </div>'''

if old_buyer_menu in html:
    html = html.replace(old_buyer_menu, new_buyer_menu)
    print("Added notification dots to buyer drawer menu")

# In aggregator-drawer-menu:
old_agg_menu = '''      <!-- Aggregator Drawer Menu (Home, Assigned Jobs, Active Trips) -->
      <div id="aggregator-drawer-menu" class="space-y-1 hidden">
        <button onclick="handleAggregatorDrawerNav('home')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="text-base">🏠</span>
          <span>Home</span>
        </button>
        <button onclick="handleAggregatorDrawerNav('assigned')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="text-base">📋</span>
          <span>Assigned Jobs</span>
        </button>
        <button onclick="handleAggregatorDrawerNav('active')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="text-base">🚛</span>
          <span>Active Trips</span>
        </button>
      </div>'''

new_agg_menu = '''      <!-- Aggregator Drawer Menu (Home, Assigned Jobs, Active Trips) -->
      <div id="aggregator-drawer-menu" class="space-y-1 hidden">
        <button onclick="handleAggregatorDrawerNav('home')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="text-base">🏠</span>
          <span>Home</span>
        </button>
        <button onclick="handleAggregatorDrawerNav('assigned')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">📋</span>
            <span>Assigned Jobs</span>
          </span>
          <span id="aggregator-dot-assigned" class="w-2.5 h-2.5 rounded-full bg-blue-500 ring-2 ring-blue-200 animate-pulse hidden"></span>
        </button>
        <button onclick="handleAggregatorDrawerNav('active')" class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-slate-800 hover:bg-blue-50 hover:text-blue-700 transition">
          <span class="flex items-center gap-3">
            <span class="text-base">🚛</span>
            <span>Active Trips</span>
          </span>
          <span id="aggregator-dot-active" class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200 animate-pulse hidden"></span>
        </button>
      </div>'''

if old_agg_menu in html:
    html = html.replace(old_agg_menu, new_agg_menu)
    print("Added notification dots to aggregator drawer menu")

# ==========================================================
# 4. ADD HIGHLIGHT BANNER TO BUYER DASHBOARD
# ==========================================================
old_buyer_home_greeting = '''          <!-- 1. Greeting & Plant Location -->
          <div class="bg-gradient-to-br from-harvest-50 to-amber-100/70 p-4 rounded-3xl border border-harvest-200 shadow-xs">'''

new_buyer_home_greeting = '''          <!-- Live Matching Notification Highlight Banner -->
          <div id="buyer-home-matches-banner" class="hidden"></div>

          <!-- 1. Greeting & Plant Location -->
          <div class="bg-gradient-to-br from-harvest-50 to-amber-100/70 p-4 rounded-3xl border border-harvest-200 shadow-xs">'''

if old_buyer_home_greeting in html:
    html = html.replace(old_buyer_home_greeting, new_buyer_home_greeting)
    print("Added buyer-home-matches-banner container")

# ==========================================================
# 5. INJECT TOAST & NOTIFICATION SYSTEM JAVASCRIPT
# ==========================================================
toast_and_dot_js = '''
    // ===================================================
    // ATTRACTIVE COLORFUL TOAST NOTIFICATION SYSTEM
    // ===================================================
    function showCustomToast(message, type = 'success') {
      const container = document.getElementById("app-toast-container");
      if (!container) return;

      // Extract concise, crisp message title (no overwhelming paragraphs)
      let cleanMsg = typeof message === 'string' ? message : String(message);
      if (cleanMsg.includes('\\n')) {
        cleanMsg = cleanMsg.split('\\n')[0].trim();
      }
      cleanMsg = cleanMsg.replace(/^[\\s\\r\\n]+|[\\s\\r\\n]+$/g, '');

      let icon = '✨';
      let gradientBg = 'from-emerald-600 via-teal-600 to-green-600';
      let borderColor = 'border-emerald-300/40';
      let shadowColor = 'shadow-emerald-900/30';

      const lower = cleanMsg.toLowerCase();
      if (lower.includes('accept') || lower.includes('confirmed') || lower.includes('completed') || lower.includes('success') || lower.includes('welcome') || lower.includes('listed')) {
        icon = '✅';
        gradientBg = 'from-emerald-600 via-teal-600 to-green-600';
        borderColor = 'border-emerald-300/40';
        shadowColor = 'shadow-emerald-900/30';
      } else if (lower.includes('transport') || lower.includes('trip') || lower.includes('pickup') || lower.includes('transit')) {
        icon = '🚛';
        gradientBg = 'from-blue-600 via-indigo-600 to-sky-600';
        borderColor = 'border-blue-300/40';
        shadowColor = 'shadow-blue-900/30';
      } else if (lower.includes('offer') || lower.includes('sent') || lower.includes('requirement') || lower.includes('demand')) {
        icon = '📨';
        gradientBg = 'from-teal-600 via-emerald-600 to-cyan-700';
        borderColor = 'border-teal-300/40';
        shadowColor = 'shadow-teal-900/30';
      } else if (lower.includes('decline') || lower.includes('reject') || lower.includes('fail') || lower.includes('error') || lower.includes('cancel') || lower.includes('⚠️')) {
        icon = '❌';
        gradientBg = 'from-rose-600 via-red-600 to-pink-700';
        borderColor = 'border-rose-300/40';
        shadowColor = 'shadow-rose-900/30';
      }

      // Create new toast element
      const toastId = 'toast-' + Date.now();
      const toastEl = document.createElement('div');
      toastEl.id = toastId;
      toastEl.className = `pointer-events-auto transform transition-all duration-300 ease-out translate-y-[-20px] opacity-0 scale-95 w-full bg-gradient-to-r ${gradientBg} text-white p-3.5 rounded-2xl shadow-xl ${shadowColor} border ${borderColor} flex items-center justify-between gap-3 cursor-pointer select-none`;
      toastEl.onclick = () => dismissToast(toastId);

      toastEl.innerHTML = `
        <div class="flex items-center gap-3">
          <div class="w-9 h-9 rounded-xl bg-white/20 backdrop-blur-md flex items-center justify-center text-lg shadow-inner font-black shrink-0">
            ${icon}
          </div>
          <div>
            <div class="font-black text-xs tracking-wide leading-tight drop-shadow-xs">${cleanMsg}</div>
            <div class="text-[10px] text-white/80 font-medium">AgriWaste Exchange</div>
          </div>
        </div>
        <button onclick="event.stopPropagation(); dismissToast('${toastId}')" class="w-6 h-6 rounded-full bg-white/15 hover:bg-white/30 text-white flex items-center justify-center text-xs font-bold transition shrink-0">&times;</button>
      `;

      container.innerHTML = '';
      container.appendChild(toastEl);

      // Animate entry
      requestAnimationFrame(() => {
        toastEl.classList.remove('translate-y-[-20px]', 'opacity-0', 'scale-95');
        toastEl.classList.add('translate-y-0', 'opacity-100', 'scale-100');
      });

      // Auto dismiss after 2.6s
      setTimeout(() => {
        dismissToast(toastId);
      }, 2600);
    }

    function dismissToast(id) {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('translate-y-0', 'opacity-100', 'scale-100');
      el.classList.add('translate-y-[-20px]', 'opacity-0', 'scale-95');
      setTimeout(() => {
        if (el && el.parentNode) el.parentNode.removeChild(el);
      }, 300);
    }

    // Global override: Replaces boring native alert popups with colorful toasts!
    window.showToast = showCustomToast;
    window.dismissToast = dismissToast;
    window.alert = function(msg) {
      showCustomToast(msg);
    };

    // ===================================================
    // INTERACTIVE NOTIFICATION CIRCLES & HIGHLIGHT SYSTEM
    // ===================================================
    function updateNotificationDots() {
      if (!currentUser) return;
      let hasUnreadAlert = false;

      // 1. BUYER ROLE
      if (currentUser.role === 'buyer') {
        const myReqs = (store.requirements || []).filter(r => r.buyer_id === currentUser.id && (r.status === 'open' || r.status === 'partially_fulfilled' || r.status === 'Active'));
        let matchCount = 0;
        myReqs.forEach(r => {
          const matches = (store.listings || []).filter(l => 
            l.status === 'available' && 
            l.available_quantity > 0 && 
            (l.material_name || '').toLowerCase().includes((r.material_name || '').toLowerCase())
          );
          matchCount += matches.length;
        });

        const buyerOrders = (store.orders || []).filter(o => o.buyer_id === currentUser.id);
        const activeOrders = buyerOrders.filter(o => o.status === 'confirmed' || o.status === 'in_transit' || o.status === 'delivered');

        const dotSuppliers = document.getElementById("buyer-dot-suppliers");
        if (dotSuppliers) dotSuppliers.classList.toggle("hidden", matchCount === 0);

        const dotOrders = document.getElementById("buyer-dot-orders");
        if (dotOrders) dotOrders.classList.toggle("hidden", activeOrders.length === 0);

        if (matchCount > 0 || activeOrders.length > 0) hasUnreadAlert = true;

        // Interactive highlight banner in buyer dashboard
        const banner = document.getElementById("buyer-home-matches-banner");
        if (banner) {
          if (matchCount > 0 && myReqs.length > 0) {
            banner.innerHTML = `
              <div onclick="switchBuyerTab('suppliers')" class="p-3.5 bg-gradient-to-r from-emerald-50 to-teal-50 border border-emerald-300 rounded-2xl flex items-center justify-between cursor-pointer hover:shadow-xs transition active:scale-98">
                <div class="flex items-center gap-2.5">
                  <span class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200 animate-pulse shrink-0"></span>
                  <div>
                    <span class="font-black text-xs text-emerald-950 block">🎯 New Matching Supplies Found!</span>
                    <span class="text-[10px] text-emerald-700 font-semibold">${matchCount} farmer supply matches available for your requirements.</span>
                  </div>
                </div>
                <span class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-[10px] font-bold shadow-2xs shrink-0">View Matches ➔</span>
              </div>
            `;
            banner.classList.remove("hidden");
          } else {
            banner.classList.add("hidden");
          }
        }
      }

      // 2. FARMER ROLE
      else if (currentUser.role === 'farmer') {
        const farmerOrders = (store.orders || []).filter(o => 
          (o.farmer_id === currentUser.id || (o.items && o.items.some(i => i.farmer_id === currentUser.id)))
        );
        const pendingOffers = farmerOrders.filter(o => o.status === 'pending' || o.status === 'awaiting_confirmation');
        const inTransitOrders = farmerOrders.filter(o => o.status === 'in_transit');

        const dotOrders = document.getElementById("farmer-dot-orders");
        if (dotOrders) dotOrders.classList.toggle("hidden", pendingOffers.length === 0);

        const dotTracking = document.getElementById("farmer-dot-tracking");
        if (dotTracking) dotTracking.classList.toggle("hidden", inTransitOrders.length === 0);

        // Check if buyer requirements match farmer's listings
        const myListings = (store.listings || []).filter(l => l.farmer_id === currentUser.id && l.status === 'available');
        let reqMatches = 0;
        myListings.forEach(l => {
          const reqs = (store.requirements || []).filter(r => 
            (r.status === 'open' || r.status === 'partially_fulfilled') && 
            (r.material_name || '').toLowerCase().includes(l.material_name.toLowerCase())
          );
          reqMatches += reqs.length;
        });

        const dotMatches = document.getElementById("farmer-dot-matches");
        if (dotMatches) dotMatches.classList.toggle("hidden", reqMatches === 0);

        if (pendingOffers.length > 0 || inTransitOrders.length > 0 || reqMatches > 0) hasUnreadAlert = true;
      }

      // 3. AGGREGATOR ROLE
      else if (currentUser.role === 'aggregator') {
        const jobs = (store.transportJobs || []).filter(j => !j.aggregator_id || j.aggregator_id === currentUser.id);
        const assignedJobs = jobs.filter(j => j.status === 'assigned');
        const activeTrips = jobs.filter(j => j.status === 'in_transit');

        const dotAssigned = document.getElementById("aggregator-dot-assigned");
        if (dotAssigned) dotAssigned.classList.toggle("hidden", assignedJobs.length === 0);

        const dotActive = document.getElementById("aggregator-dot-active");
        if (dotActive) dotActive.classList.toggle("hidden", activeTrips.length === 0);

        if (assignedJobs.length > 0 || activeTrips.length > 0) hasUnreadAlert = true;
      }

      // Top Header Hamburger Badge Dot
      const topDot = document.getElementById("top-drawer-badge-dot");
      if (topDot) topDot.classList.toggle("hidden", !hasUnreadAlert);
    }
    window.updateNotificationDots = updateNotificationDots;
'''

if 'function showCustomToast' not in html:
    # Insert right before function renderFarmerHomeKPIs
    f_pos = html.find('function renderFarmerHomeKPIs()')
    if f_pos != -1:
        html = html[:f_pos] + toast_and_dot_js + '\n\n    ' + html[f_pos:]
        print("Injected Toast & Notification Dots system into JavaScript")
    else:
        print("Warning: renderFarmerHomeKPIs not found to inject JS")

# Call updateNotificationDots inside renderAuthenticatedState, renderFarmerHomeKPIs, renderBuyerDashboard, renderAggregatorDashboard
if 'updateNotificationDots();' not in html:
    html = html.replace('function renderAuthenticatedState() {', 'function renderAuthenticatedState() {\n      setTimeout(updateNotificationDots, 100);')
    html = html.replace('function renderFarmerHomeKPIs() {', 'function renderFarmerHomeKPIs() {\n      setTimeout(updateNotificationDots, 50);')
    html = html.replace('async function renderBuyerDashboard() {', 'async function renderBuyerDashboard() {\n      setTimeout(updateNotificationDots, 50);')
    html = html.replace('async function renderAggregatorDashboard() {', 'async function renderAggregatorDashboard() {\n      setTimeout(updateNotificationDots, 50);')
    print("Added updateNotificationDots triggers to dashboard renders")

# ==========================================================
# 6. REPLACE VERBOSE ALERT TEXTS WITH CRISP SHORT TITLES
# ==========================================================
# Farmer Accept Order
html = re.sub(
    r'alert\(`✅ Offer Accepted![\s\S]*?`\);',
    'showToast("✅ Offer Accepted!", "success");',
    html
)

# Transporter Accept Job
html = re.sub(
    r'alert\(`🎉 Transport Job Accepted![\s\S]*?`\);',
    'showToast("🎉 Transport Job Accepted!", "success");',
    html
)

# Buyer Express Interest / Send Offer
html = re.sub(
    r'alert\(`🎉 Purchase Offer Sent to Farmer![\s\S]*?`\);',
    'showToast("✓ Offer Sent to Farmer!", "success");',
    html
)

# Transporter Delivers Job
html = re.sub(
    r'alert\(`🏁 Material Delivered![\s\S]*?`\);',
    'showToast("🏁 Trip Delivered to Buyer!", "success");',
    html
)

# Buyer Confirms Delivery
html = re.sub(
    r'alert\("🎉 Delivery Confirmed & Payment Released![\s\S]*?"\);',
    'showToast("✅ Delivery Confirmed & Payment Released!", "success");',
    html
)

# Farmer Lists Residue
html = re.sub(
    r'alert\(`🎉 Crop Residue Listed Successfully![\s\S]*?`\);',
    'showToast("🎉 Crop Residue Listed!", "success");',
    html
)

# Farmer Rejects Order
html = re.sub(
    r'alert\("Order rejected\."\);',
    'showToast("❌ Offer Declined", "error");',
    html
)

# Bump fresh storage key to v15
html = re.sub(r'const FRESH_STORAGE_KEY = "[^"]+";', 'const FRESH_STORAGE_KEY = "agriwaste_fresh_launch_v15";', html)
html = html.replace('agriwaste_store_v14', 'agriwaste_store_v15')

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("ALL CHANGES APPLIED SUCCESSFULLY TO docs/index.html")
