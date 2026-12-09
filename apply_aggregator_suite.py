import re

with open("docs/index.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. NEW HTML FOR #view-aggregator
new_view_aggregator = """      <!-- ========================================== -->
      <!-- VIEW 4: ROLE 3 - AGGREGATOR SECTION        -->
      <!-- ========================================== -->
      <section id="view-aggregator" class="space-y-4 hidden pb-24">
        
        <!-- SUBTAB 1: HOME / DASHBOARD (FEATURE 2) -->
        <div id="aggregator-sub-home" class="space-y-4">
          <!-- 1. Greeting & Fleet Hub -->
          <div class="bg-gradient-to-br from-blue-50 to-sky-100/70 p-4 rounded-3xl border border-blue-200 shadow-xs">
            <div class="flex items-start justify-between">
              <div>
                <span class="text-[11px] font-bold text-blue-800">Logistics &amp; Fleet Operations,</span>
                <h2 id="trans-dash-greeting" class="text-lg font-black text-slate-900 leading-tight">Harpreet Singh 👋</h2>
                <div id="trans-dash-fleet" class="text-xs text-blue-900 font-semibold mt-1 flex items-center gap-1">
                  🚛 Kisan Fleet Logistics • 10T Commercial Fleet
                </div>
              </div>
              <span class="text-3xl bg-white p-2 rounded-2xl shadow-xs">🚛</span>
            </div>
          </div>

          <!-- 2. Actual Database KPI Cards (4 Metrics) -->
          <div class="grid grid-cols-2 gap-2 text-center text-xs">
            <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
              <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Total Assigned Trips</div>
              <div id="trans-stat-assigned" class="text-lg font-black text-blue-700 mt-0.5">0</div>
            </div>
            <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
              <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Pending Pickups</div>
              <div id="trans-stat-pickups" class="text-lg font-black text-amber-600 mt-0.5">0</div>
            </div>
            <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
              <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Pending Deliveries</div>
              <div id="trans-stat-pending" class="text-lg font-black text-blue-700 mt-0.5">0</div>
            </div>
            <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
              <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Completed Trips</div>
              <div id="trans-stat-completed" class="text-lg font-black text-emerald-700 mt-0.5">0</div>
            </div>
          </div>

          <!-- 3. Primary Quick Actions -->
          <div class="grid grid-cols-2 gap-2 text-xs font-black">
            <button onclick="switchAggregatorTab('assigned')" class="p-3.5 bg-blue-600 hover:bg-blue-700 text-white rounded-2xl shadow-xs flex items-center justify-center gap-2 transition active:scale-95">
              <span class="text-base">📋</span>
              <span>Review Assignments</span>
            </button>
            <button onclick="switchAggregatorTab('active')" class="p-3.5 bg-white border border-slate-200 hover:bg-slate-50 text-slate-800 rounded-2xl shadow-xs flex items-center justify-center gap-2 transition active:scale-95">
              <span class="text-base">🚛</span>
              <span>Manage Active Trips</span>
            </button>
          </div>

          <!-- 4. Active Trips Summary -->
          <div class="space-y-2">
            <div class="flex justify-between items-center px-1">
              <h3 class="text-xs font-black text-slate-800 uppercase tracking-wider">Active Trips Summary</h3>
              <button onclick="switchAggregatorTab('active')" class="text-[11px] font-bold text-blue-700 hover:underline">View All Active →</button>
            </div>
            <div id="aggregator-active-summary-container" class="space-y-2.5">
              <!-- Dynamically populated -->
            </div>
          </div>
        </div>

        <!-- SUBTAB 2: ASSIGNED TRANSPORT JOBS (FEATURE 3) -->
        <div id="aggregator-sub-assigned" class="space-y-4 hidden">
          <div class="flex justify-between items-center">
            <div>
              <h2 class="text-base font-black text-slate-900 leading-tight">Assigned Transport Jobs</h2>
              <p class="text-[11px] text-slate-500 font-medium">New collection dispatches awaiting your acceptance</p>
            </div>
            <span id="badge-assigned-count" class="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-blue-100 text-blue-800">0 New</span>
          </div>

          <div id="aggregator-assigned-jobs-container" class="space-y-3">
            <!-- Dynamically populated with complete job cards & accept/reject buttons -->
          </div>
        </div>

        <!-- SUBTAB 3: ACTIVE TRIPS & PICKUP/DELIVERY MANAGEMENT (FEATURE 4, 5, 6) -->
        <div id="aggregator-sub-active" class="space-y-4 hidden">
          <div>
            <h2 class="text-base font-black text-slate-900 leading-tight">Active Trips &amp; Logistics</h2>
            <p class="text-[11px] text-slate-500 font-medium">Manage ongoing pickups, transit, and factory deliveries</p>
          </div>

          <!-- Filter Pills -->
          <div class="flex gap-1.5 overflow-x-auto pb-1 text-xs font-bold no-scrollbar">
            <button onclick="setAggregatorActiveFilter('all')" id="aaf-all" class="px-3 py-1.5 bg-blue-600 text-white rounded-xl shadow-xs whitespace-nowrap">All Active</button>
            <button onclick="setAggregatorActiveFilter('accepted')" id="aaf-accepted" class="px-3 py-1.5 bg-white border border-slate-200 text-slate-700 rounded-xl whitespace-nowrap hover:bg-slate-50">Pending Pickup</button>
            <button onclick="setAggregatorActiveFilter('picked_up')" id="aaf-transit" class="px-3 py-1.5 bg-white border border-slate-200 text-slate-700 rounded-xl whitespace-nowrap hover:bg-slate-50">In Transit</button>
            <button onclick="setAggregatorActiveFilter('delivered')" id="aaf-delivered" class="px-3 py-1.5 bg-white border border-slate-200 text-slate-700 rounded-xl whitespace-nowrap hover:bg-slate-50">Delivered</button>
          </div>

          <div id="aggregator-active-trips-container" class="space-y-3">
            <!-- Dynamically populated with accepted/picked_up/delivered trips -->
          </div>
        </div>

        <!-- SUBTAB 4: AGGREGATOR PROFILE & COMPLETED TRIPS (FEATURE 7, 8) -->
        <div id="aggregator-sub-profile" class="space-y-4 hidden">
          <div class="flex items-center justify-between pb-1">
            <button onclick="switchAggregatorTab('home')" class="px-2.5 py-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs flex items-center gap-1 transition">
              <span>←</span><span>Back to Home</span>
            </button>
          </div>

          <!-- Profile Header Card -->
          <div class="bg-gradient-to-br from-blue-50 to-sky-100/70 p-5 rounded-3xl border border-blue-200 shadow-xs text-center space-y-2">
            <div class="w-16 h-16 rounded-3xl bg-white border-2 border-blue-300 text-3xl flex items-center justify-center mx-auto shadow-xs">
              🚛
            </div>
            <div>
              <h2 id="aprof-name" class="font-black text-lg text-slate-900 leading-tight">Harpreet Singh</h2>
              <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 text-[10px] font-black uppercase tracking-wider mt-1">
                🚛 Verified Agricultural Logistics Partner
              </div>
              <div class="mt-1.5">
                <span class="inline-block px-3 py-1 bg-white border border-blue-300 rounded-xl text-xs font-black text-blue-800 shadow-2xs">
                  Profile ID: <span id="aprof-badge-id">AGY-TRN-3001</span>
                </span>
              </div>
            </div>
            <div id="aprof-location-tag" class="text-xs text-blue-900 font-bold">📍 Ahmedabad District Fleet Hub</div>
          </div>

          <!-- Personal & Vehicle Details Card -->
          <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-center pb-2 border-b border-slate-100">
              <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider">Personal &amp; Transportation Details</h3>
              <button onclick="toggleAggregatorProfileEdit()" id="btn-edit-agg-prof" class="text-blue-700 font-bold hover:underline">Edit Profile</button>
            </div>

            <!-- View Mode -->
            <div id="aprof-view-mode" class="grid grid-cols-2 gap-3 py-1">
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Full Name</span>
                <span id="aprof-disp-name" class="font-bold text-slate-800 text-xs">Harpreet Singh</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Username</span>
                <span id="aprof-disp-username" class="font-bold text-slate-800 text-xs">kisan_trans</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Mobile Number</span>
                <span id="aprof-disp-phone" class="font-bold text-slate-800 text-xs">+91 98765 43212</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Email Address</span>
                <span id="aprof-disp-email" class="font-bold text-slate-800 text-xs">trans@kisanfleet.com</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl col-span-2">
                <span class="text-[10px] text-slate-400 block font-semibold">Operating District / Hub</span>
                <span id="aprof-disp-location" class="font-bold text-slate-800 text-xs">Ahmedabad District Fleet Hub</span>
              </div>
              <div class="p-2.5 bg-blue-50/60 rounded-xl border border-blue-100">
                <span class="text-[10px] text-blue-600 block font-semibold">Vehicle Type</span>
                <span id="aprof-disp-vehicle-type" class="font-bold text-blue-900 text-xs">10T Commercial Truck</span>
              </div>
              <div class="p-2.5 bg-blue-50/60 rounded-xl border border-blue-100">
                <span class="text-[10px] text-blue-600 block font-semibold">Vehicle Registration No.</span>
                <span id="aprof-disp-vehicle-no" class="font-bold text-blue-900 text-xs">GJ-01-AX-4821</span>
              </div>
            </div>

            <!-- Edit Mode Form -->
            <form id="aprof-edit-form" onsubmit="handleSaveAggregatorProfile(event)" class="space-y-3 hidden">
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Full Name *</label>
                <input type="text" id="aprof-input-name" required class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
              </div>
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Mobile Number (10 digits) *</label>
                  <input type="tel" id="aprof-input-phone" required maxlength="10" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Email Address *</label>
                  <input type="email" id="aprof-input-email" required class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
                </div>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Operating District / Hub Address *</label>
                <input type="text" id="aprof-input-location" required class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
              </div>
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Vehicle Type *</label>
                  <select id="aprof-input-vehicle-type" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs font-bold text-slate-800">
                    <option value="10T Commercial Truck">10T Commercial Truck</option>
                    <option value="Tractor Trolley (High Capacity)">Tractor Trolley (High Capacity)</option>
                    <option value="16-Wheeler Flatbed">16-Wheeler Flatbed</option>
                    <option value="Eicher Pro Tipper">Eicher Pro Tipper</option>
                  </select>
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Registration Number *</label>
                  <input type="text" id="aprof-input-vehicle-no" required placeholder="GJ-01-AX-4821" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs uppercase font-bold" />
                </div>
              </div>
              <div class="flex gap-2 pt-1">
                <button type="submit" class="flex-1 py-2 bg-blue-600 text-white font-bold rounded-xl text-xs shadow-xs">Save Changes</button>
                <button type="button" onclick="toggleAggregatorProfileEdit()" class="px-3 py-2 bg-slate-100 text-slate-700 font-bold rounded-xl text-xs">Cancel</button>
              </div>
            </form>
          </div>

          <!-- Completed Trips History Section (FEATURE 7) -->
          <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-center pb-2 border-b border-slate-100">
              <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider">Completed Trips History</h3>
              <span class="text-[10px] text-emerald-700 font-bold">Verified Drops</span>
            </div>
            <div id="aggregator-completed-trips-container" class="space-y-2">
              <!-- Dynamically populated with read-only completed trips -->
            </div>
          </div>

          <!-- Sign Out -->
          <div class="pt-1">
            <button onclick="handleLogout()" class="w-full py-3 bg-red-50 hover:bg-red-100 border border-red-200 text-red-700 font-black rounded-2xl text-xs transition flex items-center justify-center gap-2">
              <span>🚪</span>
              <span>Sign Out of Account</span>
            </button>
          </div>
        </div>

      </section>"""

# Replace the old view-aggregator
pattern_view = r'<!-- ========================================== -->\s*<!-- VIEW 4: ROLE 3 - AGGREGATOR DASHBOARD\s*-->\s*<!-- ========================================== -->\s*<section id="view-aggregator".*?</section>'
match_view = re.search(pattern_view, content, re.DOTALL)
if match_view:
    content = content[:match_view.start()] + new_view_aggregator + content[match_view.end():]
    print("Replaced view-aggregator successfully.")
else:
    print("Could not find view-aggregator pattern.")

# 2. MODALS FOR AGGREGATOR
aggregator_modals = """  <!-- MODAL: REJECT TRANSPORT JOB (AGGREGATOR) -->
  <div id="modal-reject-job" class="fixed inset-0 bg-black/50 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 hidden">
    <div class="bg-white rounded-t-3xl sm:rounded-3xl w-full max-w-md p-5 space-y-3.5 max-h-[90vh] overflow-y-auto no-scrollbar shadow-2xl">
      <div class="flex justify-between items-center pb-2 border-b border-slate-100">
        <h3 class="font-black text-sm text-slate-900 flex items-center gap-1.5">
          <span class="text-red-500">❌</span> Decline Transport Assignment
        </h3>
        <button onclick="closeRejectJobModal()" class="w-7 h-7 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center">&times;</button>
      </div>

      <div id="reject-job-summary" class="p-3 bg-red-50/60 rounded-2xl border border-red-100 text-xs space-y-1">
        <!-- Populated via openRejectJobModal -->
      </div>

      <form onsubmit="handleConfirmRejectJob(event)" class="space-y-3 text-xs">
        <input type="hidden" id="reject-job-id" />
        <div>
          <label class="block font-bold text-slate-700 mb-1">Reason for Declining *</label>
          <textarea id="reject-reason" rows="3" required placeholder="Please provide specific reason (e.g. Vehicle breakdown, Route beyond service radius, Fleet at full capacity)..." class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-medium text-xs"></textarea>
          <p class="text-[10px] text-slate-400 mt-0.5">This assignment will be returned to Admin for authorized reassignment.</p>
        </div>
        <div class="flex gap-2 pt-1">
          <button type="submit" class="flex-1 py-2.5 bg-red-600 hover:bg-red-700 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs">
            Confirm Rejection
          </button>
          <button type="button" onclick="closeRejectJobModal()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs">
            Cancel
          </button>
        </div>
      </form>
    </div>
  </div>

  <!-- MODAL: CONFIRM PICKUP & RECORD ACTUAL QUANTITY (AGGREGATOR) -->
  <div id="modal-pickup-confirmation" class="fixed inset-0 bg-black/50 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 hidden">
    <div class="bg-white rounded-t-3xl sm:rounded-3xl w-full max-w-md p-5 space-y-3.5 max-h-[90vh] overflow-y-auto no-scrollbar shadow-2xl">
      <div class="flex justify-between items-center pb-2 border-b border-slate-100">
        <h3 class="font-black text-sm text-slate-900 flex items-center gap-1.5">
          <span>🚜</span> Confirm Waste Collection / Pickup
        </h3>
        <button onclick="closePickupModal()" class="w-7 h-7 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center">&times;</button>
      </div>

      <div id="pickup-job-summary" class="p-3 bg-blue-50/60 rounded-2xl border border-blue-100 text-xs space-y-1">
        <!-- Populated via openPickupModal -->
      </div>

      <form onsubmit="handleConfirmPickup(event)" class="space-y-3 text-xs">
        <input type="hidden" id="pickup-job-id" />
        <input type="hidden" id="pickup-expected-qty" />

        <div>
          <label class="block font-bold text-slate-700 mb-1">Actual Quantity Collected (Tonnes) *</label>
          <input type="number" step="0.01" min="0.01" id="pickup-actual-qty" required oninput="validatePickupQuantity()" placeholder="Enter weighbridge / actual collected weight" class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-black text-sm text-slate-900" />
          <div id="pickup-qty-feedback" class="text-[11px] font-bold mt-1.5 hidden"></div>
        </div>

        <div>
          <label class="block font-bold text-slate-700 mb-1">Pickup Notes / Condition (Optional)</label>
          <input type="text" id="pickup-notes" placeholder="e.g. Loaded dry rice husk from farm storage, good condition" class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white text-xs" />
        </div>

        <div class="p-2.5 bg-amber-50 rounded-xl border border-amber-200 text-[10px] text-amber-800 font-semibold space-y-0.5">
          <div>📌 Farmer's original listing quantity is preserved.</div>
          <div>📌 Pickup confirmation cannot be submitted multiple times.</div>
          <div>📌 Both Farmer and Buyer will be updated with live transit status.</div>
        </div>

        <div class="flex gap-2 pt-1">
          <button type="submit" id="btn-submit-pickup" class="flex-1 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs">
            Confirm &amp; Start Transit
          </button>
          <button type="button" onclick="closePickupModal()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs">
            Cancel
          </button>
        </div>
      </form>
    </div>
  </div>
"""

# Insert modals before modal-issue
if '<div id="modal-issue"' in content:
    content = content.replace('<div id="modal-issue"', aggregator_modals + '\n  <div id="modal-issue"')
    print("Inserted aggregator modals successfully.")
else:
    print("Could not find modal-issue.")

with open("docs/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Step 1 complete.")
