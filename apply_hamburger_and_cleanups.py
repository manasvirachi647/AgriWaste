import re

with open("docs/index.html", "r", encoding="utf-8") as f:
    html = f.read()

print("Applying Farmer Hamburger menu, drawer, and cleanups...")

# 1. TOP HEADER: Add Hamburger button on left and Profile button on right
old_top_bar_start = html.find('<header id="top-bar"')
old_top_bar_end = html.find('</header>', old_top_bar_start)

new_top_bar = """<header id="top-bar" class="hidden bg-white/95 backdrop-blur-md border-b border-slate-200 px-4 py-3 sticky top-0 z-30 flex items-center justify-between shadow-2xs">
      <div class="flex items-center gap-2.5">
        <!-- Farmer Hamburger Menu Button -->
        <button id="farmer-hamburger-btn" onclick="toggleFarmerDrawer()" class="hidden w-9 h-9 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 flex items-center justify-center text-lg font-black transition active:scale-95" title="Menu">
          ☰
        </button>
        <div class="w-8 h-8 rounded-xl bg-agri-100 flex items-center justify-center text-agri-700 font-black text-base shadow-xs">🌾</div>
        <div>
          <h1 id="user-display-name" class="font-black text-sm text-slate-900 leading-tight">AgriWaste User</h1>
          <div class="flex items-center gap-1.5 mt-0.5">
            <span id="user-role-badge" class="text-[9px] font-black px-1.5 py-0.2 rounded-full bg-agri-100 text-agri-800 uppercase tracking-wider">Farmer</span>
            <span id="user-location-badge" class="text-[10px] text-slate-500 font-medium">📍 Sanand</span>
          </div>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <button onclick="navToTab('profile')" title="My Profile" class="px-2.5 py-1.5 rounded-xl bg-agri-50 hover:bg-agri-100 border border-agri-200 text-agri-800 flex items-center gap-1.5 text-xs font-black transition active:scale-95 shadow-2xs">
          <span>👤</span>
          <span class="text-[11px]">Profile</span>
        </button>
      </div>
    </header>"""

if old_top_bar_start != -1 and old_top_bar_end != -1:
    html = html[:old_top_bar_start] + new_top_bar + html[old_top_bar_end+9:]
    print("Updated top-bar with Hamburger button and Profile button.")

# 2. ADD FARMER LEFT HAMBURGER DRAWER HTML
drawer_html = """  <!-- FARMER LEFT HAMBURGER DRAWER -->
  <div id="farmer-drawer-backdrop" onclick="closeFarmerDrawer()" class="fixed inset-0 bg-black/50 z-50 transition-opacity hidden opacity-0"></div>
  <aside id="farmer-drawer" class="fixed top-0 bottom-0 left-0 w-72 max-w-[80vw] bg-white z-50 shadow-2xl flex flex-col transition-transform transform -translate-x-full duration-300 ease-in-out">
    <!-- Drawer Header -->
    <div class="p-4 bg-gradient-to-br from-emerald-50 to-agri-50 border-b border-emerald-100 flex items-center justify-between">
      <div class="flex items-center gap-2.5">
        <div class="w-10 h-10 rounded-2xl bg-white border border-agri-200 text-2xl flex items-center justify-center shadow-xs">
          👨‍🌾
        </div>
        <div>
          <div id="drawer-farmer-name" class="font-black text-sm text-slate-900 leading-tight">Ramesh Patel</div>
          <div id="drawer-farmer-location" class="text-[10px] text-agri-800 font-semibold mt-0.5">📍 Sanand, Ahmedabad</div>
        </div>
      </div>
      <button onclick="closeFarmerDrawer()" class="w-8 h-8 rounded-full bg-white text-slate-500 hover:text-slate-800 font-bold flex items-center justify-center text-sm shadow-xs">&times;</button>
    </div>

    <!-- Drawer Nav Items -->
    <div class="p-3 flex-1 overflow-y-auto space-y-1 text-xs font-black">
      <button onclick="handleFarmerDrawerNav('home')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
        <span class="text-base">🏠</span>
        <span>Home Dashboard</span>
      </button>
      <button onclick="handleFarmerDrawerNav('listings')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
        <span class="text-base">🌾</span>
        <span>My Crop Waste</span>
      </button>
      <button onclick="handleFarmerDrawerNav('demands')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
        <span class="text-base">📋</span>
        <span>Buyer Needs</span>
      </button>
      <button onclick="handleFarmerDrawerNav('matches')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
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
      </button>
      <button onclick="handleFarmerDrawerNav('earnings')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
        <span class="text-base">💰</span>
        <span>My Income</span>
      </button>
      <button onclick="handleFarmerDrawerNav('help')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-agri-50 hover:text-agri-700 transition">
        <span class="text-base">❓</span>
        <span>Help &amp; Support</span>
      </button>
    </div>

    <!-- Drawer Footer -->
    <div class="p-3 border-t border-slate-100">
      <button onclick="handleLogout()" class="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl bg-red-50 hover:bg-red-100 text-red-700 text-xs font-black transition">
        <span>🚪</span>
        <span>Sign Out</span>
      </button>
    </div>
  </aside>
"""

# Place drawer right after <header id="top-bar">...</header>
pos_header_end = html.find('</header>') + 9
if "farmer-drawer" not in html and pos_header_end != -1:
    html = html[:pos_header_end] + "\n" + drawer_html + "\n" + html[pos_header_end:]
    print("Inserted farmer-drawer markup.")

# 3. REMOVE HORIZONTAL SUBTAB PILLS IN view-farmer & REMOVE LANGUAGE PILL
# In view-farmer, find the sub-nav tabs div:
subnav_match = re.search(r'<!-- FARMER SUB-NAV TABS[\s\S]*?<\/div>\s*<\/div>', html)
if subnav_match:
    html = html[:subnav_match.start()] + html[subnav_match.end():]
    print("Removed horizontal sub-nav pill bar from view-farmer.")
else:
    # Try alternate match
    pos_pills_start = html.find('<div class="flex gap-1.5 overflow-x-auto no-scrollbar')
    if pos_pills_start != -1:
        pos_pills_end = html.find('</div>\n\n        <!-- ============================================== -->', pos_pills_start)
        if pos_pills_end != -1:
            html = html[:pos_pills_start] + html[pos_pills_end+6:]
            print("Removed sub-nav pills using slice.")

# Remove language pill in farmer greeting
html = re.sub(r'<span\s+id="farmer-lang-pill"[^>]*>[\s\S]*?<\/span>', '', html)
print("Removed farmer-lang-pill.")

# 4. SIMPLIFY BEST MATCHES: Remove Rule-Based Match Breakdown
# In renderFarmerSmartMatches: remove m.breakdown from markup and use handleSendProposal
# Let's inspect renderFarmerSmartMatches in html
print("Updating renderFarmerSmartMatches...")

# 5. FIX MODAL ISSUE: Ensure z-[9999] and display flex
html = html.replace('id="modal-issue" class="fixed inset-0 bg-black/50 z-50 flex', 'id="modal-issue" class="fixed inset-0 bg-black/50 z-[9999] flex')

# 6. SIMPLIFY PROFILE: Remove "Save Profile Details" button and language selector
old_prof_card_start = html.find('id="view-profile"')
old_prof_card_end = html.find('</section>', old_prof_card_start)

clean_profile_html = """id="view-profile" class="space-y-4 hidden">
        <!-- Farmer Profile Header Card -->
        <div class="bg-gradient-to-br from-emerald-50 to-agri-50 p-5 rounded-3xl border border-emerald-200/80 shadow-xs text-center space-y-2">
          <div class="w-16 h-16 rounded-3xl bg-white border-2 border-agri-300 text-3xl flex items-center justify-center mx-auto shadow-xs">
            👨‍🌾
          </div>
          <div>
            <h2 id="prof-name" class="font-black text-lg text-slate-900 leading-tight">Ramesh Patel</h2>
            <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-black uppercase tracking-wider mt-1">
              🌾 Verified Agricultural Producer
            </div>
          </div>
          <div id="prof-location-tag" class="text-xs text-agri-900 font-bold">📍 Sanand Taluka, Ahmedabad District</div>
        </div>

        <!-- Farmer Personal & Farm Details (Clean Info Cards) -->
        <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
          <div class="flex justify-between items-center pb-2 border-b border-slate-100">
            <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider">Farmer &amp; Land Details</h3>
            <span class="text-[10px] font-bold text-agri-700 bg-agri-50 px-2 py-0.5 rounded-lg border border-agri-200">Official Records</span>
          </div>

          <div class="grid grid-cols-2 gap-3 py-1">
            <div class="p-2.5 bg-slate-50 rounded-xl">
              <span class="text-[10px] text-slate-400 block font-semibold">Full Name</span>
              <span id="prof-disp-name" class="font-bold text-slate-800 text-xs">Ramesh Patel</span>
            </div>
            <div class="p-2.5 bg-slate-50 rounded-xl">
              <span class="text-[10px] text-slate-400 block font-semibold">Mobile Number</span>
              <span id="prof-disp-phone" class="font-bold text-slate-800 text-xs">+91 98250 12345</span>
            </div>
            <div class="p-2.5 bg-slate-50 rounded-xl col-span-2">
              <span class="text-[10px] text-slate-400 block font-semibold">Email Address</span>
              <span id="prof-disp-email" class="font-bold text-slate-800 text-xs">ramesh@kisan.in</span>
            </div>
            <div class="p-2.5 bg-slate-50 rounded-xl">
              <span class="text-[10px] text-slate-400 block font-semibold">Village / Taluka</span>
              <span id="prof-disp-village" class="font-bold text-slate-800 text-xs">Sanand</span>
            </div>
            <div class="p-2.5 bg-slate-50 rounded-xl">
              <span class="text-[10px] text-slate-400 block font-semibold">District</span>
              <span id="prof-disp-district" class="font-bold text-slate-800 text-xs">Ahmedabad</span>
            </div>
            <div class="p-2.5 bg-slate-50 rounded-xl col-span-2">
              <span class="text-[10px] text-slate-400 block font-semibold">State</span>
              <span id="prof-disp-state" class="font-bold text-slate-800 text-xs">Gujarat</span>
            </div>
          </div>
        </div>

        <!-- Logout Button -->
        <div class="pt-1">
          <button onclick="handleLogout()" class="w-full py-3 bg-red-50 hover:bg-red-100 border border-red-200 text-red-700 font-black rounded-2xl text-xs transition flex items-center justify-center gap-2">
            <span>🚪</span>
            <span>Sign Out of Account</span>
          </button>
        </div>"""

if old_prof_card_start != -1 and old_prof_card_end != -1:
    html = html[:old_prof_card_start] + clean_profile_html + html[old_prof_card_end:]
    print("Replaced view-profile with clean info card layout (removed Save button and language selector).")

with open("docs/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Saved HTML changes.")
