import re

# Read docs/index.html
with open('docs/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove Buyer Needs & Best Matches 2 shortcut buttons from Farmer Home screen
shortcuts_pattern = r'<!-- QUICK SHORTCUTS -->\s*<div class="grid grid-cols-2 gap-2 text-xs">[\s\S]*?</div>\s*</div>'
m = re.search(r'<!-- QUICK SHORTCUTS -->[\s\S]*?</div>\s*</div>', content)
if m:
    print("Found quick shortcuts block, replacing with empty...")
    content = content[:m.start()] + content[m.end():]
else:
    print("WARNING: Quick shortcuts block not found with regex")

# 2. Update registration form fields
old_reg_fields = '''          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">PIN Code (6 digits) *</label>
            <input type="text" id="reg-pincode" required maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white" />
          </div>

          <!-- Dynamic Role Fields -->
          <div id="role-extra-farmer" class="p-2.5 bg-agri-50 border border-agri-200 rounded-xl space-y-2 text-xs">
            <span class="font-bold text-agri-900 block">🌾 Farm Location</span>
            <input type="text" id="reg-village" placeholder="Village / Taluka (e.g. Sanand)" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white" />
          </div>

          <div id="role-extra-buyer" class="p-2.5 bg-harvest-50 border border-harvest-200 rounded-xl space-y-2 text-xs hidden">
            <span class="font-bold text-harvest-800 block">🏭 Industry Details</span>
            <input type="text" id="reg-company" placeholder="Company / Factory Name" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white" />
            <input type="text" id="reg-industry" placeholder="Industry Type (e.g. Bio-Energy, Paper)" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white" />
          </div>

          <div id="role-extra-transporter" class="p-2.5 bg-blue-50 border border-blue-200 rounded-xl space-y-2 text-xs hidden">
            <span class="font-bold text-blue-900 block">🚛 Fleet Details</span>
            <input type="text" id="reg-vehicle" placeholder="Vehicle Fleet (e.g. 10T Truck, Tractor Trolley)" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white" />
          </div>'''

new_reg_fields = '''          <div id="reg-pincode-container">
            <div class="flex items-center justify-between mb-1">
              <label class="block text-xs font-bold text-slate-700">PIN Code (6 digits) *</label>
              <span id="reg-pincode-badge" class="text-[10px] text-agri-700 font-bold bg-agri-50 border border-agri-200 px-2 py-0.5 rounded-md">✨ Auto-detected</span>
            </div>
            <input type="text" id="reg-pincode" maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white font-semibold text-slate-900" />
          </div>

          <!-- Dynamic Role Fields -->
          <!-- 1. FARMER ROLE FIELDS -->
          <div id="role-extra-farmer" class="p-2.5 bg-agri-50 border border-agri-200 rounded-xl space-y-2 text-xs">
            <div class="flex items-center justify-between">
              <span class="font-black text-agri-900 block text-xs">🌾 Farm Location (Taluka / Village)</span>
              <span class="text-[10px] text-agri-700 font-bold">Auto-fills PIN Code</span>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Select Taluka / Area</label>
              <select id="reg-village-select" onchange="handleFarmSelectChange()" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <!-- Populated dynamically based on district -->
              </select>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Or Specific Village / Farm Address</label>
              <input type="text" id="reg-village" oninput="handleFarmLocationInput()" placeholder="e.g. Sanand Rural" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs" />
            </div>
          </div>

          <!-- 2. BUYER ROLE FIELDS -->
          <div id="role-extra-buyer" class="p-2.5 bg-harvest-50 border border-harvest-200 rounded-xl space-y-2 text-xs hidden">
            <div class="flex items-center justify-between">
              <span class="font-black text-harvest-800 block text-xs">🏭 Industry Details</span>
              <span class="text-[10px] text-harvest-700 font-bold">Auto-fills Industry Type &amp; PIN</span>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Select Existing Industry / Factory</label>
              <select id="reg-company-select" onchange="handleIndustrySelectChange()" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <!-- Populated dynamically based on district -->
              </select>
            </div>
            <div id="reg-company-custom-container" class="hidden">
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Custom Company / Factory Name</label>
              <input type="text" id="reg-company" placeholder="Enter Company / Plant Name" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs" />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Industry Type</label>
              <select id="reg-industry" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <option value="Bio-Energy & Biomass Power">Bio-Energy &amp; Biomass Power</option>
                <option value="Paper & Pulp Mills">Paper &amp; Pulp Mills</option>
                <option value="Briquette & Pellet Manufacturing">Briquette &amp; Pellet Manufacturing</option>
                <option value="Textile & Spinning Mills">Textile &amp; Spinning Mills</option>
                <option value="Chemical & Petrochemicals">Chemical &amp; Petrochemicals</option>
                <option value="Cement & Ceramic Manufacturing">Cement &amp; Ceramic Manufacturing</option>
                <option value="Food Processing & Agro-Industries">Food Processing &amp; Agro-Industries</option>
                <option value="Pharmaceutical & Life Sciences">Pharmaceutical &amp; Life Sciences</option>
                <option value="Dairy & Animal Feed Processing">Dairy &amp; Animal Feed Processing</option>
                <option value="Steel & Heavy Engineering">Steel &amp; Heavy Engineering</option>
                <option value="Composting & Organic Fertilizers">Composting &amp; Organic Fertilizers</option>
                <option value="Packaging & Cardboard">Packaging &amp; Cardboard</option>
              </select>
            </div>
          </div>

          <!-- 3. TRANSPORTER / AGGREGATOR ROLE FIELDS -->
          <div id="role-extra-transporter" class="p-2.5 bg-blue-50 border border-blue-200 rounded-xl space-y-2 text-xs hidden">
            <span class="font-black text-blue-900 block text-xs">🚛 Fleet Details</span>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Vehicle Type *</label>
              <select id="reg-vehicle" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <option value="Tractor Trolley">Tractor Trolley (High Payload Agro Transport)</option>
                <option value="Mini Tempo (Chhota Hathi)">Mini Tempo / Chhota Hathi (1.5 - 2.5 Tonnes)</option>
                <option value="Pickup Truck (Bolero Maxi)">Pickup Truck / Bolero Maxi (2.5 - 3.5 Tonnes)</option>
                <option value="Medium Eicher / Canter (6 Wheeler)">Medium Eicher / Canter (5 - 8 Tonnes)</option>
                <option value="Heavy Commercial Truck (10 Wheeler)">Heavy Commercial Truck (10 - 16 Tonnes)</option>
                <option value="Multi-Axle Heavy Hauler">Multi-Axle Heavy Hauler (20 - 25 Tonnes)</option>
              </select>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Vehicle Registration / Number Plate *</label>
              <input type="text" id="reg-plate-number" placeholder="e.g. GJ-01-AB-1234" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs uppercase font-bold text-slate-900" />
            </div>
          </div>'''

if old_reg_fields in content:
    content = content.replace(old_reg_fields, new_reg_fields)
    print("Replaced registration fields successfully")
else:
    print("WARNING: old_reg_fields not found directly, checking partial")

# Save file
with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated docs/index.html")
