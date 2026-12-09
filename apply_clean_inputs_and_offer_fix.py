import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update Registration Form HTML: remove badges/auto-fill text, add empty option prompts
old_reg_html = '''          <div id="reg-pincode-container">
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

new_reg_html = '''          <div id="reg-pincode-container">
            <label class="block text-xs font-bold text-slate-700 mb-1">PIN Code (6 digits) *</label>
            <input type="text" id="reg-pincode" maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white font-semibold text-slate-900" />
          </div>

          <!-- Dynamic Role Fields -->
          <!-- 1. FARMER ROLE FIELDS -->
          <div id="role-extra-farmer" class="p-2.5 bg-agri-50 border border-agri-200 rounded-xl space-y-2 text-xs">
            <span class="font-black text-agri-900 block text-xs">🌾 Farm Location (Taluka / Village)</span>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Select Taluka / Area</label>
              <select id="reg-village-select" onchange="handleFarmSelectChange()" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <option value="" disabled selected>-- Select Taluka / Area --</option>
              </select>
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Or Specific Village / Farm Address</label>
              <input type="text" id="reg-village" oninput="handleFarmLocationInput()" placeholder="Village, Taluka (e.g. Sanand)" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs" />
            </div>
          </div>

          <!-- 2. BUYER ROLE FIELDS -->
          <div id="role-extra-buyer" class="p-2.5 bg-harvest-50 border border-harvest-200 rounded-xl space-y-2 text-xs hidden">
            <span class="font-black text-harvest-800 block text-xs">🏭 Industry Details</span>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Select Existing Industry / Factory</label>
              <select id="reg-company-select" onchange="handleIndustrySelectChange()" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <option value="" disabled selected>-- Select Existing Industry / Factory --</option>
              </select>
            </div>
            <div id="reg-company-custom-container" class="hidden">
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Custom Company / Factory Name</label>
              <input type="text" id="reg-company" placeholder="Enter Company / Plant Name" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs" />
            </div>
            <div>
              <label class="block text-[11px] font-bold text-slate-700 mb-1">Industry Type</label>
              <select id="reg-industry" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg bg-white text-xs font-semibold text-slate-800">
                <option value="" disabled selected>-- Select Industry Type --</option>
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
                <option value="" disabled selected>-- Select Vehicle Type --</option>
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

if old_reg_html in html:
    html = html.replace(old_reg_html, new_reg_html)
    print("Replaced registration HTML cleanly")
else:
    print("WARNING: old_reg_html not found")

# 2. Update updateRegistrationLocations JavaScript function so nothing is preselected or pre-filled
old_update_fn = '''    function updateRegistrationLocations() {
      const distSelect = document.getElementById("reg-district");
      const dist = distSelect ? distSelect.value : "Ahmedabad";
      const data = GUJARAT_DATA[dist] || GUJARAT_DATA["Ahmedabad"];

      // 1. Update Farmer Taluka Select
      const vSelect = document.getElementById("reg-village-select");
      if (vSelect) {
        vSelect.innerHTML = data.talukas.map((t, i) => 
          `<option value="${t.name}" data-pin="${t.pincode}" ${i === 0 ? 'selected' : ''}>${t.name} (PIN: ${t.pincode})</option>`
        ).join("") + `<option value="Other">Other Village / Area...</option>`;
        
        const vInput = document.getElementById("reg-village");
        if (vInput && data.talukas.length > 0) {
          vInput.value = data.talukas[0].name;
        }
      }

      // 2. Update Buyer Industry Select
      const cSelect = document.getElementById("reg-company-select");
      if (cSelect) {
        cSelect.innerHTML = data.industries.map((ind, i) =>
          `<option value="${ind.name}" data-type="${ind.type}" data-pin="${ind.pincode}" ${i === 0 ? 'selected' : ''}>${ind.name}</option>`
        ).join("") + `<option value="Other">Other / Enter Custom Factory Name...</option>`;

        const cCustom = document.getElementById("reg-company-custom-container");
        if (cCustom) cCustom.classList.add("hidden");
      }

      // 3. Update Pincode and Industry Type based on current selected role
      applyAutoPincodeForCurrentRole();
    }'''

new_update_fn = '''    function updateRegistrationLocations() {
      const distSelect = document.getElementById("reg-district");
      const dist = distSelect ? distSelect.value : "Ahmedabad";
      const data = GUJARAT_DATA[dist] || GUJARAT_DATA["Ahmedabad"];

      // 1. Update Farmer Taluka Select (Start empty with prompt)
      const vSelect = document.getElementById("reg-village-select");
      if (vSelect) {
        vSelect.innerHTML = `<option value="" disabled selected>-- Select Taluka / Area --</option>` +
          data.talukas.map(t => 
            `<option value="${t.name}" data-pin="${t.pincode}">${t.name} (PIN: ${t.pincode})</option>`
          ).join("") + `<option value="Other">Other Village / Area...</option>`;
        
        const vInput = document.getElementById("reg-village");
        if (vInput) {
          vInput.value = "";
        }
      }

      // 2. Update Buyer Industry Select (Start empty with prompt)
      const cSelect = document.getElementById("reg-company-select");
      if (cSelect) {
        cSelect.innerHTML = `<option value="" disabled selected>-- Select Existing Industry / Factory --</option>` +
          data.industries.map(ind =>
            `<option value="${ind.name}" data-type="${ind.type}" data-pin="${ind.pincode}">${ind.name}</option>`
          ).join("") + `<option value="Other">Other / Enter Custom Factory Name...</option>`;

        const cCustom = document.getElementById("reg-company-custom-container");
        if (cCustom) cCustom.classList.add("hidden");
        const cInput = document.getElementById("reg-company");
        if (cInput) cInput.value = "";
      }

      // Do NOT pre-fill PIN Code — leave empty until user selects an option
      const pinInput = document.getElementById("reg-pincode");
      if (pinInput && !pinInput.dataset.userEdited) {
        pinInput.value = "";
      }

      const role = document.getElementById("reg-role") ? document.getElementById("reg-role").value : "farmer";
      const pinContainer = document.getElementById("reg-pincode-container");
      if (pinContainer) {
        pinContainer.classList.toggle("hidden", role === 'aggregator');
      }
    }'''

if old_update_fn in html:
    html = html.replace(old_update_fn, new_update_fn)
    print("Updated updateRegistrationLocations to keep inputs clean and empty")
else:
    print("WARNING: old_update_fn not found")

# 3. Update applyAutoPincodeForCurrentRole
old_apply_auto = '''    function applyAutoPincodeForCurrentRole() {
      const role = document.getElementById("reg-role") ? document.getElementById("reg-role").value : "farmer";
      const distSelect = document.getElementById("reg-district");
      const dist = distSelect ? distSelect.value : "Ahmedabad";
      const data = GUJARAT_DATA[dist] || GUJARAT_DATA["Ahmedabad"];
      const pinInput = document.getElementById("reg-pincode");

      if (role === 'aggregator') {
        const pinContainer = document.getElementById("reg-pincode-container");
        if (pinContainer) pinContainer.classList.add("hidden");
        return;
      } else {
        const pinContainer = document.getElementById("reg-pincode-container");
        if (pinContainer) pinContainer.classList.remove("hidden");
      }

      if (role === 'farmer') {
        const vSelect = document.getElementById("reg-village-select");
        if (vSelect && vSelect.selectedOptions && vSelect.selectedOptions[0]) {
          const pin = vSelect.selectedOptions[0].getAttribute("data-pin");
          if (pin && pinInput) pinInput.value = pin;
        } else if (pinInput) {
          pinInput.value = data.defaultPin;
        }
      } else if (role === 'buyer') {
        const cSelect = document.getElementById("reg-company-select");
        if (cSelect && cSelect.selectedOptions && cSelect.selectedOptions[0]) {
          const pin = cSelect.selectedOptions[0].getAttribute("data-pin");
          const type = cSelect.selectedOptions[0].getAttribute("data-type");
          if (pin && pinInput) pinInput.value = pin;
          const iSelect = document.getElementById("reg-industry");
          if (type && iSelect) iSelect.value = type;
        } else if (pinInput) {
          pinInput.value = data.defaultPin;
        }
      }
    }'''

new_apply_auto = '''    function applyAutoPincodeForCurrentRole() {
      const role = document.getElementById("reg-role") ? document.getElementById("reg-role").value : "farmer";
      const pinContainer = document.getElementById("reg-pincode-container");
      if (pinContainer) {
        pinContainer.classList.toggle("hidden", role === 'aggregator');
      }
    }'''

if old_apply_auto in html:
    html = html.replace(old_apply_auto, new_apply_auto)
    print("Updated applyAutoPincodeForCurrentRole")
else:
    print("WARNING: old_apply_auto not found")

# 4. Update handleFarmSelectChange and handleIndustrySelectChange to set values ONLY when an option is selected
old_farm_change = '''    function handleFarmSelectChange() {
      const vSelect = document.getElementById("reg-village-select");
      const vInput = document.getElementById("reg-village");
      const pinInput = document.getElementById("reg-pincode");
      if (!vSelect) return;

      if (vSelect.value === 'Other') {
        if (vInput) {
          vInput.value = "";
          vInput.focus();
        }
      } else {
        if (vInput) vInput.value = vSelect.value;
        const pin = vSelect.selectedOptions[0] ? vSelect.selectedOptions[0].getAttribute("data-pin") : null;
        if (pin && pinInput) pinInput.value = pin;
      }
    }'''

new_farm_change = '''    function handleFarmSelectChange() {
      const vSelect = document.getElementById("reg-village-select");
      const vInput = document.getElementById("reg-village");
      const pinInput = document.getElementById("reg-pincode");
      if (!vSelect || !vSelect.value) return;

      if (vSelect.value === 'Other') {
        if (vInput) {
          vInput.value = "";
          vInput.focus();
        }
        if (pinInput) pinInput.value = "";
      } else {
        if (vInput) vInput.value = vSelect.value;
        const pin = vSelect.selectedOptions[0] ? vSelect.selectedOptions[0].getAttribute("data-pin") : null;
        if (pin && pinInput) pinInput.value = pin;
      }
    }'''

if old_farm_change in html:
    html = html.replace(old_farm_change, new_farm_change)
    print("Updated handleFarmSelectChange")

old_ind_change = '''    function handleIndustrySelectChange() {
      const cSelect = document.getElementById("reg-company-select");
      const cCustom = document.getElementById("reg-company-custom-container");
      const cInput = document.getElementById("reg-company");
      const iSelect = document.getElementById("reg-industry");
      const pinInput = document.getElementById("reg-pincode");
      if (!cSelect) return;

      if (cSelect.value === 'Other') {
        if (cCustom) cCustom.classList.remove("hidden");
        if (cInput) {
          cInput.value = "";
          cInput.focus();
        }
      } else {
        if (cCustom) cCustom.classList.add("hidden");
        const opt = cSelect.selectedOptions[0];
        if (opt) {
          const type = opt.getAttribute("data-type");
          const pin = opt.getAttribute("data-pin");
          if (type && iSelect) iSelect.value = type;
          if (pin && pinInput) pinInput.value = pin;
        }
      }
    }'''

new_ind_change = '''    function handleIndustrySelectChange() {
      const cSelect = document.getElementById("reg-company-select");
      const cCustom = document.getElementById("reg-company-custom-container");
      const cInput = document.getElementById("reg-company");
      const iSelect = document.getElementById("reg-industry");
      const pinInput = document.getElementById("reg-pincode");
      if (!cSelect || !cSelect.value) return;

      if (cSelect.value === 'Other') {
        if (cCustom) cCustom.classList.remove("hidden");
        if (cInput) {
          cInput.value = "";
          cInput.focus();
        }
        if (pinInput) pinInput.value = "";
      } else {
        if (cCustom) cCustom.classList.add("hidden");
        const opt = cSelect.selectedOptions[0];
        if (opt) {
          const type = opt.getAttribute("data-type");
          const pin = opt.getAttribute("data-pin");
          if (type && iSelect) iSelect.value = type;
          if (pin && pinInput) pinInput.value = pin;
        }
      }
    }'''

if old_ind_change in html:
    html = html.replace(old_ind_change, new_ind_change)
    print("Updated handleIndustrySelectChange")

# 5. Fix Farmer Send Offer button and handler so it persists offer, updates button to '✓ Offer Sent', and notifies
farmer_offer_fn = '''
    // 4. BUYER REQUIREMENTS / DEMAND (FEATURE 4)
    let sentOffers = new Set();

    function handleFarmerSendOffer(reqId, btnElement) {
      if (!currentUser) return;
      if (!store.offers) store.offers = [];

      let req = null;
      if (store.requirements) {
        req = store.requirements.find(r => r.id === reqId);
      }

      const offerObj = {
        id: Date.now(),
        requirement_id: reqId,
        farmer_id: currentUser.id,
        farmer_name: currentUser.name,
        farmer_phone: currentUser.phone || "",
        farmer_location: currentUser.location || currentUser.village || "Sanand",
        material_name: req ? req.material_name : "Agricultural Residue",
        buyer_id: req ? req.buyer_id : null,
        buyer_name: req ? req.buyer_name : "Buyer",
        status: "pending",
        date: new Date().toISOString().split('T')[0]
      };

      store.offers.push(offerObj);
      sentOffers.add(reqId);
      persist();

      if (btnElement) {
        btnElement.innerHTML = "✓ Offer Sent";
        btnElement.className = "px-4 py-1.5 bg-emerald-100 text-emerald-800 font-black rounded-xl text-[11px] border border-emerald-300 cursor-default pointer-events-none";
      }

      alert("🎉 Offer Sent Successfully!\\n\\nYour stock availability offer has been sent to " + (req ? req.buyer_name : "the buyer") + ". The buyer will be notified and can now proceed with your offer.");
    }
    window.handleFarmerSendOffer = handleFarmerSendOffer;
'''

old_farmer_offer_block = '''    // 4. BUYER REQUIREMENTS / DEMAND (FEATURE 4)
    let sentOffers = new Set();

    function handleExpressInterest(reqId, btnElement) {
      sentOffers.add(reqId);
      if (btnElement) {
        btnElement.innerHTML = "✓ Offer Sent";
        btnElement.className = "px-4 py-1.5 bg-emerald-100 text-emerald-800 font-black rounded-xl text-[11px] border border-emerald-300 cursor-default pointer-events-none";
      }
      alert("✅ Offer sent to buyer! The buyer has been notified of your stock availability.");
    }'''

if old_farmer_offer_block in html:
    html = html.replace(old_farmer_offer_block, farmer_offer_fn)
    print("Replaced handleExpressInterest with handleFarmerSendOffer")
else:
    print("WARNING: old_farmer_offer_block not found")

# Replace button in renderFarmerBuyerDemands
old_demand_btn = '''        const isSent = sentOffers.has(req.id);
        const btnHtml = isSent 
          ? `<button class="px-4 py-1.5 bg-emerald-100 text-emerald-800 font-black rounded-xl text-[11px] border border-emerald-300 cursor-default pointer-events-none">✓ Offer Sent</button>`
          : `<button onclick="handleExpressInterest(${req.id}, this)" class="px-4 py-1.5 bg-agri-700 hover:bg-agri-800 text-white font-black rounded-xl text-[11px] shadow-xs transition active:scale-95">Express Interest / Send Offer</button>`;'''

new_demand_btn = '''        const hasOffer = (sentOffers && sentOffers.has(req.id)) || (store.offers && store.offers.some(o => o.requirement_id === req.id && currentUser && o.farmer_id === currentUser.id));
        const btnHtml = hasOffer 
          ? `<button class="px-4 py-1.5 bg-emerald-100 text-emerald-800 font-black rounded-xl text-[11px] border border-emerald-300 cursor-default pointer-events-none">✓ Offer Sent</button>`
          : `<button onclick="handleFarmerSendOffer(${req.id}, this)" class="px-4 py-1.5 bg-agri-700 hover:bg-agri-800 text-white font-black rounded-xl text-[11px] shadow-xs transition active:scale-95">Express Interest / Send Offer</button>`;'''

if old_demand_btn in html:
    html = html.replace(old_demand_btn, new_demand_btn)
    print("Updated renderFarmerBuyerDemands button to handleFarmerSendOffer")
else:
    print("WARNING: old_demand_btn not found")

# 6. Delivery Destination Address: automatically use buyer's requirement plant/delivery address
old_ob_addr = '''      const addrInput = document.getElementById("ob-delivery-address");
      if (addrInput && !addrInput.value) {
        addrInput.value = currentUser.location || "Sanand GIDC Biofuel Plant, Ahmedabad";
      }'''

new_ob_addr = '''      const addrInput = document.getElementById("ob-delivery-address");
      if (addrInput) {
        // Automatically fetch destination from buyer's requirement form delivery/plant address
        let targetReq = null;
        if (buyerAllocation.requirementId) {
          targetReq = myReqs.find(r => r.id === buyerAllocation.requirementId);
        }
        if (!targetReq && myReqs.length > 0) {
          targetReq = myReqs[0];
        }
        if (targetReq && targetReq.delivery_location) {
          addrInput.value = targetReq.delivery_location;
        } else if (currentUser && currentUser.delivery_address) {
          addrInput.value = currentUser.delivery_address;
        } else if (currentUser && currentUser.facility_address) {
          addrInput.value = currentUser.facility_address;
        } else if (!addrInput.value) {
          addrInput.value = (currentUser && currentUser.location) || "";
        }
      }'''

if old_ob_addr in html:
    html = html.replace(old_ob_addr, new_ob_addr)
    print("Updated ob-delivery-address to pull exact requirement plant/delivery address")
else:
    print("WARNING: old_ob_addr not found")

# Also update handleOBReqSelectChange
old_ob_change = '''    function handleOBReqSelectChange() {
      const sel = document.getElementById("ob-req-select");
      buyerAllocation.requirementId = sel.value ? parseInt(sel.value) : null;
    }'''

new_ob_change = '''    async function handleOBReqSelectChange() {
      const sel = document.getElementById("ob-req-select");
      buyerAllocation.requirementId = sel.value ? parseInt(sel.value) : null;
      const addrInput = document.getElementById("ob-delivery-address");
      if (addrInput && buyerAllocation.requirementId) {
        const myReqs = await getBuyerRequirementsData();
        const req = myReqs.find(r => r.id === buyerAllocation.requirementId);
        if (req && req.delivery_location) {
          addrInput.value = req.delivery_location;
        }
      }
    }'''

if old_ob_change in html:
    html = html.replace(old_ob_change, new_ob_change)
    print("Updated handleOBReqSelectChange")

# Also when creating requirement, store delivery_address on currentUser
old_create_req_loc = '''      const payload = {
        material_name: mat,
        required_quantity: qty,
        unit: "tonnes",
        target_price_max: priceMax,
        delivery_location: loc,
        required_date: reqDate,
        quality_specifications: `${moisture}, Storage: ${storage}`
      };'''

new_create_req_loc = '''      if (currentUser) {
        currentUser.delivery_address = loc;
        currentUser.facility_address = loc;
        localStorage.setItem("agriwaste_current_user", JSON.stringify(currentUser));
      }

      const payload = {
        material_name: mat,
        required_quantity: qty,
        unit: "tonnes",
        target_price_max: priceMax,
        delivery_location: loc,
        required_date: reqDate,
        quality_specifications: `${moisture}, Storage: ${storage}`
      };'''

if old_create_req_loc in html:
    html = html.replace(old_create_req_loc, new_create_req_loc)
    print("Stored delivery_address on currentUser during requirement creation")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Finished writing docs/index.html successfully")
