import re

with open("docs/index.html", "r", encoding="utf-8") as f:
    html = f.read()

print("Applying requested simplifications...")

# 1. REMOVE DUPLICATE HELP BUTTON FROM TOP BAR
# In <header id="top-bar">, remove the ⚠️ button:
# <button onclick="openIssueModal()" title="Report Issue" class="w-8 h-8 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 flex items-center justify-center text-sm transition">\n          ⚠️\n        </button>
top_help_btn = """        <button onclick="openIssueModal()" title="Report Issue" class="w-8 h-8 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 flex items-center justify-center text-sm transition">
          ⚠️
        </button>"""
if top_help_btn in html:
    html = html.replace(top_help_btn, "")
    print("Removed duplicate top bar ⚠️ Help button.")
else:
    # Pattern match
    html = re.sub(r'<button\s+onclick="openIssueModal\(\)"\s+title="Report Issue"[^>]*>[\s\S]*?<\/button>\s*', '', html)
    print("Pattern removed top bar Help button.")

# Also remove the duplicate settings ⚙️ button from top bar if present so profile is only in bottom bar
top_prof_btn = """        <button onclick="navToTab('profile')" title="My Profile & Settings" class="w-8 h-8 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 flex items-center justify-center text-sm transition">
          ⚙️
        </button>"""
if top_prof_btn in html:
    html = html.replace(top_prof_btn, "")
    print("Removed duplicate top bar ⚙️ Profile button.")

# 2. REMOVE DUPLICATE FARMER PROFILE BUTTON FROM SUB-NAV
# In farmer sub-nav tabs, remove f-tab-btn-profile so profile is ONLY in the bottom navigation bar
f_prof_btn = """          <button id="f-tab-btn-profile" onclick="switchFarmerSubTab('profile')" class="farmer-subtab-btn px-3 py-1.5 rounded-xl whitespace-nowrap bg-white text-slate-600 border border-slate-200 hover:bg-slate-50">
            👤 Farm Profile
          </button>"""
if f_prof_btn in html:
    html = html.replace(f_prof_btn, "")
    print("Removed f-tab-btn-profile from sub-nav tabs.")
else:
    html = re.sub(r'<button\s+id="f-tab-btn-profile"[^>]*>[\s\S]*?<\/button>\s*', '', html)
    print("Pattern removed f-tab-btn-profile.")

# Also simplify titles in farmer sub-nav tabs so they are shorter and friendly
html = html.replace("🏠 Overview", "🏠 Home")
html = html.replace("🌾 My Listings", "🌾 My Crop Waste")
html = html.replace("📋 Buyer Demands", "📋 Buyer Needs")
html = html.replace("🎯 Matches", "🎯 Best Matches")
html = html.replace("📦 My Orders", "📦 Orders")
html = html.replace("🚛 Tracking", "🚛 Live Truck")
html = html.replace("💰 Earnings", "💰 My Income")
html = html.replace("⚠️ Help &amp; Issues", "❓ Help")

# Remove farmer-sub-profile div from view-farmer since profile is exclusively in view-profile
prof_sub_start = html.find('<!-- SUB-TAB 8: FARMER PROFILE (FEATURE 9) -->')
prof_sub_end = html.find('<!-- ============================================== -->\n        <!-- SUB-TAB 9: HELP & REPORT AN ISSUE', prof_sub_start)
if prof_sub_start != -1 and prof_sub_end != -1:
    html = html[:prof_sub_start] + html[prof_sub_end:]
    print("Removed redundant farmer-sub-profile div from view-farmer.")

# 3. HIDE "MY SALES" IN BOTTOM NAVIGATION BAR FOR FARMER
# When currentUser.role === 'farmer', hide nav-btn-activity!
# Let's inspect navToTab and renderAuthenticatedState
nav_hide_code = """      // Hide "My Sales" / Activity in bottom bar for Farmer
      const actBtn = document.getElementById("nav-btn-activity");
      if (actBtn) {
        if (currentUser.role === 'farmer') {
          actBtn.classList.add("hidden");
        } else {
          actBtn.classList.remove("hidden");
        }
      }
"""
pos_render_auth = html.find('function renderAuthenticatedState() {')
if pos_render_auth != -1 and 'actBtn.classList.add("hidden")' not in html:
    html = html[:pos_render_auth+37] + "\n" + nav_hide_code + html[pos_render_auth+37:]
    print("Added logic to hide 'My Sales' button in bottom bar for farmers.")

# 4. REMOVE "APPLICATION PREFERENCES" FROM PROFILE VIEW AND SHOW ONLY FARMER DETAILS
view_prof_start = html.find('id="view-profile"')
view_prof_end = html.find('</section>', view_prof_start)

simplified_profile_html = """id="view-profile" class="space-y-4 hidden">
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

        <!-- Farmer Personal & Farm Details Form -->
        <form onsubmit="handleSaveGlobalProfile(event)" class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3.5 text-xs">
          <div class="flex justify-between items-center pb-2 border-b border-slate-100">
            <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider">Farmer &amp; Land Details</h3>
            <span class="text-[10px] font-bold text-agri-700 bg-agri-50 px-2 py-0.5 rounded-lg border border-agri-200">Official Records</span>
          </div>

          <div>
            <label class="block font-bold text-slate-700 mb-1">Full Name *</label>
            <input type="text" id="prof-input-name" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
          </div>

          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block font-bold text-slate-700 mb-1">Mobile Number *</label>
              <input type="tel" id="prof-input-phone" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
            </div>
            <div>
              <label class="block font-bold text-slate-700 mb-1">Email Address</label>
              <input type="email" id="prof-input-email" class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block font-bold text-slate-700 mb-1">Village / Taluka *</label>
              <input type="text" id="prof-input-village" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
            </div>
            <div>
              <label class="block font-bold text-slate-700 mb-1">District *</label>
              <input type="text" id="prof-input-district" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block font-bold text-slate-700 mb-1">State *</label>
              <input type="text" id="prof-input-state" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium" />
            </div>
            <div>
              <label class="block font-bold text-slate-700 mb-1">Preferred Language</label>
              <select id="prof-input-lang" class="w-full px-2.5 py-2 border border-slate-300 rounded-xl bg-white font-medium">
                <option value="English">English</option>
                <option value="ગુજરાતી">ગુજરાતી (Gujarati)</option>
                <option value="हिन्दी">हिन्दी (Hindi)</option>
              </select>
            </div>
          </div>

          <button type="submit" class="w-full py-2.5 bg-agri-700 hover:bg-agri-800 text-white font-black rounded-xl text-xs shadow-sm transition active:scale-95">
            💾 Save Profile Details
          </button>
        </form>

        <!-- Logout Button -->
        <div class="pt-1">
          <button onclick="handleLogout()" class="w-full py-3 bg-red-50 hover:bg-red-100 border border-red-200 text-red-700 font-black rounded-2xl text-xs transition flex items-center justify-center gap-2">
            <span>🚪</span>
            <span>Sign Out of Account</span>
          </button>
        </div>"""

if view_prof_start != -1 and view_prof_end != -1:
    html = html[:view_prof_start] + simplified_profile_html + html[view_prof_end:]
    print("Updated view-profile: completely removed Application Preferences and kept only farmer details.")

with open("docs/index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("HTML cleanup complete.")
