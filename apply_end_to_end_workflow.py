import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add Receipt Modal HTML before </body>
receipt_modal_html = '''
  <!-- MODAL: TRANSACTION RECEIPT VIEWER -->
  <div id="modal-receipt-viewer" class="fixed inset-0 bg-black/60 z-[110] flex items-end sm:items-center justify-center p-0 sm:p-4 hidden">
    <div class="bg-white rounded-t-3xl sm:rounded-3xl w-full max-w-md p-5 space-y-4 max-h-[92vh] overflow-y-auto no-scrollbar shadow-2xl">
      <div class="flex justify-between items-center pb-2 border-b border-slate-100">
        <h3 class="font-black text-sm text-slate-900 flex items-center gap-1.5">
          <span>🧾</span> Official Transaction Receipt
        </h3>
        <button onclick="closeReceiptModal()" class="w-7 h-7 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center">&times;</button>
      </div>

      <div id="receipt-modal-content" class="space-y-3.5 text-xs">
        <!-- Rendered dynamically -->
      </div>

      <div class="pt-2 flex gap-2">
        <button onclick="window.print()" class="flex-1 py-2.5 bg-slate-800 hover:bg-slate-900 text-white font-bold rounded-xl text-xs transition flex items-center justify-center gap-1.5 shadow-xs">
          <span>🖨️</span> Print / Save Receipt
        </button>
        <button onclick="closeReceiptModal()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs transition">
          Close
        </button>
      </div>
    </div>
  </div>
'''

if 'id="modal-receipt-viewer"' not in html:
    html = html.replace('</body>', receipt_modal_html + '\n</body>')
    print("Added receipt viewer modal")

# 2. Add Receipts Section in Farmer Profile HTML
farmer_receipts_ui = '''
        <!-- Transaction Receipts & Invoices -->
        <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
          <div class="flex items-center justify-between">
            <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider flex items-center gap-1.5">
              <span>📄</span> Invoices &amp; Official Receipts
            </h3>
            <span id="farmer-receipts-count" class="text-[10px] font-bold text-agri-700 bg-agri-50 px-2 py-0.5 rounded-md">0 Receipts</span>
          </div>
          <p class="text-[11px] text-slate-500">Official proof of payment and delivered agricultural waste receipts.</p>
          <div id="farmer-receipts-container" class="space-y-2">
            <!-- Rendered dynamically -->
          </div>
        </div>
'''

if 'id="farmer-receipts-container"' not in html:
    # Insert right before </section> <!-- view-profile -->
    p_idx = html.find('</section>', html.find('id="view-profile"'))
    if p_idx != -1:
        html = html[:p_idx] + farmer_receipts_ui + '\n      ' + html[p_idx:]
        print("Added farmer receipts section in profile")

# 3. Add Receipts Section in Buyer Profile HTML
buyer_receipts_ui = '''
          <!-- Buyer Order Invoices & Receipts -->
          <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex items-center justify-between">
              <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider flex items-center gap-1.5">
                <span>📄</span> Procurement Invoices &amp; Receipts
              </h3>
              <span id="buyer-receipts-count" class="text-[10px] font-bold text-harvest-700 bg-harvest-50 px-2 py-0.5 rounded-md">0 Invoices</span>
            </div>
            <p class="text-[11px] text-slate-500">Official tax invoices and delivery clearance certificates for purchased biomass.</p>
            <div id="buyer-receipts-container" class="space-y-2">
              <!-- Rendered dynamically -->
            </div>
          </div>
'''

if 'id="buyer-receipts-container"' not in html:
    b_idx = html.find('</div>', html.find('id="buyer-sub-profile"'))
    # Find last div in buyer-sub-profile
    m_bprof = re.search(r'<div id="buyer-sub-profile"[\s\S]*?(</div>\s*</div>\s*</section>)', html)
    if m_bprof:
        end_pos = m_bprof.end() - len('</div>\s*</section>')
        # insert before the closing of buyer-sub-profile
        html = html[:m_bprof.start() + len('<div id="buyer-sub-profile" class="space-y-4 hidden">')] + buyer_receipts_ui + html[m_bprof.start() + len('<div id="buyer-sub-profile" class="space-y-4 hidden">'):]
        print("Added buyer receipts section in buyer profile")

# 4. Add Receipts Section in Aggregator Profile HTML
agg_receipts_ui = '''
          <!-- Transporter Freight Receipts -->
          <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex items-center justify-between">
              <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider flex items-center gap-1.5">
                <span>📄</span> Trip Receipts &amp; Freight Slips
              </h3>
              <span id="aggregator-receipts-count" class="text-[10px] font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded-md">0 Slips</span>
            </div>
            <p class="text-[11px] text-slate-500">Official proof of completed agricultural waste transit and freight payout slips.</p>
            <div id="aggregator-receipts-container" class="space-y-2">
              <!-- Rendered dynamically -->
            </div>
          </div>
'''

if 'id="aggregator-receipts-container"' not in html:
    a_pos = html.find('id="aggregator-completed-trips-container"')
    if a_pos != -1:
        # find closing div of this section
        c_pos = html.find('</div>', a_pos)
        c_pos = html.find('</div>', c_pos + 1)
        html = html[:c_pos+6] + agg_receipts_ui + html[c_pos+6:]
        print("Added aggregator receipts section in aggregator profile")

# 5. Insert complete multi-role lifecycle functions
workflow_js = '''
    // ========================================================
    // COMPLETE MULTI-ROLE ORDER & TRANSPORT LIFECYCLE
    // ========================================================

    // 1. Farmer Accepts Order
    function handleFarmerAcceptOrder(orderId) {
      if (!store.orders) store.orders = [];
      const o = store.orders.find(x => x.id === orderId);
      if (!o) return;

      o.status = "accepted";
      o.farmer_accepted = true;
      o.current_milestone = "Accepted by Farmer - Transporter Assigned";

      // Assign an aggregator automatically
      let aggUser = (store.users || []).find(u => u.role === 'aggregator');
      let job = (store.transportJobs || []).find(j => j.order_id === orderId);
      if (!job) {
        job = {
          id: Date.now() + Math.floor(Math.random() * 100),
          order_id: o.id,
          order_number: o.order_number,
          aggregator_id: aggUser ? aggUser.id : null,
          transporter_name: aggUser ? aggUser.name : "Kisan Logistics Partner",
          vehicle_type: aggUser ? (aggUser.vehicle_type || aggUser.fleet || "Heavy Commercial Truck") : "Heavy Commercial Truck",
          vehicle_number: aggUser ? (aggUser.vehicle_number || aggUser.vehicle_no || "GJ-01-AB-1234") : "GJ-01-AB-1234",
          driver_phone: aggUser ? (aggUser.phone || "+91 98981 23456") : "+91 98981 23456",
          farmer_id: o.farmer_id || currentUser.id,
          farmer_name: o.farmer_name || currentUser.name,
          farmer_phone: o.farmer_phone || currentUser.phone || "+91 98765 43210",
          farmer_location: o.collection_location || currentUser.village || currentUser.location || "Sanand, Ahmedabad",
          buyer_id: o.buyer_id,
          buyer_name: o.buyer_name || o.buyer || "Industrial Buyer",
          buyer_phone: o.buyer_phone || "+91 98251 00000",
          pickup_location: o.collection_location || currentUser.village || currentUser.location || "Sanand, Ahmedabad",
          delivery_location: o.delivery_address || "Biofuel Plant, Ahmedabad",
          waste_type: o.material_name,
          expected_quantity: o.total_quantity || o.quantity,
          scheduled_pickup_date: "Today",
          status: "assigned",
          current_milestone: "Request Received - Awaiting Transporter Acceptance",
          estimated_cost: Math.round((o.total_quantity || 2) * 500),
          assigned_at: new Date().toISOString()
        };
        store.transportJobs.unshift(job);
      } else {
        job.status = "assigned";
        job.current_milestone = "Request Received - Awaiting Transporter Acceptance";
        if (aggUser) {
          job.aggregator_id = aggUser.id;
          job.transporter_name = aggUser.name;
          job.vehicle_number = aggUser.vehicle_number || aggUser.vehicle_no || "GJ-01-AB-1234";
          job.driver_phone = aggUser.phone || "+91 98981 23456";
        }
      }

      if (aggUser) {
        o.transporter_name = aggUser.name;
        o.vehicle_no = aggUser.vehicle_number || aggUser.vehicle_no || "GJ-01-AB-1234";
        o.driver_phone = aggUser.phone;
      }

      persist();
      renderFarmerMyOrders();
      renderFarmerHomeKPIs();

      alert("🎉 Order Accepted!\\n\\nTransporter has been assigned. The transporter will accept the request and begin the trip.");
    }
    window.handleFarmerAcceptOrder = handleFarmerAcceptOrder;

    function handleFarmerDeclineOrder(orderId) {
      const o = store.orders.find(x => x.id === orderId);
      if (!o) return;
      if (confirm("Are you sure you want to decline this order?")) {
        o.status = "rejected";
        persist();
        renderFarmerMyOrders();
        renderFarmerHomeKPIs();
      }
    }
    window.handleFarmerDeclineOrder = handleFarmerDeclineOrder;

    // 2. Aggregator Accepts Transport Request (Trip Begins)
    function handleAcceptTransportJob(jobId) {
      if (!store.transportJobs) store.transportJobs = [];
      const j = store.transportJobs.find(x => x.id === jobId);
      if (!j) return;

      j.status = "in_transit";
      j.aggregator_id = currentUser.id;
      j.transporter_name = currentUser.name;
      j.vehicle_number = currentUser.vehicle_number || currentUser.vehicle_no || "GJ-01-AB-1234";
      j.driver_phone = currentUser.phone || "+91 98981 23456";
      j.current_milestone = "Out for Farm Pickup";
      j.started_at = new Date().toISOString();

      const o = (store.orders || []).find(x => x.id === j.order_id);
      if (o) {
        o.status = "in_transit";
        o.transporter_name = currentUser.name;
        o.vehicle_no = j.vehicle_number;
        o.driver_phone = currentUser.phone;
        o.current_milestone = "Out for Farm Pickup";
      }

      persist();
      renderAggregatorAssignedJobs();
      renderAggregatorDashboard();
      switchAggregatorTab('active');

      alert("🎉 Transport Job Accepted!\\n\\nThe trip has begun! Your vehicle is now visible on both Farmer and Buyer live tracking screens.");
    }
    window.handleAcceptTransportJob = handleAcceptTransportJob;

    // 3. Aggregator Updates Milestone / Completes Trip
    function handleAggregatorUpdateMilestone(jobId, milestone) {
      const j = (store.transportJobs || []).find(x => x.id === jobId);
      if (!j) return;
      const o = (store.orders || []).find(x => x.id === j.order_id);

      if (milestone === 'loaded') {
        j.current_milestone = "Loaded at Farm & Heading to Plant";
        if (o) o.current_milestone = "Loaded at Farm & Heading to Plant";
        persist();
        renderAggregatorActiveTrips();
        alert("📦 Farm Collection Confirmed!\\n\\nResidue loaded onto vehicle. Real-time tracking updated for Farmer and Buyer.");
      } else if (milestone === 'delivered') {
        j.status = "delivered";
        j.current_milestone = "Delivered to Factory";
        j.completed_at = new Date().toISOString();
        if (o) {
          o.status = "delivered";
          o.current_milestone = "Delivered to Factory";
          o.delivered_at = new Date().toISOString();
        }
        persist();
        renderAggregatorActiveTrips();
        renderAggregatorDashboard();
        alert("🏁 Trip Completed & Delivered!\\n\\nBoth Buyer and Farmer have received notifications. Once the Buyer confirms receipt, your official freight receipt will be generated in your Profile.");
      }
    }
    window.handleAggregatorUpdateMilestone = handleAggregatorUpdateMilestone;

    // 4. Buyer Confirms Delivery & Releases Payment
    function handleBuyerConfirmDelivery(orderId) {
      const o = (store.orders || []).find(x => x.id === orderId);
      if (!o) return;

      o.status = "completed";
      o.payment_status = "completed";
      o.confirmed_at = new Date().toISOString();

      const j = (store.transportJobs || []).find(x => x.order_id === orderId);
      if (j) {
        j.status = "completed";
        j.payment_status = "completed";
      }

      persist();
      renderBuyerOrders();
      renderBuyerDashboard();

      alert("🎉 Delivery Confirmed & Payment Released!\\n\\nTransaction is now COMPLETED. Official receipts have been generated in Profile for Farmer, Buyer, and Transporter, and Farmer's income has been updated.");
    }
    window.handleBuyerConfirmDelivery = handleBuyerConfirmDelivery;

    // 5. Official Receipt Modal & Viewer
    function openReceiptModal(orderId) {
      const o = (store.orders || []).find(x => x.id === orderId);
      if (!o) return;

      const j = (store.transportJobs || []).find(x => x.order_id === orderId);
      const container = document.getElementById("receipt-modal-content");
      if (!container) return;

      const totalWasteAmt = o.total_amount || 0;
      const freightAmt = (j && j.estimated_cost) || Math.round((o.total_quantity || 2) * 500);
      const grandTotal = totalWasteAmt + freightAmt;

      container.innerHTML = `
        <div class="p-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-3">
          <div class="flex justify-between items-start border-b border-slate-200 pb-2">
            <div>
              <div class="font-black text-slate-900 text-base">AgriWaste Exchange</div>
              <div class="text-[10px] text-slate-500">Official Settlement Receipt &amp; Clearance</div>
            </div>
            <div class="text-right">
              <span class="px-2 py-0.5 rounded-full text-[10px] font-black bg-emerald-100 text-emerald-800 uppercase">
                ✓ Paid &amp; Completed
              </span>
              <div class="text-[9px] text-slate-400 mt-0.5">${o.confirmed_at ? new Date(o.confirmed_at).toLocaleDateString() : new Date().toLocaleDateString()}</div>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-2 text-[11px]">
            <div>
              <span class="text-[9px] text-slate-400 uppercase font-bold block">Receipt #</span>
              <b class="text-slate-800">RCP-${o.order_number || o.id}</b>
            </div>
            <div>
              <span class="text-[9px] text-slate-400 uppercase font-bold block">Order Number</span>
              <b class="text-slate-800">${o.order_number || '#ORD-' + o.id}</b>
            </div>
          </div>

          <!-- Parties -->
          <div class="p-2.5 bg-white rounded-xl border border-slate-200 space-y-1.5 text-[11px]">
            <div>🌾 <b>Seller / Farmer:</b> ${o.farmer_name || 'Farmer'} (${o.collection_location || 'Farm Location'})</div>
            <div>🏭 <b>Buyer / Plant:</b> ${o.buyer_name || o.buyer || 'Buyer'} (${o.delivery_address || 'Plant Address'})</div>
            <div>🚛 <b>Transporter:</b> ${o.transporter_name || (j && j.transporter_name) || 'Fleet Partner'} (${o.vehicle_no || (j && j.vehicle_number) || 'GJ-01-AB-1234'})</div>
          </div>

          <!-- Line Items Breakdown -->
          <div class="space-y-1.5 text-xs">
            <div class="flex justify-between py-1 border-b border-slate-200 text-slate-600">
              <span>${o.material_name} (${o.total_quantity || o.quantity} Tonnes @ ₹${o.agreed_price}/T)</span>
              <span class="font-bold text-slate-900">₹${totalWasteAmt.toLocaleString()}</span>
            </div>
            <div class="flex justify-between py-1 border-b border-slate-200 text-slate-600">
              <span>Logistics &amp; Transport Freight Fee</span>
              <span class="font-bold text-slate-900">₹${freightAmt.toLocaleString()}</span>
            </div>
            <div class="flex justify-between pt-1 text-sm font-black text-slate-900">
              <span>Total Transaction Value</span>
              <span class="text-emerald-700">₹${grandTotal.toLocaleString()}</span>
            </div>
          </div>

          <div class="text-[10px] text-slate-400 text-center pt-1">
            Verified digitally via AgriWaste Platform Escrow. All taxes and platform handling fees included.
          </div>
        </div>
      `;

      document.getElementById("modal-receipt-viewer").classList.remove("hidden");
    }
    window.openReceiptModal = openReceiptModal;

    function closeReceiptModal() {
      const m = document.getElementById("modal-receipt-viewer");
      if (m) m.classList.add("hidden");
    }
    window.closeReceiptModal = closeReceiptModal;
'''

if 'handleFarmerAcceptOrder' not in html:
    # insert before function renderFarmerMyOrders
    f_pos = html.find('function renderFarmerMyOrders()')
    if f_pos != -1:
        html = html[:f_pos] + workflow_js + '\n' + html[f_pos:]
        print("Inserted workflow functions into JS")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated docs/index.html step 2")
