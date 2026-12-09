import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update FRESH_STORAGE_KEY to v12 to clear any old cached sessions across browsers
html = re.sub(r'const FRESH_STORAGE_KEY = "[^"]+";', 'const FRESH_STORAGE_KEY = "agriwaste_fresh_launch_v12";', html)
html = html.replace('agriwaste_store_v10', 'agriwaste_store_v12')

# 2. Update initApp to NEVER auto-login to Ramesh or anyone on link open
old_init_regex = r'async function initApp\(\)\s*\{[\s\S]*?\n    \}'
new_init_app = '''async function initApp() {
      // Clean launch: Always show the Login/Sign Up page on initial launch
      currentUser = null;
      authToken = null;
      try {
        localStorage.removeItem("agriwaste_current_user");
        localStorage.removeItem("agriwaste_jwt_token");
      } catch(e){}
      
      hideAllViews();
      const authView = document.getElementById("view-auth");
      if (authView) authView.classList.remove("hidden");
      const topBar = document.getElementById("top-bar");
      if (topBar) topBar.classList.add("hidden");
      const bottomNav = document.getElementById("bottom-nav");
      if (bottomNav) bottomNav.classList.add("hidden");

      // Reset login and register form inputs so they are completely empty
      const loginUserEl = document.getElementById("login-username");
      if (loginUserEl) loginUserEl.value = "";
      const loginPassEl = document.getElementById("login-password");
      if (loginPassEl) loginPassEl.value = "";
      const regForm = document.getElementById("form-register");
      if (regForm) regForm.reset();
    }'''

if re.search(old_init_regex, html):
    html = re.sub(old_init_regex, new_init_app, html, count=1)
    print("Updated initApp successfully")
else:
    print("initApp not found")

# 3. Update getAggregatorJobsData so aggregator sees open assigned jobs
old_agg_jobs_regex = r'async function getAggregatorJobsData\(\)\s*\{[\s\S]*?\n    \}'
new_agg_jobs = '''async function getAggregatorJobsData() {
      if (isBackendLive && authToken) {
        try {
          return await apiRequest('/transport/jobs');
        } catch(e){}
      }
      return (store.transportJobs || []).filter(j => !j.aggregator_id || (currentUser && j.aggregator_id === currentUser.id));
    }'''

if re.search(old_agg_jobs_regex, html):
    html = re.sub(old_agg_jobs_regex, new_agg_jobs, html, count=1)
    print("Updated getAggregatorJobsData successfully")
else:
    print("getAggregatorJobsData not found")

# 4. Update handleFarmerAcceptOrder to create / assign transport job
farmer_accept_regex = r'async function handleFarmerAcceptOrder\(orderId\)\s*\{[\s\S]*?\n    \}'
new_farmer_accept = '''async function handleFarmerAcceptOrder(orderId) {
      if (!store.orders) store.orders = [];
      const order = store.orders.find(o => o.id === orderId);
      if (!order) return;

      order.status = 'confirmed';
      order.farmer_accepted = true;
      order.current_milestone = "Order Accepted - Transporter Assigned";

      // Create or update transport job for Aggregator
      if (!store.transportJobs) store.transportJobs = [];
      let job = store.transportJobs.find(j => j.order_id === orderId);
      if (!job) {
        job = {
          id: Date.now() + Math.floor(Math.random() * 100),
          order_id: order.id,
          order_number: order.order_number || ('#ORD-' + order.id),
          aggregator_id: null,
          transporter_name: "Pending Aggregator Acceptance",
          vehicle_type: "Commercial Agro Transport",
          vehicle_number: "GJ-01-AB-1234",
          driver_phone: "+91 98981 23456",
          farmer_id: order.farmer_id || (currentUser ? currentUser.id : null),
          farmer_name: order.farmer_name || (currentUser ? currentUser.name : "Farmer"),
          farmer_phone: order.farmer_phone || (currentUser ? currentUser.phone : "+91 98765 43210"),
          farmer_location: order.collection_location || (currentUser ? currentUser.village : "Sanand, Ahmedabad"),
          buyer_id: order.buyer_id,
          buyer_name: order.buyer_name || order.buyer || "Industrial Buyer",
          buyer_phone: order.buyer_phone || "+91 98251 00000",
          pickup_location: order.collection_location || (currentUser ? currentUser.village : "Sanand, Ahmedabad"),
          delivery_location: order.delivery_address || "Biofuel Plant, Ahmedabad",
          waste_type: order.material_name,
          expected_quantity: order.total_quantity || order.quantity,
          scheduled_pickup_date: "Today",
          status: "assigned",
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
      if (store.listings && currentUser) {
        const listing = store.listings.find(l => l.farmer_id === currentUser.id && l.material_name === order.material_name && l.status === 'available');
        if (listing) {
          listing.available_quantity = Math.max(0, listing.available_quantity - (order.quantity || order.total_quantity || 1.5));
          if (listing.available_quantity === 0) listing.status = 'reserved';
          else listing.status = 'partially_reserved';
        }
      }

      persist();
      alert("✅ Order Accepted!\\n\\nTransport request has been dispatched to Aggregators. When the aggregator accepts the request, the trip begins and live vehicle tracking is shared with you and the buyer.");
      renderFarmerMyOrders();
      renderFarmerHomeKPIs();
      if (typeof renderFarmerAllListings === 'function') renderFarmerAllListings(currentListingFilter);
    }'''

if re.search(farmer_accept_regex, html):
    html = re.sub(farmer_accept_regex, new_farmer_accept, html, count=1)
    print("Updated handleFarmerAcceptOrder successfully")
else:
    print("handleFarmerAcceptOrder not found")

# 5. Update renderFarmerMyOrders to show status, notifications, and View Receipt button
farmer_orders_regex = r'function renderFarmerMyOrders\(\)\s*\{[\s\S]*?\n    \}'
new_farmer_orders = '''function renderFarmerMyOrders() {
      const container = document.getElementById("farmer-my-orders-container");
      if (!container) return;

      const myOrders = (store.orders || []).filter(o => currentUser && o.farmer_id === currentUser.id);

      container.innerHTML = "";
      if (myOrders.length === 0) {
        container.innerHTML = `<div class="p-6 bg-white rounded-2xl border border-dashed border-slate-300 text-center text-xs text-slate-500 shadow-xs">No orders received yet. Incoming orders from industrial buyers will appear here.</div>`;
        return;
      }

      myOrders.forEach(o => {
        const isPending = o.status === 'pending' || o.status === 'awaiting_confirmation' || o.status === 'pending_farmer';
        const isConfirmed = o.status === 'confirmed' || o.status === 'pickup_scheduled';
        const isInTransit = o.status === 'in_transit';
        const isDelivered = o.status === 'delivered';
        const isCompleted = o.status === 'completed';

        const statusBadge = 
          isPending ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-amber-100 text-amber-800 animate-pulse">Action Required: Pending</span>' :
          isConfirmed ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-blue-100 text-blue-800">Accepted • Transporter Assigned</span>' :
          isInTransit ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-purple-100 text-purple-800">🚛 In Transit</span>' :
          isDelivered ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-indigo-100 text-indigo-800">🏁 Delivered to Plant</span>' :
          isCompleted ? '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-emerald-100 text-emerald-800">✓ Completed &amp; Settled</span>' :
          '<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase bg-red-100 text-red-800">Rejected</span>';

        container.innerHTML += `
          <div class="p-4 bg-white rounded-2xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-start">
              <div>
                <div class="flex items-center gap-2">
                  <span class="font-black text-slate-900 text-sm">Order #${o.id}</span>
                  ${statusBadge}
                </div>
                <div class="text-[11px] text-slate-600 mt-1">
                  Buyer: <b>${o.buyer_name || o.buyer || 'Industrial Buyer'}</b> (📞 ${o.buyer_phone || '+91 98251 00000'})
                </div>
              </div>
              <div class="text-right">
                <span class="text-sm font-black text-agri-700">₹${(o.total_amount || 0).toLocaleString()}</span>
                <div class="text-[10px] text-slate-400">Total Payout</div>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2 p-2.5 bg-slate-50 rounded-xl text-[10px] text-slate-700">
              <div>🌾 <b>Residue:</b> ${o.material_name}</div>
              <div>⚖️ <b>Quantity:</b> ${o.quantity || o.total_quantity} Tonnes</div>
              <div>💰 <b>Agreed Price:</b> ₹${o.agreed_price || o.price_per_unit || Math.round((o.total_amount || 0)/(o.quantity||o.total_quantity||1))}/T</div>
              <div>🚛 <b>Transporter:</b> ${o.transporter_name || 'Assigned Logistics Partner'}</div>
              <div class="col-span-2">📍 <b>Collection Location:</b> ${o.collection_location || 'Sanand Farm, Gujarat'}</div>
              <div class="col-span-2">🏭 <b>Delivery Address:</b> ${o.delivery_address || 'Biofuel Plant, Gujarat'}</div>
            </div>

            ${isDelivered ? `
              <div class="p-2.5 bg-amber-50 border border-amber-200 rounded-xl text-amber-900 text-[11px] font-bold flex items-center gap-1.5">
                <span>🔔</span>
                <span><b>Trip Completed!</b> Goods delivered at factory. Awaiting buyer payment confirmation.</span>
              </div>
            ` : ''}

            ${isPending ? `
              <div class="flex gap-2 pt-1 border-t border-slate-100">
                <button onclick="handleFarmerAcceptOrder(${o.id})" class="flex-1 py-2 bg-emerald-600 hover:bg-emerald-700 text-white font-black rounded-xl text-xs shadow-xs transition active:scale-95">
                  ✅ Accept Order Request
                </button>
                <button onclick="handleFarmerRejectOrder(${o.id})" class="px-4 py-2 bg-red-50 hover:bg-red-100 text-red-600 border border-red-200 font-bold rounded-xl text-xs transition active:scale-95">
                  ❌ Reject
                </button>
              </div>
            ` : `
              <div class="flex justify-between items-center pt-1 border-t border-slate-100 text-[10px] text-slate-500">
                <span>Payment Status: <b class="font-black ${isCompleted ? 'text-emerald-700' : 'text-amber-700'}">${isCompleted ? 'Completed & Paid' : 'Pending Escrow Release'}</b></span>
                <div class="flex items-center gap-2">
                  <button onclick="switchFarmerSubTab('tracking')" class="text-agri-700 font-bold hover:underline flex items-center gap-1">
                    <span>🚛</span> Track Vehicle ➔
                  </button>
                  ${isCompleted ? `
                    <button onclick="openReceiptModal(${o.id})" class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-lg text-[10px] shadow-2xs">
                      📄 View Receipt
                    </button>
                  ` : ''}
                </div>
              </div>
            `}
          </div>
        `;
      });
    }'''

if re.search(farmer_orders_regex, html):
    html = re.sub(farmer_orders_regex, new_farmer_orders, html, count=1)
    print("Updated renderFarmerMyOrders successfully")
else:
    print("renderFarmerMyOrders not found")

# 6. Update renderFarmerProfile to populate #farmer-receipts-container
fprof_regex = r'function renderFarmerProfile\(\)\s*\{[\s\S]*?\n    \}'
new_fprof = '''function renderFarmerProfile() {
      if (!currentUser) return;
      document.getElementById("f-prof-fullname").textContent = currentUser.name;
      document.getElementById("f-prof-loc-tag").textContent = "📍 " + (currentUser.location || "Sanand Taluka, Ahmedabad");
      document.getElementById("f-input-name").value = currentUser.name || "";
      document.getElementById("f-input-phone").value = currentUser.phone || "+91 98250 12345";
      document.getElementById("f-input-email").value = currentUser.email || "—";
      document.getElementById("f-input-village").value = currentUser.village || "Sanand";
      document.getElementById("f-input-district").value = currentUser.district || "Ahmedabad";
      document.getElementById("f-input-state").value = currentUser.state || "Gujarat";
      document.getElementById("f-input-lang").value = currentUser.preferred_language || "English";

      // Populate Official Receipts & Invoices
      const rContainer = document.getElementById("farmer-receipts-container");
      const rBadge = document.getElementById("farmer-receipts-count");
      if (rContainer) {
        const completedOrders = (store.orders || []).filter(o => o.farmer_id === currentUser.id && o.status === 'completed');
        if (rBadge) rBadge.textContent = `${completedOrders.length} Receipts`;
        if (completedOrders.length === 0) {
          rContainer.innerHTML = `<div class="p-3 bg-slate-50 rounded-xl text-center text-slate-400 text-[11px]">No official receipts generated yet. Receipts appear automatically when orders are delivered and payment is confirmed.</div>`;
        } else {
          rContainer.innerHTML = completedOrders.map(o => `
            <div class="p-3 bg-slate-50 hover:bg-slate-100/80 rounded-2xl border border-slate-200 flex justify-between items-center transition">
              <div>
                <div class="flex items-center gap-1.5">
                  <span class="font-black text-slate-900 text-xs">RCP-${o.order_number || o.id}</span>
                  <span class="px-1.5 py-0.2 rounded text-[9px] font-black uppercase bg-emerald-100 text-emerald-800">Paid</span>
                </div>
                <div class="text-[10px] text-slate-500 mt-0.5">
                  Buyer: <b>${o.buyer_name || o.buyer || 'Buyer'}</b> • ${o.material_name} (${o.total_quantity || o.quantity}T)
                </div>
              </div>
              <div class="text-right">
                <span class="font-black text-emerald-700 text-xs block">₹${(o.total_amount || 0).toLocaleString()}</span>
                <button onclick="openReceiptModal(${o.id})" class="mt-1 px-2.5 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-[10px] font-bold shadow-2xs">
                  📄 View Receipt
                </button>
              </div>
            </div>
          `).join('');
        }
      }
    }'''

if re.search(fprof_regex, html):
    html = re.sub(fprof_regex, new_fprof, html, count=1)
    print("Updated renderFarmerProfile successfully")
else:
    print("renderFarmerProfile not found")

# 7. Update renderBuyerProfile to populate #buyer-receipts-container
bprof_regex = r'function renderBuyerProfile\(\)\s*\{[\s\S]*?\n    \}'
new_bprof = '''function renderBuyerProfile() {
      if (!currentUser) return;
      const comp = currentUser.company || currentUser.name || "Gujarat BioPower Ltd";
      const name = currentUser.contact_person || currentUser.name || "Vikram Mehta";
      const profileId = currentUser.profile_id || "AGY-BYR-2001";

      document.getElementById("bprof-company-name").textContent = comp;
      document.getElementById("bprof-badge-id").textContent = profileId;
      document.getElementById("bprof-location-tag").textContent = "📍 " + (currentUser.location || "Sanand GIDC Biofuel Plant, Ahmedabad");

      document.getElementById("bprof-disp-company").textContent = comp;
      document.getElementById("bprof-disp-name").textContent = name;
      document.getElementById("bprof-disp-phone").textContent = currentUser.phone || "+91 98251 98765";
      document.getElementById("bprof-disp-email").textContent = currentUser.email || "buyer@biopower.com";
      document.getElementById("bprof-disp-industry").textContent = currentUser.industry || "Biofuel & Biomass Power";
      document.getElementById("bprof-disp-address").textContent = currentUser.address || "Plot 42, Sanand GIDC Biofuel Corridor";
      document.getElementById("bprof-disp-district").textContent = currentUser.district || "Ahmedabad";
      document.getElementById("bprof-disp-state").textContent = currentUser.state || "Gujarat";

      // Populate Procurement Invoices & Receipts
      const brContainer = document.getElementById("buyer-receipts-container");
      const brBadge = document.getElementById("buyer-receipts-count");
      if (brContainer) {
        const completedOrders = (store.orders || []).filter(o => o.buyer_id === currentUser.id && o.status === 'completed');
        if (brBadge) brBadge.textContent = `${completedOrders.length} Invoices`;
        if (completedOrders.length === 0) {
          brContainer.innerHTML = `<div class="p-3 bg-slate-50 rounded-xl text-center text-slate-400 text-[11px]">No procurement invoices yet. Official tax invoices are generated automatically upon confirming biomass delivery.</div>`;
        } else {
          brContainer.innerHTML = completedOrders.map(o => `
            <div class="p-3 bg-slate-50 hover:bg-slate-100/80 rounded-2xl border border-slate-200 flex justify-between items-center transition">
              <div>
                <div class="flex items-center gap-1.5">
                  <span class="font-black text-slate-900 text-xs">INV-${o.order_number || o.id}</span>
                  <span class="px-1.5 py-0.2 rounded text-[9px] font-black uppercase bg-emerald-100 text-emerald-800">Settled</span>
                </div>
                <div class="text-[10px] text-slate-500 mt-0.5">
                  Supplier: <b>${o.farmer_name || 'Farmer'}</b> • ${o.material_name} (${o.total_quantity || o.quantity}T)
                </div>
              </div>
              <div class="text-right">
                <span class="font-black text-slate-900 text-xs block">₹${(o.total_amount || 0).toLocaleString()}</span>
                <button onclick="openReceiptModal(${o.id})" class="mt-1 px-2.5 py-1 bg-harvest-600 hover:bg-harvest-700 text-white rounded-lg text-[10px] font-bold shadow-2xs">
                  📄 View Invoice
                </button>
              </div>
            </div>
          `).join('');
        }
      }

      // Render Payment History
      renderBuyerPayments();
    }'''

if re.search(bprof_regex, html):
    html = re.sub(bprof_regex, new_bprof, html, count=1)
    print("Updated renderBuyerProfile successfully")
else:
    print("renderBuyerProfile not found")

# 8. Update renderAggregatorProfile to populate #aggregator-receipts-container
aprof_regex = r'async function renderAggregatorProfile\(\)\s*\{[\s\S]*?\n    \}'
new_aprof = '''async function renderAggregatorProfile() {
      if (!currentUser) return;
      document.getElementById("aprof-name").textContent = currentUser.name;
      document.getElementById("aprof-badge-id").textContent = currentUser.profile_id || "AGY-TRN-3001";
      document.getElementById("aprof-location-tag").textContent = "📍 " + (currentUser.location || "Ahmedabad District Fleet Hub");

      document.getElementById("aprof-disp-name").textContent = currentUser.name;
      document.getElementById("aprof-disp-username").textContent = currentUser.username || "kisan_trans";
      document.getElementById("aprof-disp-phone").textContent = currentUser.phone || "+91 98765 43212";
      document.getElementById("aprof-disp-email").textContent = currentUser.email || "trans@kisanfleet.com";
      document.getElementById("aprof-disp-location").textContent = currentUser.location || "Ahmedabad District Fleet Hub";
      document.getElementById("aprof-disp-vehicle-type").textContent = currentUser.vehicle_type || currentUser.fleet || "Heavy Commercial Truck";
      document.getElementById("aprof-disp-vehicle-no").textContent = currentUser.vehicle_number || currentUser.vehicle_no || "GJ-01-AB-1234";

      // Populate Freight Receipts & Slips
      const arContainer = document.getElementById("aggregator-receipts-container");
      const arBadge = document.getElementById("aggregator-receipts-count");
      if (arContainer) {
        const completedJobs = (store.transportJobs || []).filter(j => j.aggregator_id === currentUser.id && (j.status === 'completed' || j.status === 'delivered'));
        if (arBadge) arBadge.textContent = `${completedJobs.length} Slips`;
        if (completedJobs.length === 0) {
          arContainer.innerHTML = `<div class="p-3 bg-slate-50 rounded-xl text-center text-slate-400 text-[11px]">No freight slips yet. Receipts are generated automatically upon successful factory delivery confirmation.</div>`;
        } else {
          arContainer.innerHTML = completedJobs.map(j => {
            const freightAmt = j.estimated_cost || Math.round((j.expected_quantity || 2) * 500);
            return `
              <div class="p-3 bg-slate-50 hover:bg-slate-100/80 rounded-2xl border border-slate-200 flex justify-between items-center transition">
                <div>
                  <div class="flex items-center gap-1.5">
                    <span class="font-black text-slate-900 text-xs">FSL-${j.id}</span>
                    <span class="px-1.5 py-0.2 rounded text-[9px] font-black uppercase bg-blue-100 text-blue-800">Completed</span>
                  </div>
                  <div class="text-[10px] text-slate-500 mt-0.5">
                    Route: <b>${j.pickup_location} ➔ ${j.delivery_location}</b> • Plate: ${j.vehicle_number || 'GJ-01'}
                  </div>
                </div>
                <div class="text-right">
                  <span class="font-black text-blue-700 text-xs block">₹${freightAmt.toLocaleString()}</span>
                  <button onclick="openReceiptModal(${j.order_id})" class="mt-1 px-2.5 py-1 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-[10px] font-bold shadow-2xs">
                    📄 View Slip
                  </button>
                </div>
              </div>
            `;
          }).join('');
        }
      }

      // Completed Trips History (FEATURE 7)
      const container = document.getElementById("aggregator-completed-trips-container");
      if (container) {
        container.innerHTML = "";
        const jobs = await getAggregatorJobsData();
        const completedJobs = jobs.filter(j => j.status === 'completed' || j.status === 'delivered');

        if (completedJobs.length === 0) {
          container.innerHTML = `<div class="p-4 bg-slate-50 rounded-2xl text-center text-slate-400 text-[11px]">No completed trips yet.</div>`;
          return;
        }

        completedJobs.forEach(job => {
          container.innerHTML += `
            <div class="p-3 bg-slate-50 rounded-2xl border border-slate-200 flex justify-between items-center text-xs">
              <div>
                <span class="font-bold text-slate-900">Trip #${job.id}</span>
                <div class="text-[11px] text-slate-500">${job.waste_type} • ${job.actual_quantity || job.expected_quantity} Tonnes</div>
              </div>
              <span class="text-xs font-black text-emerald-700">₹${(job.estimated_cost || 1200).toLocaleString()}</span>
            </div>
          `;
        });
      }
    }'''

if re.search(aprof_regex, html):
    html = re.sub(aprof_regex, new_aprof, html, count=1)
    print("Updated renderAggregatorProfile successfully")
else:
    print("renderAggregatorProfile not found")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("All updates applied successfully to docs/index.html")
