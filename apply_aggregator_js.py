import re

with open("docs/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update store.transportJobs
seed_transport_jobs = """      transportJobs: [
        {
          id: 1,
          order_id: 101,
          order_number: "ORD-101",
          aggregator_id: 3,
          farmer_id: 1,
          farmer_name: "Ramesh Patel",
          farmer_phone: "+91 98765 43210",
          buyer_id: 2,
          buyer_name: "Gujarat BioPower Ltd",
          buyer_phone: "+91 98251 98765",
          waste_type: "Wheat Straw",
          expected_quantity: 2.0,
          actual_quantity: 2.0,
          discrepancy_flag: false,
          discrepancy_reason: null,
          pickup_location: "Sanand Farm, Ahmedabad",
          delivery_location: "Sanand GIDC Biofuel Plant",
          scheduled_pickup_date: "Today at 02:30 PM",
          status: "picked_up",
          notes: "Loaded dry bales from farm storage",
          assigned_at: "2026-11-24T08:00:00Z",
          picked_up_at: "2026-11-24T14:30:00Z",
          delivered_at: null,
          completed_at: null,
          estimated_distance_km: 24.0,
          estimated_cost: 1450.0
        },
        {
          id: 2,
          order_id: 102,
          order_number: "ORD-102",
          aggregator_id: 3,
          farmer_id: 1,
          farmer_name: "Ramesh Patel",
          farmer_phone: "+91 98765 43210",
          buyer_id: 2,
          buyer_name: "Gujarat BioPower Ltd",
          buyer_phone: "+91 98251 98765",
          waste_type: "Rice Husk",
          expected_quantity: 1.5,
          actual_quantity: null,
          discrepancy_flag: false,
          discrepancy_reason: null,
          pickup_location: "Sanand Farm, Ahmedabad",
          delivery_location: "Sanand GIDC Biofuel Plant",
          scheduled_pickup_date: "Tomorrow at 10:00 AM",
          status: "assigned",
          notes: "Awaiting aggregator review & acceptance",
          assigned_at: "2026-11-24T10:15:00Z",
          picked_up_at: null,
          delivered_at: null,
          completed_at: null,
          estimated_distance_km: 18.5,
          estimated_cost: 1100.0
        },
        {
          id: 3,
          order_id: 103,
          order_number: "ORD-103",
          aggregator_id: 3,
          farmer_id: 2,
          farmer_name: "Suresh Chaudhary",
          farmer_phone: "+91 98252 33445",
          buyer_id: 2,
          buyer_name: "Gujarat BioPower Ltd",
          buyer_phone: "+91 98251 98765",
          waste_type: "Rice Husk",
          expected_quantity: 3.0,
          actual_quantity: null,
          discrepancy_flag: false,
          discrepancy_reason: null,
          pickup_location: "Bavla Farm, Ahmedabad",
          delivery_location: "Sanand GIDC Biofuel Plant",
          scheduled_pickup_date: "2026-11-26 at 09:30 AM",
          status: "accepted",
          notes: "Accepted by Harpreet Singh • Ready for farm pickup",
          assigned_at: "2026-11-23T11:00:00Z",
          picked_up_at: null,
          delivered_at: null,
          completed_at: null,
          estimated_distance_km: 32.0,
          estimated_cost: 1850.0
        },
        {
          id: 4,
          order_id: 100,
          order_number: "ORD-100",
          aggregator_id: 3,
          farmer_id: 1,
          farmer_name: "Ramesh Patel",
          farmer_phone: "+91 98765 43210",
          buyer_id: 2,
          buyer_name: "Gujarat BioPower Ltd",
          buyer_phone: "+91 98251 98765",
          waste_type: "Sugarcane Bagasse",
          expected_quantity: 5.0,
          actual_quantity: 5.0,
          discrepancy_flag: false,
          discrepancy_reason: null,
          pickup_location: "Sanand Farm, Ahmedabad",
          delivery_location: "Changodar Industrial Area",
          scheduled_pickup_date: "2026-11-22",
          status: "completed",
          notes: "Delivered & verified at weighbridge",
          assigned_at: "2026-11-22T08:00:00Z",
          picked_up_at: "2026-11-22 11:00 AM",
          delivered_at: "2026-11-22 03:45 PM",
          completed_at: "2026-11-22 04:00 PM",
          estimated_distance_km: 28.0,
          estimated_cost: 2500.0
        }
      ]"""

pattern_tj = r'transportJobs:\s*\[.*?\]'
content = re.sub(pattern_tj, seed_transport_jobs.strip(), content, count=1, flags=re.DOTALL)
print("Updated initial transportJobs.")

# Also update aggregator user default fields
content = content.replace(
    'fleet: "10T Eicher Commercial Truck", village: "Narol"',
    'fleet: "10T Eicher Commercial Truck", vehicle_type: "10T Commercial Truck", vehicle_no: "GJ-01-AX-4821", village: "Narol"'
)

# 2. Update renderAuthenticatedState for aggregator
old_auth_render = """      } else if (currentUser.role === 'buyer') {
        if (hamBtn) hamBtn.classList.remove("hidden");
        if (botNav) botNav.classList.add("hidden");

        const fMenu = document.getElementById("farmer-drawer-menu");
        const bMenu = document.getElementById("buyer-drawer-menu");
        if (fMenu) fMenu.classList.add("hidden");
        if (bMenu) bMenu.classList.remove("hidden");

        const dAvatar = document.getElementById("drawer-user-avatar");
        if (dAvatar) dAvatar.textContent = "🏭";
        const dName = document.getElementById("drawer-farmer-name");
        if (dName) dName.textContent = currentUser.company || currentUser.name || "Gujarat BioPower Ltd";
        const dLoc = document.getElementById("drawer-farmer-location");
        if (dLoc) dLoc.textContent = "📍 " + (currentUser.location || "Sanand GIDC Biofuel Plant");

        switchBuyerTab('home');
      } else {
        if (hamBtn) hamBtn.classList.add("hidden");
        if (botNav) botNav.classList.remove("hidden");
        navToTab('dashboard');
      }"""

new_auth_render = """      } else if (currentUser.role === 'buyer') {
        if (hamBtn) hamBtn.classList.remove("hidden");
        if (botNav) botNav.classList.add("hidden");

        const fMenu = document.getElementById("farmer-drawer-menu");
        const bMenu = document.getElementById("buyer-drawer-menu");
        if (fMenu) fMenu.classList.add("hidden");
        if (bMenu) bMenu.classList.remove("hidden");

        const dAvatar = document.getElementById("drawer-user-avatar");
        if (dAvatar) dAvatar.textContent = "🏭";
        const dName = document.getElementById("drawer-farmer-name");
        if (dName) dName.textContent = currentUser.company || currentUser.name || "Gujarat BioPower Ltd";
        const dLoc = document.getElementById("drawer-farmer-location");
        if (dLoc) dLoc.textContent = "📍 " + (currentUser.location || "Sanand GIDC Biofuel Plant");

        switchBuyerTab('home');
      } else if (currentUser.role === 'aggregator') {
        if (hamBtn) hamBtn.classList.add("hidden");
        if (botNav) {
          botNav.innerHTML = `
            <button id="anav-home" onclick="switchAggregatorTab('home')" class="flex flex-col items-center text-blue-700 transition">
              <span class="text-base">🏠</span>
              <span class="text-[9px] mt-0.5 font-bold">Home</span>
            </button>
            <button id="anav-assigned" onclick="switchAggregatorTab('assigned')" class="flex flex-col items-center text-slate-400 hover:text-blue-700 transition">
              <span class="text-base">📋</span>
              <span class="text-[9px] mt-0.5 font-bold">Assigned Jobs</span>
            </button>
            <button id="anav-active" onclick="switchAggregatorTab('active')" class="flex flex-col items-center text-slate-400 hover:text-blue-700 transition">
              <span class="text-base">🚛</span>
              <span class="text-[9px] mt-0.5 font-bold">Active Trips</span>
            </button>
            <button id="anav-profile" onclick="switchAggregatorTab('profile')" class="flex flex-col items-center text-slate-400 hover:text-blue-700 transition">
              <span class="text-base">👤</span>
              <span class="text-[9px] mt-0.5 font-bold">Profile</span>
            </button>
          `;
          botNav.classList.remove("hidden");
        }
        switchAggregatorTab('home');
      } else {
        if (hamBtn) hamBtn.classList.add("hidden");
        if (botNav) botNav.classList.remove("hidden");
        navToTab('dashboard');
      }"""

if old_auth_render in content:
    content = content.replace(old_auth_render, new_auth_render)
    print("Updated renderAuthenticatedState for aggregator.")
else:
    print("Could not find old_auth_render.")

# 3. Update navToTab for profile to handle aggregator
old_nav_profile = """      } else if (tabName === 'profile') {
        if (currentUser && currentUser.role === 'buyer') {
          switchBuyerTab('profile');
        } else {
          document.getElementById("view-profile").classList.remove("hidden");
          renderProfileView();
        }
      }"""

new_nav_profile = """      } else if (tabName === 'profile') {
        if (currentUser && currentUser.role === 'buyer') {
          switchBuyerTab('profile');
        } else if (currentUser && currentUser.role === 'aggregator') {
          switchAggregatorTab('profile');
        } else {
          document.getElementById("view-profile").classList.remove("hidden");
          renderProfileView();
        }
      }"""

if old_nav_profile in content:
    content = content.replace(old_nav_profile, new_nav_profile)
    print("Updated navToTab profile handling.")
else:
    print("Could not find old_nav_profile.")

# 4. Multi-farmer order transport job creation in confirmBuyerBatchOrder
old_order_create_marker = """      // Safely reserve stock: decrease available_quantity on each farmer listing"""
new_order_create_code = """      // Generate distinct transport job for each farmer contribution (Multi-Farmer Transport Fulfillment)
      buyerAllocation.contributions.forEach((c, idx) => {
        store.transportJobs.unshift({
          id: Date.now() + idx,
          order_id: newOrder.id,
          order_number: orderNumber,
          aggregator_id: 3, // Assigned to Kisan Fleet Logistics (Harpreet Singh)
          farmer_id: c.farmer_id,
          farmer_name: c.farmer_name,
          farmer_phone: "+91 98250 12345",
          buyer_id: currentUser.id,
          buyer_name: currentUser.company || currentUser.name,
          buyer_phone: currentUser.phone || "+91 98251 98765",
          waste_type: c.material_name,
          expected_quantity: c.allocated_quantity,
          actual_quantity: null,
          discrepancy_flag: false,
          discrepancy_reason: null,
          pickup_location: c.location,
          delivery_location: deliveryAddress,
          scheduled_pickup_date: "Tomorrow at 10:00 AM",
          status: "assigned",
          notes: `Batch item ${idx + 1}/${buyerAllocation.contributions.length}: ${c.allocated_quantity} T from ${c.farmer_name}`,
          assigned_at: new Date().toISOString(),
          picked_up_at: null,
          delivered_at: null,
          completed_at: null,
          estimated_distance_km: 22.0 + (idx * 5),
          estimated_cost: Math.round(c.allocated_quantity * 600)
        });
      });

      // Safely reserve stock: decrease available_quantity on each farmer listing"""

if old_order_create_marker in content:
    content = content.replace(old_order_create_marker, new_order_create_code)
    print("Updated multi-farmer order transport job creation.")
else:
    print("Could not find old_order_create_marker.")

# 5. Buyer confirm delivery marks linked transport job completed
old_confirm_deliv = """        if (o) {
          o.status = 'completed';
          o.payment_status = 'completed';
          o.settled_at = new Date().toISOString().split('T')[0];
          persist();
        }"""

new_confirm_deliv = """        if (o) {
          o.status = 'completed';
          o.payment_status = 'completed';
          o.settled_at = new Date().toISOString().split('T')[0];
          
          // Mark linked transport job(s) as Completed with completion timestamp
          if (store.transportJobs && Array.isArray(store.transportJobs)) {
            store.transportJobs.forEach(tj => {
              if (tj.order_id === orderId) {
                tj.status = 'completed';
                tj.completed_at = new Date().toISOString();
              }
            });
          }
          persist();
        }"""

if old_confirm_deliv in content:
    content = content.replace(old_confirm_deliv, new_confirm_deliv)
    print("Updated buyer confirm delivery transport linkage.")
else:
    print("Could not find old_confirm_deliv.")

# 6. COMPLETE AGGREGATOR CONTROLLER JAVASCRIPT
new_aggregator_js = """    // ====================================================
    // ROLE 3: AGGREGATOR / TRANSPORTER COMPLETE CONTROLLER
    // ====================================================
    let currentAggregatorTab = 'home';
    let aggregatorActiveFilter = 'all';

    function switchAggregatorTab(tabName) {
      if (!currentUser || currentUser.role !== 'aggregator') return;
      currentAggregatorTab = tabName;
      hideAllViews();

      const vAgg = document.getElementById("view-aggregator");
      if (vAgg) vAgg.classList.remove("hidden");

      // Hide all aggregator subtabs
      ['home', 'assigned', 'active', 'profile'].forEach(t => {
        const sub = document.getElementById("aggregator-sub-" + t);
        if (sub) sub.classList.add("hidden");
        const btn = document.getElementById("anav-" + t);
        if (btn) {
          btn.classList.remove("text-blue-700");
          btn.classList.add("text-slate-400");
        }
      });

      // Show active subtab
      const activeSub = document.getElementById("aggregator-sub-" + tabName);
      if (activeSub) activeSub.classList.remove("hidden");

      // Highlight active nav button
      const activeBtn = document.getElementById("anav-" + tabName);
      if (activeBtn) {
        activeBtn.classList.remove("text-slate-400");
        activeBtn.classList.add("text-blue-700");
      }

      window.scrollTo(0, 0);

      // Render tab data
      if (tabName === 'home') renderAggregatorDashboard();
      else if (tabName === 'assigned') renderAggregatorAssignedJobs();
      else if (tabName === 'active') renderAggregatorActiveTrips();
      else if (tabName === 'profile') renderAggregatorProfile();
    }
    window.switchAggregatorTab = switchAggregatorTab;

    // Helper: get current aggregator's transport jobs from backend or store
    async function getAggregatorJobsData() {
      if (isBackendLive && authToken) {
        try {
          return await apiRequest('/transport/jobs');
        } catch(e){}
      }
      return (store.transportJobs || []).filter(j => j.aggregator_id === currentUser.id);
    }

    // FEATURE 2: AGGREGATOR DASHBOARD (HOME)
    async function renderAggregatorDashboard() {
      if (!currentUser) return;
      const dGreet = document.getElementById("trans-dash-greeting");
      if (dGreet) dGreet.textContent = currentUser.name + " 👋";
      const dFleet = document.getElementById("trans-dash-fleet");
      if (dFleet) dFleet.textContent = "🚛 " + (currentUser.fleet || currentUser.vehicle_type || "10T Commercial Fleet") + " • " + (currentUser.location || "Ahmedabad Hub");

      const jobs = await getAggregatorJobsData();

      const totalAssigned = jobs.length;
      const pendingPickups = jobs.filter(j => j.status === 'accepted' || j.status === 'assigned').length;
      const pendingDeliveries = jobs.filter(j => j.status === 'picked_up' || j.status === 'in_transit').length;
      const completedTrips = jobs.filter(j => j.status === 'completed' || j.status === 'delivered').length;

      document.getElementById("trans-stat-assigned").textContent = totalAssigned;
      document.getElementById("trans-stat-pickups").textContent = pendingPickups;
      document.getElementById("trans-stat-pending").textContent = pendingDeliveries;
      document.getElementById("trans-stat-completed").textContent = completedTrips;

      // Active Trips Summary
      const summaryContainer = document.getElementById("aggregator-active-summary-container");
      if (summaryContainer) {
        summaryContainer.innerHTML = "";
        const activeSummary = jobs.filter(j => j.status !== 'completed' && j.status !== 'rejected');
        if (activeSummary.length === 0) {
          summaryContainer.innerHTML = `
            <div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">🚛</span>
              <div class="font-bold text-slate-800 text-xs">No Active Trips Right Now</div>
              <p class="text-[11px] text-slate-400">Review your assigned jobs to accept new agricultural waste collection dispatches.</p>
              <button onclick="switchAggregatorTab('assigned')" class="mt-1 px-4 py-2 bg-blue-600 text-white font-bold rounded-xl text-xs shadow-xs">Check Assigned Jobs</button>
            </div>
          `;
        } else {
          activeSummary.slice(0, 3).forEach(j => {
            const statusBadge = getAggregatorStatusBadge(j.status);
            summaryContainer.innerHTML += `
              <div class="p-4 bg-white rounded-3xl border border-slate-200 shadow-xs space-y-2.5 text-xs">
                <div class="flex justify-between items-start">
                  <div>
                    <span class="font-black text-slate-900 text-sm">Trip #${j.id} (${j.order_number || 'Order #' + j.order_id})</span>
                    <div class="text-[11px] text-slate-500 font-medium">Material: <b class="text-slate-800">${j.waste_type}</b> • Expected: <b class="text-slate-800">${j.expected_quantity} T</b></div>
                  </div>
                  ${statusBadge}
                </div>
                <div class="p-2.5 bg-slate-50 rounded-2xl space-y-1 text-[11px] border border-slate-100">
                  <div class="flex items-center gap-1.5 text-slate-700">
                    <span>📍</span> <b>Pickup:</b> <span class="text-slate-600">${j.farmer_name} (${j.pickup_location})</span>
                  </div>
                  <div class="flex items-center gap-1.5 text-slate-700">
                    <span>🏁</span> <b>Delivery:</b> <span class="text-slate-600">${j.buyer_name} (${j.delivery_location})</span>
                  </div>
                </div>
                <div class="flex justify-between items-center pt-1 border-t border-slate-100 text-[11px]">
                  <span class="text-slate-500">Trip Payout: <b class="text-emerald-700">₹${j.estimated_cost || 1450}</b></span>
                  <button onclick="switchAggregatorTab('active')" class="font-bold text-blue-700 hover:underline">Manage Trip →</button>
                </div>
              </div>
            `;
          });
        }
      }
    }

    // Helper: Status badge generator
    function getAggregatorStatusBadge(status) {
      if (status === 'assigned') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-amber-100 text-amber-800">Assigned</span>`;
      } else if (status === 'accepted') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-blue-100 text-blue-800">Accepted • Pickup Pending</span>`;
      } else if (status === 'picked_up' || status === 'in_transit') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-indigo-100 text-indigo-800">In Transit</span>`;
      } else if (status === 'delivered') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-purple-100 text-purple-800">Delivered • Buyer Check</span>`;
      } else if (status === 'completed') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-emerald-100 text-emerald-800">Completed</span>`;
      } else if (status === 'rejected') {
        return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-red-100 text-red-800">Rejected</span>`;
      }
      return `<span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-slate-100 text-slate-800">${status}</span>`;
    }

    // FEATURE 3: ASSIGNED TRANSPORT JOBS
    async function renderAggregatorAssignedJobs() {
      const container = document.getElementById("aggregator-assigned-jobs-container");
      const badge = document.getElementById("badge-assigned-count");
      if (!container) return;
      container.innerHTML = "";

      const jobs = await getAggregatorJobsData();
      const assignedJobs = jobs.filter(j => j.status === 'assigned');

      if (badge) badge.textContent = assignedJobs.length + " New";

      if (assignedJobs.length === 0) {
        container.innerHTML = `
          <div class="p-8 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
            <span class="text-3xl">📋</span>
            <div class="font-bold text-slate-800 text-xs">No Pending Assignments</div>
            <p class="text-[11px] text-slate-400">All assigned collection trips have been processed. New assignments dispatched by admin or buyers will appear here.</p>
          </div>
        `;
        return;
      }

      assignedJobs.forEach(job => {
        container.innerHTML += `
          <div class="p-4 bg-white rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-start">
              <div>
                <span class="font-black text-slate-900 text-sm">Job #${job.id} • ${job.order_number || 'Order #' + job.order_id}</span>
                <div class="text-[11px] text-slate-500 mt-0.5">Assigned to: <b>${currentUser.name}</b></div>
              </div>
              <span class="px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-amber-100 text-amber-800">Assigned</span>
            </div>

            <!-- Material & Quantity -->
            <div class="grid grid-cols-2 gap-2 text-[11px]">
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Residue Material</span>
                <span class="font-bold text-slate-800">${job.waste_type}</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Expected Quantity</span>
                <span class="font-black text-blue-700">${job.expected_quantity} Tonnes</span>
              </div>
            </div>

            <!-- Farmer & Buyer Contact Details -->
            <div class="p-3 bg-blue-50/50 rounded-2xl border border-blue-100 space-y-2 text-[11px]">
              <div class="flex items-start justify-between pb-1.5 border-b border-blue-100/60">
                <div>
                  <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Farmer (Pickup Origin)</span>
                  <div class="font-black text-slate-800">${job.farmer_name}</div>
                  <div class="text-slate-600 font-medium">📍 ${job.pickup_location}</div>
                </div>
                <a href="tel:${job.farmer_phone}" class="px-2.5 py-1 bg-white border border-blue-200 rounded-lg text-blue-700 font-bold text-[10px] flex items-center gap-1 shadow-2xs">
                  <span>📞</span> Call
                </a>
              </div>

              <div class="flex items-start justify-between pt-0.5">
                <div>
                  <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Buyer (Delivery Destination)</span>
                  <div class="font-black text-slate-800">${job.buyer_name}</div>
                  <div class="text-slate-600 font-medium">🏭 ${job.delivery_location}</div>
                </div>
                <a href="tel:${job.buyer_phone}" class="px-2.5 py-1 bg-white border border-blue-200 rounded-lg text-blue-700 font-bold text-[10px] flex items-center gap-1 shadow-2xs">
                  <span>📞</span> Call
                </a>
              </div>
            </div>

            <!-- Scheduled Date & Distance -->
            <div class="flex justify-between items-center text-[11px] text-slate-500 px-1">
              <span>📅 Scheduled: <b class="text-slate-800">${job.scheduled_pickup_date}</b></span>
              <span>Est. Distance: <b class="text-slate-800">${job.estimated_distance_km || 24} km</b></span>
            </div>

            <!-- Action Buttons: Accept / Reject -->
            <div class="grid grid-cols-2 gap-2 pt-1 border-t border-slate-100">
              <button onclick="handleAcceptTransportJob(${job.id})" class="py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs flex items-center justify-center gap-1.5">
                <span>✓</span> Accept Job
              </button>
              <button onclick="openRejectJobModal(${job.id})" class="py-2.5 bg-white border border-red-200 hover:bg-red-50 text-red-600 font-bold rounded-xl text-xs transition active:scale-95 flex items-center justify-center gap-1.5">
                <span>✕</span> Decline Job
              </button>
            </div>
          </div>
        `;
      });
    }

    // Accept Transport Job
    async function handleAcceptTransportJob(jobId) {
      if (!confirm("Are you sure you want to accept this transport assignment?")) return;
      try {
        if (isBackendLive && authToken) {
          await apiRequest(`/transport/jobs/${jobId}/accept`, 'POST');
        }
        const job = store.transportJobs.find(j => j.id === jobId);
        if (job) {
          job.status = 'accepted';
          job.notes = "Accepted by " + currentUser.name;
          persist();
        }
        alert("🎉 Transport Job Accepted!\n\nThe job has moved to your Active Trips. You can now proceed to the farm for collection.");
        switchAggregatorTab('active');
      } catch(err) {
        alert(`Failed to accept job: ${err.message}`);
      }
    }
    window.handleAcceptTransportJob = handleAcceptTransportJob;

    // Reject Job Modal Controls
    function openRejectJobModal(jobId) {
      const job = store.transportJobs.find(j => j.id === jobId);
      if (!job) return;

      document.getElementById("reject-job-id").value = jobId;
      document.getElementById("reject-reason").value = "";

      const sum = document.getElementById("reject-job-summary");
      if (sum) {
        sum.innerHTML = `
          <div class="font-bold text-slate-900">Job #${job.id} (${job.waste_type} - ${job.expected_quantity} T)</div>
          <div class="text-[11px] text-slate-600">Route: ${job.pickup_location} ➔ ${job.delivery_location}</div>
        `;
      }
      document.getElementById("modal-reject-job").classList.remove("hidden");
    }
    window.openRejectJobModal = openRejectJobModal;

    function closeRejectJobModal() {
      document.getElementById("modal-reject-job").classList.add("hidden");
    }
    window.closeRejectJobModal = closeRejectJobModal;

    async function handleConfirmRejectJob(e) {
      e.preventDefault();
      const jobId = parseInt(document.getElementById("reject-job-id").value);
      const reason = document.getElementById("reject-reason").value.trim();

      if (!reason || reason.length < 3) {
        alert("Please provide a valid reason for declining this transport job.");
        return;
      }

      try {
        if (isBackendLive && authToken) {
          await apiRequest(`/transport/jobs/${jobId}/reject`, 'POST', { rejection_reason: reason });
        }
        const job = store.transportJobs.find(j => j.id === jobId);
        if (job) {
          job.status = 'rejected';
          job.rejection_reason = reason;
          persist();
        }
        closeRejectJobModal();
        alert("Assignment declined. The transport job has been returned to Admin for reassignment.");
        renderAggregatorAssignedJobs();
        renderAggregatorDashboard();
      } catch(err) {
        alert(`Failed to decline job: ${err.message}`);
      }
    }
    window.handleConfirmRejectJob = handleConfirmRejectJob;

    // FEATURE 4, 5, 6: ACTIVE TRIPS & PICKUP / DELIVERY MANAGEMENT
    function setAggregatorActiveFilter(filter) {
      aggregatorActiveFilter = filter;
      ['all', 'accepted', 'picked_up', 'delivered'].forEach(f => {
        const btn = document.getElementById("aaf-" + (f === 'picked_up' ? 'transit' : f));
        if (btn) {
          if (f === filter) {
            btn.className = "px-3 py-1.5 bg-blue-600 text-white rounded-xl shadow-xs whitespace-nowrap";
          } else {
            btn.className = "px-3 py-1.5 bg-white border border-slate-200 text-slate-700 rounded-xl whitespace-nowrap hover:bg-slate-50";
          }
        }
      });
      renderAggregatorActiveTrips();
    }
    window.setAggregatorActiveFilter = setAggregatorActiveFilter;

    async function renderAggregatorActiveTrips() {
      const container = document.getElementById("aggregator-active-trips-container");
      if (!container) return;
      container.innerHTML = "";

      const jobs = await getAggregatorJobsData();
      let activeJobs = jobs.filter(j => j.status !== 'assigned' && j.status !== 'rejected');

      if (aggregatorActiveFilter !== 'all') {
        if (aggregatorActiveFilter === 'picked_up') {
          activeJobs = activeJobs.filter(j => j.status === 'picked_up' || j.status === 'in_transit');
        } else {
          activeJobs = activeJobs.filter(j => j.status === aggregatorActiveFilter);
        }
      }

      if (activeJobs.length === 0) {
        container.innerHTML = `
          <div class="p-8 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
            <span class="text-3xl">🚛</span>
            <div class="font-bold text-slate-800 text-xs">No Trips In This Category</div>
            <p class="text-[11px] text-slate-400">Accepted jobs currently undergoing farm collection, road transit, or delivery will appear here.</p>
          </div>
        `;
        return;
      }

      activeJobs.forEach(job => {
        const statusBadge = getAggregatorStatusBadge(job.status);
        const hasDiscrepancy = job.discrepancy_flag;

        // Contextual action button depending on lifecycle state
        let actionMarkup = "";
        if (job.status === 'accepted') {
          actionMarkup = `
            <button onclick="openPickupModal(${job.id})" class="w-full py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs flex items-center justify-center gap-1.5">
              <span>🚜</span> Confirm Pickup &amp; Record Actual Quantity
            </button>
          `;
        } else if (job.status === 'picked_up' || job.status === 'in_transit') {
          actionMarkup = `
            <button onclick="handleDeliverTransportJob(${job.id})" class="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs flex items-center justify-center gap-1.5">
              <span>🏁</span> Update Status: Delivered to Buyer
            </button>
          `;
        } else if (job.status === 'delivered') {
          actionMarkup = `
            <div class="p-2.5 bg-amber-50 rounded-xl border border-amber-200 text-amber-900 text-[11px] font-bold text-center">
              🕒 Material Delivered to Plant • Awaiting Buyer Confirmation at Weighbridge
            </div>
          `;
        } else if (job.status === 'completed') {
          actionMarkup = `
            <div class="p-2.5 bg-emerald-50 rounded-xl border border-emerald-200 text-emerald-900 text-[11px] font-bold text-center">
              ✓ Trip Completed &amp; Confirmed by Buyer
            </div>
          `;
        }

        container.innerHTML += `
          <div class="p-4 bg-white rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-start">
              <div>
                <span class="font-black text-slate-900 text-sm">Trip #${job.id} (${job.order_number || 'Order #' + job.order_id})</span>
                <div class="text-[11px] text-slate-500 mt-0.5">Assigned to: <b>${currentUser.name}</b></div>
              </div>
              ${statusBadge}
            </div>

            <!-- Material & Quantities -->
            <div class="grid grid-cols-2 gap-2 text-[11px]">
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Residue Material</span>
                <span class="font-bold text-slate-800">${job.waste_type}</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Expected / Actual Qty</span>
                <span class="font-black text-slate-800">
                  ${job.actual_quantity !== null && job.actual_quantity !== undefined ? 
                    `<b class="text-blue-700">${job.actual_quantity} T</b> (Exp: ${job.expected_quantity} T)` : 
                    `<b class="text-slate-700">${job.expected_quantity} Tonnes</b>`
                  }
                </span>
              </div>
            </div>

            <!-- Discrepancy Alert if recorded -->
            ${hasDiscrepancy ? `
              <div class="p-2 bg-amber-50 rounded-xl border border-amber-200 text-[10px] text-amber-800 font-bold flex items-center gap-1.5">
                <span>⚠️</span> <span>${job.discrepancy_reason || 'Quantity discrepancy recorded for Buyer review.'}</span>
              </div>
            ` : ''}

            <!-- Route Details -->
            <div class="p-3 bg-slate-50 rounded-2xl border border-slate-100 space-y-2 text-[11px]">
              <div class="flex items-start justify-between pb-1.5 border-b border-slate-200/60">
                <div>
                  <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Farmer (Pickup Origin)</span>
                  <div class="font-black text-slate-800">${job.farmer_name}</div>
                  <div class="text-slate-600 font-medium">📍 ${job.pickup_location}</div>
                </div>
                <a href="tel:${job.farmer_phone}" class="px-2.5 py-1 bg-white border border-slate-200 rounded-lg text-blue-700 font-bold text-[10px] flex items-center gap-1 shadow-2xs">
                  <span>📞</span> Call
                </a>
              </div>

              <div class="flex items-start justify-between pt-0.5">
                <div>
                  <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Buyer (Delivery Destination)</span>
                  <div class="font-black text-slate-800">${job.buyer_name}</div>
                  <div class="text-slate-600 font-medium">🏭 ${job.delivery_location}</div>
                </div>
                <a href="tel:${job.buyer_phone}" class="px-2.5 py-1 bg-white border border-slate-200 rounded-lg text-blue-700 font-bold text-[10px] flex items-center gap-1 shadow-2xs">
                  <span>📞</span> Call
                </a>
              </div>
            </div>

            <!-- Scheduled & Action -->
            <div class="flex justify-between items-center text-[11px] text-slate-500 px-1">
              <span>📅 Scheduled: <b class="text-slate-800">${job.scheduled_pickup_date}</b></span>
              ${job.picked_up_at ? `<span class="text-emerald-700 font-bold">✓ Picked up</span>` : ''}
            </div>

            <div class="pt-1">
              ${actionMarkup}
            </div>
          </div>
        `;
      });
    }

    // FEATURE 4: PICKUP CONFIRMATION MODAL & QUANTITY VALIDATION
    function openPickupModal(jobId) {
      const job = store.transportJobs.find(j => j.id === jobId);
      if (!job) return;

      document.getElementById("pickup-job-id").value = jobId;
      document.getElementById("pickup-expected-qty").value = job.expected_quantity;
      document.getElementById("pickup-actual-qty").value = job.expected_quantity;
      document.getElementById("pickup-notes").value = "";

      const sum = document.getElementById("pickup-job-summary");
      if (sum) {
        sum.innerHTML = `
          <div class="font-bold text-slate-900">Pickup from ${job.farmer_name} (${job.pickup_location})</div>
          <div class="text-[11px] text-slate-600">Material: <b class="text-slate-800">${job.waste_type}</b> • Assigned: <b class="text-blue-700">${job.expected_quantity} Tonnes</b></div>
        `;
      }

      validatePickupQuantity();
      document.getElementById("modal-pickup-confirmation").classList.remove("hidden");
    }
    window.openPickupModal = openPickupModal;

    function closePickupModal() {
      document.getElementById("modal-pickup-confirmation").classList.add("hidden");
    }
    window.closePickupModal = closePickupModal;

    function validatePickupQuantity() {
      const actualInput = document.getElementById("pickup-actual-qty");
      const expectedInput = document.getElementById("pickup-expected-qty");
      const feedback = document.getElementById("pickup-qty-feedback");
      const submitBtn = document.getElementById("btn-submit-pickup");
      if (!actualInput || !expectedInput || !feedback) return;

      const actual = parseFloat(actualInput.value) || 0;
      const expected = parseFloat(expectedInput.value) || 0;

      if (actual <= 0) {
        feedback.className = "text-[11px] font-bold mt-1 text-red-600";
        feedback.textContent = "⚠️ Actual collected quantity must be greater than zero.";
        feedback.classList.remove("hidden");
        if (submitBtn) submitBtn.disabled = true;
        return false;
      }

      if (expected > 0 && actual > expected) {
        feedback.className = "text-[11px] font-bold mt-1 text-red-600";
        feedback.textContent = `❌ Quantity cannot exceed assigned amount (${expected} T) without authorized approval.`;
        feedback.classList.remove("hidden");
        if (submitBtn) submitBtn.disabled = true;
        return false;
      }

      if (expected > 0 && actual < expected) {
        const diff = (expected - actual).toFixed(2);
        feedback.className = "text-[11px] font-bold mt-1 text-amber-700 bg-amber-50 p-2 rounded-lg border border-amber-200";
        feedback.textContent = `⚠️ Quantity discrepancy: Collected ${actual} T vs Expected ${expected} T (Difference: ${diff} T). This discrepancy will be recorded and flagged for Buyer & Admin review.`;
        feedback.classList.remove("hidden");
        if (submitBtn) submitBtn.disabled = false;
        return true;
      }

      feedback.className = "text-[11px] font-bold mt-1 text-emerald-700";
      feedback.textContent = `✓ Full expected quantity (${actual} T) matched.`;
      feedback.classList.remove("hidden");
      if (submitBtn) submitBtn.disabled = false;
      return true;
    }
    window.validatePickupQuantity = validatePickupQuantity;

    async function handleConfirmPickup(e) {
      e.preventDefault();
      const jobId = parseInt(document.getElementById("pickup-job-id").value);
      const actual = parseFloat(document.getElementById("pickup-actual-qty").value) || 0;
      const notes = document.getElementById("pickup-notes").value.trim();
      const job = store.transportJobs.find(j => j.id === jobId);

      if (!job) return;
      if (!validatePickupQuantity()) return;

      if (!confirm(`Confirm pickup of ${actual} Tonnes of ${job.waste_type} from ${job.farmer_name}?`)) return;

      try {
        if (isBackendLive && authToken) {
          await apiRequest(`/transport/jobs/${jobId}/pickup`, 'POST', {
            actual_quantity: actual,
            notes: notes
          });
        }
        job.actual_quantity = actual;
        job.picked_up_at = new Date().toISOString();
        job.status = 'picked_up';
        if (notes) job.notes = notes;

        if (actual < job.expected_quantity) {
          job.discrepancy_flag = true;
          job.discrepancy_reason = `Collected ${actual} T vs Expected ${job.expected_quantity} T (Difference: ${(job.expected_quantity - actual).toFixed(2)} T)`;
        } else {
          job.discrepancy_flag = false;
        }

        // Update corresponding order status to in_transit
        const order = store.orders.find(o => o.id === job.order_id);
        if (order) {
          order.status = 'in_transit';
        }

        persist();
        closePickupModal();
        alert(`🚜 Pickup Confirmed!\n\nRecorded ${actual} Tonnes collected from ${job.farmer_name}.\nMaterial is now in transit to ${job.buyer_name}.`);
        renderAggregatorActiveTrips();
        renderAggregatorDashboard();
      } catch(err) {
        alert(`Failed to confirm pickup: ${err.message}`);
      }
    }
    window.handleConfirmPickup = handleConfirmPickup;

    // FEATURE 5: DELIVERY MANAGEMENT
    async function handleDeliverTransportJob(jobId) {
      const job = store.transportJobs.find(j => j.id === jobId);
      if (!job) return;

      if (job.status !== 'picked_up' && job.status !== 'in_transit') {
        alert("⚠️ Cannot mark as Delivered before pickup confirmation is recorded.");
        return;
      }

      if (!confirm(`Confirm arrival and delivery of ${job.actual_quantity || job.expected_quantity} Tonnes of ${job.waste_type} at ${job.buyer_name} (${job.delivery_location})?`)) return;

      try {
        if (isBackendLive && authToken) {
          await apiRequest(`/transport/jobs/${jobId}/deliver`, 'POST', { notes: "Delivered at plant gate" });
        }
        job.status = 'delivered';
        job.delivered_at = new Date().toISOString();

        // Update order status to DELIVERED (Buyer confirmation pending)
        const order = store.orders.find(o => o.id === job.order_id);
        if (order) {
          order.status = 'delivered';
        }

        persist();
        alert(`🏁 Material Delivered!\n\nDelivered to ${job.buyer_name}.\nBuyer has been notified. Final order completion is pending Buyer weighbridge verification.`);
        renderAggregatorActiveTrips();
        renderAggregatorDashboard();
      } catch(err) {
        alert(`Failed to update delivery status: ${err.message}`);
      }
    }
    window.handleDeliverTransportJob = handleDeliverTransportJob;

    // FEATURE 7 & 8: AGGREGATOR PROFILE & COMPLETED TRIPS
    async function renderAggregatorProfile() {
      if (!currentUser) return;
      document.getElementById("aprof-name").textContent = currentUser.name;
      document.getElementById("aprof-badge-id").textContent = currentUser.profile_id || "AGY-TRN-3001";
      document.getElementById("aprof-location-tag").textContent = "📍 " + (currentUser.location || "Ahmedabad District Fleet Hub");

      document.getElementById("aprof-disp-name").textContent = currentUser.name;
      document.getElementById("aprof-disp-username").textContent = currentUser.username || "kisan_trans";
      document.getElementById("aprof-disp-phone").textContent = currentUser.phone || "+91 98765 43212";
      document.getElementById("aprof-disp-email").textContent = currentUser.email || "trans@kisanfleet.com";
      document.getElementById("aprof-disp-location").textContent = currentUser.location || "Ahmedabad District Fleet Hub";
      document.getElementById("aprof-disp-vehicle-type").textContent = currentUser.vehicle_type || currentUser.fleet || "10T Commercial Truck";
      document.getElementById("aprof-disp-vehicle-no").textContent = currentUser.vehicle_no || "GJ-01-AX-4821";

      // Completed Trips History (FEATURE 7)
      const container = document.getElementById("aggregator-completed-trips-container");
      if (container) {
        container.innerHTML = "";
        const jobs = await getAggregatorJobsData();
        const completedJobs = jobs.filter(j => j.status === 'completed' || j.status === 'delivered');

        if (completedJobs.length === 0) {
          container.innerHTML = `<div class="p-4 bg-slate-50 rounded-2xl border border-slate-100 text-center text-xs text-slate-400">No completed trips on record yet.</div>`;
        } else {
          completedJobs.forEach(j => {
            container.innerHTML += `
              <div class="p-3.5 bg-slate-50 rounded-2xl border border-slate-200/80 shadow-2xs space-y-1.5 text-xs">
                <div class="flex justify-between items-start">
                  <div>
                    <span class="font-black text-slate-900">Trip #${j.id} (${j.order_number || 'Order #' + j.order_id})</span>
                    <div class="text-[11px] text-slate-500">${j.waste_type} • <b>${j.actual_quantity || j.expected_quantity} Tonnes Delivered</b></div>
                  </div>
                  <span class="text-[9px] font-black uppercase px-2 py-0.5 rounded-full ${j.status === 'completed' ? 'bg-emerald-100 text-emerald-800' : 'bg-purple-100 text-purple-800'}">
                    ${j.status === 'completed' ? 'Completed' : 'Delivered'}
                  </span>
                </div>
                <div class="text-[11px] text-slate-600 pl-2 border-l-2 border-blue-400 space-y-0.5">
                  <div><b>Pickup:</b> ${j.farmer_name} (${j.pickup_location})</div>
                  <div><b>Delivery:</b> ${j.buyer_name} (${j.delivery_location})</div>
                </div>
                <div class="flex justify-between items-center text-[10px] text-slate-400 pt-1 border-t border-slate-200/50">
                  <span>Delivered: ${j.delivered_at ? j.delivered_at.slice(0, 10) : '2026-11-22'}</span>
                  <span class="font-bold text-slate-600">Settled Payout: ₹${j.estimated_cost || 2500}</span>
                </div>
              </div>
            `;
          });
        }
      }
    }

    function toggleAggregatorProfileEdit() {
      const viewMode = document.getElementById("aprof-view-mode");
      const editForm = document.getElementById("aprof-edit-form");
      const btn = document.getElementById("btn-edit-agg-prof");
      if (!viewMode || !editForm) return;

      const isEditing = !editForm.classList.contains("hidden");
      if (isEditing) {
        editForm.classList.add("hidden");
        viewMode.classList.remove("hidden");
        btn.textContent = "Edit Profile";
      } else {
        document.getElementById("aprof-input-name").value = currentUser.name;
        document.getElementById("aprof-input-phone").value = (currentUser.phone || "9876543212").replace(/\D/g, '').slice(-10);
        document.getElementById("aprof-input-email").value = currentUser.email || "trans@kisanfleet.com";
        document.getElementById("aprof-input-location").value = currentUser.location || "Ahmedabad District Fleet Hub";
        document.getElementById("aprof-input-vehicle-type").value = currentUser.vehicle_type || "10T Commercial Truck";
        document.getElementById("aprof-input-vehicle-no").value = currentUser.vehicle_no || "GJ-01-AX-4821";

        viewMode.classList.add("hidden");
        editForm.classList.remove("hidden");
        btn.textContent = "Cancel Edit";
      }
    }
    window.toggleAggregatorProfileEdit = toggleAggregatorProfileEdit;

    async function handleSaveAggregatorProfile(e) {
      e.preventDefault();
      const name = document.getElementById("aprof-input-name").value.trim();
      const phone = document.getElementById("aprof-input-phone").value.trim();
      const email = document.getElementById("aprof-input-email").value.trim();
      const loc = document.getElementById("aprof-input-location").value.trim();
      const vtype = document.getElementById("aprof-input-vehicle-type").value;
      const vno = document.getElementById("aprof-input-vehicle-no").value.trim().toUpperCase();

      if (phone.length !== 10 || !/^\d{10}$/.test(phone)) {
        alert("Mobile number must be exactly 10 digits.");
        return;
      }
      if (!email || !email.includes("@")) {
        alert("Please enter a valid email address.");
        return;
      }

      currentUser.name = name;
      currentUser.phone = "+91 " + phone;
      currentUser.email = email;
      currentUser.location = loc;
      currentUser.vehicle_type = vtype;
      currentUser.fleet = vtype;
      currentUser.vehicle_no = vno;

      // Update in store
      const uIndex = store.users.findIndex(u => u.id === currentUser.id);
      if (uIndex >= 0) {
        store.users[uIndex] = { ...currentUser };
      }
      persist();

      toggleAggregatorProfileEdit();
      renderAggregatorProfile();
      alert("✓ Aggregator profile & vehicle details updated successfully.");
    }
    window.handleSaveAggregatorProfile = handleSaveAggregatorProfile;
"""

# Replace old renderAggregatorDashboard and advanceTransportJob with new aggregator suite
pattern_old_agg = r'// ROLE 3: AGGREGATOR / TRANSPORTER DASHBOARD\s*// ====================================================\s*async function renderAggregatorDashboard\(\).*?async function advanceTransportJob\(.*?\n    \}'
match_old_agg = re.search(pattern_old_agg, content, re.DOTALL)
if match_old_agg:
    content = content[:match_old_agg.start()] + new_aggregator_js.strip() + content[match_old_agg.end():]
    print("Replaced old aggregator dashboard logic with full Aggregator suite.")
else:
    print("Could not find old aggregator dashboard pattern. Searching alternative...")
    # fallback search
    idx = content.find("async function renderAggregatorDashboard()")
    if idx >= 0:
        end_idx = content.find("// ROLE 4: ADMIN DASHBOARD", idx)
        if end_idx >= 0:
            content = content[:idx] + new_aggregator_js.strip() + "\n\n    " + content[end_idx:]
            print("Replaced aggregator logic using boundary markers.")

with open("docs/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Step 2 complete.")
