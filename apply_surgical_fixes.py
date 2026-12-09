import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# -------------------------------------------------------------------------
# 1. Remove stray "div>"
# -------------------------------------------------------------------------
target_stray = "</div>\n  </div>\ndiv>\n\n\n  <!-- MODAL 2: POST PROCUREMENT REQUIREMENT"
if target_stray in html:
    html = html.replace(target_stray, "</div>\n  </div>\n\n\n  <!-- MODAL 2: POST PROCUREMENT REQUIREMENT")
    print("Step 1: Removed stray div>")
else:
    # Check regex
    m = re.search(r'</div>\s*</div>\s*div>\s*<!-- MODAL 2:', html)
    if m:
        html = html[:m.start()] + "</div>\n  </div>\n\n\n  <!-- MODAL 2:" + html[m.end():]
        print("Step 1 (regex): Removed stray div>")
    else:
        print("Step 1: Stray div> not found via exact match, searching...")
        idx = html.find('div>\n\n\n  <!-- MODAL 2:')
        if idx != -1:
            html = html[:idx] + html[idx+4:]
            print("Step 1: Removed stray div> by index")

# -------------------------------------------------------------------------
# 2. Move PIN Code section to the very end of registration form
# -------------------------------------------------------------------------
pin_code_html = '''          <div id="reg-pincode-container">
            <label class="block text-xs font-bold text-slate-700 mb-1">PIN Code (6 digits) *</label>
            <input type="text" id="reg-pincode" maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white font-semibold text-slate-900" />
          </div>'''

# Remove from old position
html = re.sub(r'\s*<div id="reg-pincode-container">[\s\S]*?</div>\s*', '\n\n', html)

# Insert right before the submit button in form-register
reg_start = html.find('id="form-register"')
if reg_start != -1:
    reg_end = html.find('</form>', reg_start)
    btn_pos = html.rfind('<button type="submit"', reg_start, reg_end)
    if btn_pos != -1:
        html = html[:btn_pos] + pin_code_html + '\n\n          ' + html[btn_pos:]
        print("Step 2: Moved PIN Code section to very end of registration form")
    else:
        print("Step 2 error: submit button not found in form-register")
else:
    print("Step 2 error: form-register not found")

# -------------------------------------------------------------------------
# 3. Handle Logout & Switch Auth Tab - Clean Form Inputs
# -------------------------------------------------------------------------
old_logout = '''function handleLogout() {
      if (typeof window.closeFarmerDrawer === "function") {
        window.closeFarmerDrawer();
      }
      currentUser = null;
      authToken = null;
      localStorage.removeItem("agriwaste_jwt_token");
      localStorage.removeItem("agriwaste_current_user");
      document.getElementById("top-bar").classList.add("hidden");
      document.getElementById("bottom-nav").classList.add("hidden");
      document.getElementById("login-password").value = "";
      hideAllViews();
      document.getElementById("view-auth").classList.remove("hidden");
      switchAuthTab('login');
      // Initialize Gujarat locations and auto-pincode dropdowns
      updateRegistrationLocations();
      toggleRoleProfileInputs();
    }'''

new_logout = '''function handleLogout() {
      if (typeof window.closeFarmerDrawer === "function") {
        window.closeFarmerDrawer();
      }
      currentUser = null;
      authToken = null;
      try {
        localStorage.removeItem("agriwaste_jwt_token");
        localStorage.removeItem("agriwaste_current_user");
      } catch(e){}

      document.getElementById("top-bar").classList.add("hidden");
      document.getElementById("bottom-nav").classList.add("hidden");

      // Thoroughly clear all login and registration inputs on sign out
      const loginForm = document.getElementById("form-login");
      if (loginForm) {
        loginForm.reset();
        loginForm.querySelectorAll("input").forEach(el => el.value = "");
      }
      const regForm = document.getElementById("form-register");
      if (regForm) {
        regForm.reset();
        regForm.querySelectorAll("input, select, textarea").forEach(el => {
          if (el.tagName === "SELECT") el.selectedIndex = 0;
          else el.value = "";
        });
      }

      hideAllViews();
      const authView = document.getElementById("view-auth");
      if (authView) authView.classList.remove("hidden");
      switchAuthTab('login');
      updateRegistrationLocations();
      toggleRoleProfileInputs();
    }'''

if old_logout in html:
    html = html.replace(old_logout, new_logout)
    print("Step 3A: Replaced handleLogout")
else:
    print("Step 3A warning: old_logout exact match not found")

# Update switchAuthTab
old_switch_tab = '''function switchAuthTab(tab) {
      const err = document.getElementById("login-error-msg");
      if (err) err.classList.add("hidden");
      if (tab === 'login') {
        document.getElementById("form-login").classList.remove("hidden");
        document.getElementById("form-register").classList.add("hidden");
        document.getElementById("btn-tab-login").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-register").classList.remove("tab-active", "border-b-2");
      } else {
        document.getElementById("form-login").classList.add("hidden");
        document.getElementById("form-register").classList.remove("hidden");
        document.getElementById("btn-tab-register").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-login").classList.remove("tab-active", "border-b-2");
      }
    }'''

new_switch_tab = '''function switchAuthTab(tab) {
      const err = document.getElementById("login-error-msg");
      if (err) err.classList.add("hidden");
      if (tab === 'login') {
        document.getElementById("form-login").classList.remove("hidden");
        document.getElementById("form-register").classList.add("hidden");
        document.getElementById("btn-tab-login").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-register").classList.remove("tab-active", "border-b-2");
      } else {
        document.getElementById("form-login").classList.add("hidden");
        document.getElementById("form-register").classList.remove("hidden");
        document.getElementById("btn-tab-register").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-login").classList.remove("tab-active", "border-b-2");

        // Clear all registration fields when switching to Create Account
        if (!currentUser) {
          const regForm = document.getElementById("form-register");
          if (regForm) {
            regForm.querySelectorAll("input").forEach(el => el.value = "");
            const selVillage = document.getElementById("reg-village-select");
            if (selVillage) selVillage.selectedIndex = 0;
            const selInd = document.getElementById("reg-industry-select");
            if (selInd) selInd.selectedIndex = 0;
            const selIndType = document.getElementById("reg-industry-type-select");
            if (selIndType) selIndType.selectedIndex = 0;
            const selVeh = document.getElementById("reg-vehicle-type-select");
            if (selVeh) selVeh.selectedIndex = 0;
            const pinEl = document.getElementById("reg-pincode");
            if (pinEl) pinEl.value = "";
          }
        }
      }
    }'''

if old_switch_tab in html:
    html = html.replace(old_switch_tab, new_switch_tab)
    print("Step 3B: Replaced switchAuthTab")
else:
    print("Step 3B warning: old_switch_tab exact match not found")

# -------------------------------------------------------------------------
# 4. Buyer Express Interest / Send Offer Creates an Incoming Order
# -------------------------------------------------------------------------
old_express = '''function handleExpressInterest(listingId) {
      const l = store.listings.find(x => x.id === listingId);
      if (!l) return;

      if (!store.interests) store.interests = [];
      const exists = store.interests.some(i => i.listing_id === listingId && i.buyer_id === currentUser.id);
      if (!exists) {
        store.interests.push({
          id: Date.now(),
          listing_id: listingId,
          farmer_id: l.farmer_id,
          buyer_id: currentUser.id,
          buyer_name: currentUser.name,
          buyer_company: currentUser.company || currentUser.name,
          date: new Date().toISOString().split('T')[0]
        });
        persist();
      }

      const btn = document.getElementById("btn-interest-" + listingId);
      if (btn) {
        btn.textContent = "✓ Interested";
        btn.classList.add("bg-slate-100", "text-slate-600");
      }
      alert(`Interest expressed for ${l.farmer_name}'s ${l.material_name}. The farmer will see this notification.`);
    }'''

new_express = '''function handleExpressInterest(listingId) {
      const l = store.listings.find(x => x.id === listingId);
      if (!l) return;

      if (!store.interests) store.interests = [];
      const exists = store.interests.some(i => i.listing_id === listingId && i.buyer_id === currentUser.id);
      if (!exists) {
        store.interests.push({
          id: Date.now(),
          listing_id: listingId,
          farmer_id: l.farmer_id,
          buyer_id: currentUser.id,
          buyer_name: currentUser.name,
          buyer_company: currentUser.company || currentUser.name,
          date: new Date().toISOString().split('T')[0]
        });
      }

      // Create an incoming order / offer for the farmer
      if (!store.orders) store.orders = [];
      let existingOrder = store.orders.find(o => 
        o.buyer_id === currentUser.id && 
        (o.farmer_id === l.farmer_id || (o.items && o.items.some(i => i.listing_id === l.id))) && 
        o.status !== 'completed' && o.status !== 'rejected' && o.status !== 'cancelled'
      );

      const qty = parseFloat(l.available_quantity) || 5;
      const price = parseFloat(l.price_per_unit) || 1500;
      const totalAmt = qty * price;
      const ordNum = "ORD-" + Math.floor(100 + Math.random() * 900);

      if (!existingOrder) {
        const newOffer = {
          id: Date.now(),
          order_number: ordNum,
          farmer_id: l.farmer_id,
          farmer_name: l.farmer_name || "Farmer",
          farmer_phone: l.farmer_phone || "+91 98765 43210",
          collection_location: l.location_name || l.location || "Sanand, Gujarat",
          buyer_id: currentUser.id,
          buyer_name: currentUser.company || currentUser.name || "Industrial Buyer",
          buyer: currentUser.company || currentUser.name || "Industrial Buyer",
          buyer_phone: currentUser.phone || "+91 98251 00000",
          delivery_address: currentUser.address || currentUser.facility_address || currentUser.location || "Biofuel Plant, Ahmedabad",
          material_name: l.material_name,
          quantity: qty,
          total_quantity: qty,
          unit: l.unit || "tonnes",
          agreed_price: price,
          total_amount: totalAmt,
          status: "awaiting_confirmation",
          payment_status: "pending",
          date: new Date().toISOString().split('T')[0],
          items: [{
            id: Date.now(),
            listing_id: l.id,
            farmer_id: l.farmer_id,
            farmer_name: l.farmer_name,
            material_name: l.material_name,
            quantity: qty,
            agreed_price: price,
            location: l.location_name
          }]
        };
        store.orders.unshift(newOffer);
      }

      persist();

      const btn = document.getElementById("btn-interest-" + listingId);
      if (btn) {
        btn.textContent = "✓ Offer Sent";
        btn.classList.remove("bg-harvest-50", "text-harvest-700");
        btn.classList.add("bg-emerald-100", "text-emerald-800", "border-emerald-200");
      }

      alert(`🎉 Purchase Offer Sent to Farmer!\\n\\nOffer of ${qty} Tonnes of ${l.material_name} for ₹${totalAmt.toLocaleString()} has been sent to ${l.farmer_name}.\\n\\nThe farmer can now review and Accept or Decline your offer from their dashboard.`);
    }'''

if old_express in html:
    html = html.replace(old_express, new_express)
    print("Step 4: Replaced handleExpressInterest with order creation")
else:
    print("Step 4 warning: old_express exact match not found")

# -------------------------------------------------------------------------
# 5. Farmer Home Dashboard - Prominent Accept / Decline Actions
# -------------------------------------------------------------------------
# Replace renderFarmerHomeKPIs
fhome_kpi_regex = r'function renderFarmerHomeKPIs\(\)\s*\{[\s\S]*?\n    \}'
new_farmer_home_kpis = '''function renderFarmerHomeKPIs() {
      if (!currentUser) return;
      let myListings = (store.listings || []).filter(l => l.farmer_id === currentUser.id);
      let myOrders = (store.orders || []).filter(o => 
        o.farmer_id === currentUser.id || (o.items && o.items.some(i => i.farmer_id === currentUser.id))
      );
      let buyerReqs = store.requirements || [];

      const activeListings = myListings.filter(l => l.status === 'available');
      const totalTonnes = activeListings.reduce((sum, l) => sum + (parseFloat(l.available_quantity) || 0), 0);
      const activeBuyerDemands = buyerReqs.filter(r => r.status === 'open' || r.status === 'partially_fulfilled');
      const activeOrders = myOrders.filter(o => ['pending', 'awaiting_confirmation', 'confirmed', 'pickup_scheduled', 'collected', 'in_transit'].includes(o.status));
      const pendingPickups = myOrders.filter(o => ['confirmed', 'pickup_scheduled'].includes(o.status));

      // Update KPI cards
      const elListings = document.getElementById("f-kpi-listings");
      if (elListings) elListings.textContent = activeListings.length;
      const elTonnes = document.getElementById("f-kpi-tonnes");
      if (elTonnes) elTonnes.textContent = totalTonnes.toFixed(1) + " T";
      const elInterests = document.getElementById("f-kpi-interests");
      if (elInterests) elInterests.textContent = activeBuyerDemands.length;
      const elOrders = document.getElementById("f-kpi-orders");
      if (elOrders) elOrders.textContent = activeOrders.length;
      const elCollections = document.getElementById("f-kpi-collections");
      if (elCollections) elCollections.textContent = pendingPickups.length;

      // Home Orders Preview: Show prominent Accept/Decline action for pending offers
      const ordPreview = document.getElementById("f-home-orders-preview");
      if (ordPreview) {
        ordPreview.innerHTML = "";
        if (myOrders.length === 0) {
          ordPreview.innerHTML = `<div class="p-4 bg-white rounded-2xl border border-dashed border-slate-200 text-center text-xs text-slate-500">No active buyer orders. When an industry sends an offer for your residue, it appears here.</div>`;
        } else {
          myOrders.slice(0, 3).forEach(o => {
            const isPending = o.status === 'pending' || o.status === 'awaiting_confirmation' || o.status === 'pending_farmer';
            const isTransit = o.status === 'in_transit';
            const isDelivered = o.status === 'delivered';
            const isCompleted = o.status === 'completed';

            if (isPending) {
              ordPreview.innerHTML += `
                <div class="p-4 bg-amber-50/90 border-2 border-amber-300 rounded-2xl shadow-xs space-y-2.5 text-xs">
                  <div class="flex justify-between items-start">
                    <div>
                      <span class="text-[9px] font-black uppercase text-amber-900 bg-amber-200 px-2 py-0.5 rounded-full inline-block mb-1 animate-pulse">
                        🔔 New Buyer Offer Received!
                      </span>
                      <div class="text-sm font-black text-slate-900">${o.material_name} (${o.quantity || o.total_quantity} Tonnes)</div>
                      <div class="text-[11px] text-slate-600 mt-0.5">
                        Buyer: <b>${o.buyer_name || o.buyer || 'Industrial Buyer'}</b> (📞 ${o.buyer_phone || '+91 98251 00000'})
                      </div>
                      <div class="text-[10px] text-slate-500 mt-0.5">Delivery Plant: 📍 ${o.delivery_address || 'Plant'}</div>
                    </div>
                    <div class="text-right">
                      <span class="text-sm font-black text-emerald-700 block">₹${(o.total_amount || 0).toLocaleString()}</span>
                      <span class="text-[10px] text-slate-500">@ ₹${o.agreed_price}/T</span>
                    </div>
                  </div>

                  <!-- Two Action Buttons: Accept / Decline -->
                  <div class="flex gap-2 pt-1 border-t border-amber-200">
                    <button onclick="handleFarmerAcceptOrder(${o.id})" class="flex-1 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-black rounded-xl text-xs shadow-xs transition active:scale-95 flex items-center justify-center gap-1.5">
                      <span>✅</span> Accept Offer &amp; Assign Transporter
                    </button>
                    <button onclick="handleFarmerRejectOrder(${o.id})" class="px-4 py-2 bg-white border border-red-200 hover:bg-red-50 text-red-600 font-bold rounded-xl text-xs transition active:scale-95">
                      ❌ Decline
                    </button>
                  </div>
                </div>
              `;
            } else {
              ordPreview.innerHTML += `
                <div class="p-3.5 bg-white rounded-2xl border border-slate-200 shadow-xs flex justify-between items-center text-xs">
                  <div>
                    <div class="flex items-center gap-1.5">
                      <span class="font-black text-slate-900">${o.material_name} (${o.quantity || o.total_quantity} T)</span>
                      <span class="text-[9px] font-black uppercase px-2 py-0.5 rounded-full ${isTransit ? 'bg-purple-100 text-purple-800' : isDelivered ? 'bg-indigo-100 text-indigo-800' : isCompleted ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'}">
                        ${isTransit ? '🚛 In Transit' : isDelivered ? '🏁 Delivered' : isCompleted ? '✓ Paid' : 'Confirmed'}
                      </span>
                    </div>
                    <div class="text-[11px] text-slate-600 mt-0.5">
                      Buyer: <b>${o.buyer_name || o.buyer}</b> • Transporter: <b>${o.transporter_name || 'Fleet Assigned'}</b> (${o.vehicle_no || 'GJ-01'})
                    </div>
                  </div>
                  <div class="flex items-center gap-1.5">
                    <button onclick="switchFarmerSubTab('orders')" class="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-[10px] font-bold">
                      View
                    </button>
                  </div>
                </div>
              `;
            }
          });
        }
      }

      // Home Demands Preview
      const demPreview = document.getElementById("f-home-demands-preview");
      if (demPreview) {
        demPreview.innerHTML = "";
        if (activeBuyerDemands.length === 0) {
          demPreview.innerHTML = `<div class="p-4 bg-white rounded-2xl border border-dashed border-slate-200 text-center text-xs text-slate-500">No buyer demands currently open.</div>`;
        } else {
          activeBuyerDemands.slice(0, 3).forEach(r => {
            demPreview.innerHTML += `
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs flex justify-between items-center text-xs">
                <div>
                  <div class="font-black text-slate-900">${r.material_name}</div>
                  <div class="text-[11px] text-slate-500">Need: <b>${r.required_quantity} T</b> • Max: ₹${r.target_price_max}/T</div>
                </div>
                <button onclick="openAddResidueModal(); document.getElementById('add-material').value='${r.material_name}';" class="px-2.5 py-1 bg-agri-50 hover:bg-agri-100 text-agri-700 font-bold rounded-lg text-[10px] border border-agri-200">
                  Supply This
                </button>
              </div>
            `;
          });
        }
      }
    }'''

if re.search(fhome_kpi_regex, html):
    html = re.sub(fhome_kpi_regex, new_farmer_home_kpis, html, count=1)
    print("Step 5: Updated renderFarmerHomeKPIs")
else:
    print("Step 5 warning: renderFarmerHomeKPIs not matched")

# -------------------------------------------------------------------------
# 6. Farmer Accepts Order - Creates Job for Any Aggregator
# -------------------------------------------------------------------------
accept_order_regex = r'async function handleFarmerAcceptOrder\(orderId\)\s*\{[\s\S]*?\n    \}'
new_farmer_accept = '''async function handleFarmerAcceptOrder(orderId) {
      if (!store.orders) store.orders = [];
      const order = store.orders.find(o => o.id === orderId);
      if (!order) return;

      order.status = 'confirmed';
      order.farmer_accepted = true;
      order.current_milestone = "Order Accepted by Farmer - Transporter Dispatched";

      // Create or update transport job for Aggregators
      if (!store.transportJobs) store.transportJobs = [];
      let job = store.transportJobs.find(j => j.order_id === orderId);
      if (!job) {
        job = {
          id: Date.now() + Math.floor(Math.random() * 100),
          order_id: order.id,
          order_number: order.order_number || ('#ORD-' + order.id),
          aggregator_id: null, // Null allows ANY aggregator to see and accept this job!
          transporter_name: "Awaiting Transporter Acceptance",
          vehicle_type: "Commercial Agro Transport",
          vehicle_number: "To Be Assigned",
          driver_phone: "To Be Assigned",
          farmer_id: order.farmer_id || (currentUser ? currentUser.id : null),
          farmer_name: order.farmer_name || (currentUser ? currentUser.name : "Farmer"),
          farmer_phone: order.farmer_phone || (currentUser ? currentUser.phone : "+91 98765 43210"),
          farmer_location: order.collection_location || (currentUser ? currentUser.village : "Sanand, Gujarat"),
          pickup_location: order.collection_location || (currentUser ? currentUser.village : "Sanand, Gujarat"),
          buyer_id: order.buyer_id,
          buyer_name: order.buyer_name || order.buyer || "Industrial Buyer",
          buyer_phone: order.buyer_phone || "+91 98251 00000",
          delivery_location: order.delivery_address || "Biofuel Plant, Ahmedabad, Gujarat",
          waste_type: order.material_name,
          expected_quantity: order.total_quantity || order.quantity,
          scheduled_pickup_date: "Today",
          status: "assigned", // 'assigned' ensures it appears under Assigned Jobs
          current_milestone: "Request Dispatched - Awaiting Transporter Acceptance",
          estimated_cost: Math.round((order.total_quantity || order.quantity || 2) * 500),
          assigned_at: new Date().toISOString()
        };
        store.transportJobs.unshift(job);
      } else {
        job.status = "assigned";
        job.current_milestone = "Request Dispatched - Awaiting Transporter Acceptance";
      }

      // Automatically decrease available quantity of the farmer's listing
      if (store.listings) {
        const listing = store.listings.find(l => 
          (l.farmer_id === order.farmer_id || (currentUser && l.farmer_id === currentUser.id)) && 
          l.material_name === order.material_name && 
          l.status === 'available'
        );
        if (listing) {
          listing.available_quantity = Math.max(0, listing.available_quantity - (order.quantity || order.total_quantity || 1.5));
          if (listing.available_quantity === 0) listing.status = 'reserved';
          else listing.status = 'partially_reserved';
        }
      }

      persist();
      alert(`✅ Offer Accepted!\\n\\nTransport job for ${order.material_name} (${order.total_quantity || order.quantity} Tonnes) has been sent to Transporters/Aggregators.\\n\\nWhen a transporter logs in and accepts the job, their vehicle number plate, driver phone, and live tracking will appear on both your screen and the buyer's screen.`);
      renderFarmerMyOrders();
      renderFarmerHomeKPIs();
      if (typeof renderFarmerAllListings === 'function') renderFarmerAllListings(currentListingFilter);
    }'''

if re.search(accept_order_regex, html):
    html = re.sub(accept_order_regex, new_farmer_accept, html, count=1)
    print("Step 6: Updated handleFarmerAcceptOrder")
else:
    print("Step 6 warning: handleFarmerAcceptOrder not matched")

# -------------------------------------------------------------------------
# 7. Transporter Accepts Job -> Binds Vehicle & Live Tracking
# -------------------------------------------------------------------------
accept_transport_regex = r'function handleAcceptTransportJob\(jobId\)\s*\{[\s\S]*?\n    \}'
new_accept_transport = '''function handleAcceptTransportJob(jobId) {
      if (!store.transportJobs) store.transportJobs = [];
      const j = store.transportJobs.find(x => x.id === jobId);
      if (!j) return;

      j.status = "in_transit";
      j.aggregator_id = currentUser.id;
      j.transporter_name = currentUser.name;
      j.vehicle_number = currentUser.vehicle_number || currentUser.vehicle_no || "GJ-01-XX-9999";
      j.vehicle_type = currentUser.vehicle_type || currentUser.fleet || "Heavy Commercial Truck";
      j.driver_name = currentUser.name;
      j.driver_phone = currentUser.phone || "+91 98981 23456";
      j.current_milestone = "Out for Farm Pickup";
      j.started_at = new Date().toISOString();

      const o = (store.orders || []).find(x => x.id === j.order_id);
      if (o) {
        o.status = "in_transit";
        o.transporter_id = currentUser.id;
        o.transporter_name = currentUser.name;
        o.driver_name = currentUser.name;
        o.driver_phone = currentUser.phone || "+91 98981 23456";
        o.vehicle_no = j.vehicle_number;
        o.current_milestone = "Out for Farm Pickup";
      }

      persist();
      renderAggregatorAssignedJobs();
      renderAggregatorDashboard();
      switchAggregatorTab('active');

      alert(`🎉 Transport Job Accepted!\\n\\nThe trip has begun! Your vehicle (${j.vehicle_number}) is now assigned to this deal.\\nLive tracking is now visible to both Farmer (${j.farmer_name}) and Buyer (${j.buyer_name}).`);
    }'''

if re.search(accept_transport_regex, html):
    html = re.sub(accept_transport_regex, new_accept_transport, html, count=1)
    print("Step 7: Updated handleAcceptTransportJob")
else:
    print("Step 7 warning: handleAcceptTransportJob not matched")

# -------------------------------------------------------------------------
# 8. Transporter Delivers Trip -> Notifies Both Farmer & Buyer
# -------------------------------------------------------------------------
deliver_job_regex = r'function handleDeliverTransportJob\(jobId\)\s*\{[\s\S]*?\n    \}'
new_deliver_job = '''function handleDeliverTransportJob(jobId) {
      const job = store.transportJobs.find(j => j.id === jobId);
      if (!job) return;

      if (!confirm(`Confirm arrival and delivery of ${job.actual_quantity || job.expected_quantity} Tonnes of ${job.waste_type} at ${job.buyer_name} (${job.delivery_location})?`)) return;

      job.status = 'delivered';
      job.current_milestone = "Delivered to Factory";
      job.delivered_at = new Date().toISOString();

      const order = store.orders.find(o => o.id === job.order_id);
      if (order) {
        order.status = 'delivered';
        order.current_milestone = "Delivered to Factory";
        order.delivered_at = new Date().toISOString();
      }

      persist();
      alert(`🏁 Material Delivered!\\n\\nDelivered to ${job.buyer_name}.\\nBoth Buyer and Farmer have received notifications that the trip is completed! Once the buyer confirms delivery, payment will be released and official receipts will be generated.`);
      renderAggregatorActiveTrips();
      renderAggregatorDashboard();
    }'''

if re.search(deliver_job_regex, html):
    html = re.sub(deliver_job_regex, new_deliver_job, html, count=1)
    print("Step 8: Updated handleDeliverTransportJob")
else:
    print("Step 8 warning: handleDeliverTransportJob not matched")

# -------------------------------------------------------------------------
# 9. Farmer Listing Creation Includes Phone & Resets Inputs
# -------------------------------------------------------------------------
create_listing_regex = r'function handleCreateListing\(e\)\s*\{[\s\S]*?\n    \}'
new_create_listing = '''function handleCreateListing(e) {
      e.preventDefault();
      const mat = document.getElementById("add-material").value.trim();
      const qty = parseFloat(document.getElementById("add-qty").value);
      const price = parseFloat(document.getElementById("add-price").value);
      const loc = document.getElementById("add-location").value.trim();
      const storage = document.getElementById("add-storage").value;
      const moist = document.getElementById("add-moisture").value;

      if (!store.listings) store.listings = [];
      store.listings.unshift({
        id: Date.now(),
        farmer_id: currentUser.id,
        farmer_name: currentUser.name,
        farmer_phone: currentUser.phone || "+91 98765 43210",
        material_name: mat,
        available_quantity: qty,
        estimated_quantity: qty,
        unit: "tonnes",
        price_per_unit: price,
        location_name: loc,
        storage_type: storage,
        moisture_condition: moist,
        image_url: uploadedResidueImage || null,
        status: "available"
      });
      persist();

      closeAddResidueModal();
      document.getElementById("add-material").value = "";
      document.getElementById("add-qty").value = "";
      document.getElementById("add-price").value = "";
      document.getElementById("add-location").value = "";

      alert(`🎉 Crop Residue Listed Successfully!\\n\\nBuyers searching for ${mat} in Gujarat can now see your supply and send purchase offers.`);
      renderFarmerHomeKPIs();
      if (typeof renderFarmerAllListings === 'function') renderFarmerAllListings(currentListingFilter);
    }'''

if re.search(create_listing_regex, html):
    html = re.sub(create_listing_regex, new_create_listing, html, count=1)
    print("Step 9: Updated handleCreateListing")
else:
    print("Step 9 warning: handleCreateListing not matched")

# Bump fresh storage key
html = re.sub(r'const FRESH_STORAGE_KEY = "[^"]+";', 'const FRESH_STORAGE_KEY = "agriwaste_fresh_launch_v14";', html)
html = html.replace('agriwaste_store_v12', 'agriwaste_store_v14')
html = html.replace('agriwaste_store_v13', 'agriwaste_store_v14')

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("ALL SURGICAL REPLACEMENTS COMPLETED!")
