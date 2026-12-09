import re

def update_html():
    with open('docs/index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Add #admin-drawer-menu into #farmer-drawer
    admin_drawer_markup = """      <!-- Aggregator Drawer Menu (Home, Assigned Jobs, Active Trips) -->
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
      </div>

      <!-- Admin Drawer Menu (Dashboard, Users, Marketplace, Orders & Transport, Issues & Disputes) -->
      <div id="admin-drawer-menu" class="space-y-1 hidden">
        <button onclick="handleAdminDrawerNav('dashboard')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-purple-50 hover:text-purple-700 transition">
          <span class="text-base">🏠</span>
          <span>Dashboard</span>
        </button>
        <button onclick="handleAdminDrawerNav('users')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-purple-50 hover:text-purple-700 transition">
          <span class="text-base">👥</span>
          <span>Users</span>
        </button>
        <button onclick="handleAdminDrawerNav('marketplace')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-purple-50 hover:text-purple-700 transition">
          <span class="text-base">🌾</span>
          <span>Marketplace</span>
        </button>
        <button onclick="handleAdminDrawerNav('orders')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-purple-50 hover:text-purple-700 transition">
          <span class="text-base">📦</span>
          <span>Orders &amp; Transport</span>
        </button>
        <button onclick="handleAdminDrawerNav('issues')" class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-800 hover:bg-purple-50 hover:text-purple-700 transition">
          <span class="text-base">⚠️</span>
          <span>Issues &amp; Disputes</span>
        </button>
      </div>"""

    target_agg_drawer = """      <!-- Aggregator Drawer Menu (Home, Assigned Jobs, Active Trips) -->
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
      </div>"""

    if target_agg_drawer in html:
        html = html.replace(target_agg_drawer, admin_drawer_markup)
        print("✓ Admin drawer menu added")
    else:
        print("! Could not find aggregator drawer target")

    # 2. Replace #view-admin with complete 6-section UI
    view_admin_new = """      <!-- ========================================== -->
      <!-- VIEW 5: ROLE 4 - COMPLETE ADMIN SECTION   -->
      <!-- ========================================== -->
      <section id="view-admin" class="space-y-4 hidden">

        <!-- SUBSECTION 1: ADMIN DASHBOARD (DYNAMIC OVERVIEW & KPIS) -->
        <div id="admin-sub-dashboard" class="space-y-4">
          <!-- 1. Header Card -->
          <div class="bg-gradient-to-br from-purple-50 to-indigo-100/70 p-4 rounded-3xl border border-purple-200 shadow-xs">
            <div class="flex items-start justify-between">
              <div>
                <span class="text-[11px] font-bold text-purple-800">Platform Operations &amp; Moderation</span>
                <h2 id="admin-dash-greeting" class="text-lg font-black text-slate-900 leading-tight">Admin Console 🛡️</h2>
                <div class="text-xs text-purple-900 font-semibold mt-1">Platform Operations • System State: Healthy</div>
                <div class="mt-1.5">
                  <span class="inline-block px-2.5 py-0.5 bg-white border border-purple-300 rounded-lg text-[10px] font-black text-purple-800 shadow-2xs">
                    Profile ID: AGY-ADM-4001
                  </span>
                </div>
              </div>
              <span class="text-3xl bg-white p-2 rounded-2xl shadow-xs">🛡️</span>
            </div>
          </div>

          <!-- 2. Dynamic Platform KPI Cards (10 Actual Records) -->
          <div class="space-y-1.5">
            <h3 class="text-xs font-black text-slate-800 uppercase tracking-wider px-1">Platform Statistics (Real-time DB)</h3>
            <div class="grid grid-cols-2 gap-2 text-center text-xs">
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Total Users</div>
                <div id="admin-kpi-users" class="text-lg font-black text-slate-900 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-agri-600 uppercase tracking-wider">Total Farmers</div>
                <div id="admin-kpi-farmers" class="text-lg font-black text-agri-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-harvest-600 uppercase tracking-wider">Total Buyers</div>
                <div id="admin-kpi-buyers" class="text-lg font-black text-harvest-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-blue-600 uppercase tracking-wider">Total Aggregators</div>
                <div id="admin-kpi-aggregators" class="text-lg font-black text-blue-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Active Listings</div>
                <div id="admin-kpi-listings" class="text-lg font-black text-agri-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Active Demands</div>
                <div id="admin-kpi-requirements" class="text-lg font-black text-harvest-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-slate-400 uppercase tracking-wider">Total Orders</div>
                <div id="admin-kpi-orders" class="text-lg font-black text-purple-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-emerald-600 uppercase tracking-wider">Completed Orders</div>
                <div id="admin-kpi-orders-completed" class="text-lg font-black text-emerald-700 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-amber-600 uppercase tracking-wider">Pending Orders</div>
                <div id="admin-kpi-orders-pending" class="text-lg font-black text-amber-600 mt-0.5">0</div>
              </div>
              <div class="p-3 bg-white rounded-2xl border border-slate-200 shadow-xs">
                <div class="text-[9px] font-black text-red-600 uppercase tracking-wider">Open Disputes</div>
                <div id="admin-kpi-disputes" class="text-lg font-black text-red-600 mt-0.5">0</div>
              </div>
            </div>
          </div>

          <!-- 3. Recent Platform Activity Log -->
          <div class="space-y-2">
            <div class="flex justify-between items-center px-1">
              <h3 class="text-xs font-black text-slate-800 uppercase tracking-wider">Recent Platform Activity</h3>
              <span class="text-[10px] text-slate-400 font-bold">Live Activity Feed</span>
            </div>
            <div id="admin-recent-activity-container" class="space-y-2">
              <!-- Dynamically populated -->
            </div>
          </div>
        </div>

        <!-- SUBSECTION 2: USER MANAGEMENT -->
        <div id="admin-sub-users" class="space-y-4 hidden">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-base font-black text-slate-900 leading-tight">Registered Users Management</h2>
              <p class="text-[11px] text-slate-500 font-medium">Audit registered platform accounts &amp; enforce access</p>
            </div>
            <span id="badge-users-total" class="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-purple-100 text-purple-800">0 Users</span>
          </div>

          <!-- Role Filter Tabs -->
          <div class="flex gap-1.5 overflow-x-auto no-scrollbar pb-1 text-xs">
            <button onclick="setAdminUserRoleFilter('all')" id="btn-u-filter-all" class="px-3 py-1.5 rounded-xl font-bold bg-purple-700 text-white shadow-xs whitespace-nowrap">All Roles</button>
            <button onclick="setAdminUserRoleFilter('farmer')" id="btn-u-filter-farmer" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Farmers</button>
            <button onclick="setAdminUserRoleFilter('buyer')" id="btn-u-filter-buyer" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Buyers</button>
            <button onclick="setAdminUserRoleFilter('aggregator')" id="btn-u-filter-aggregator" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Aggregators</button>
            <button onclick="setAdminUserRoleFilter('admin')" id="btn-u-filter-admin" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Admins</button>
          </div>

          <!-- Search Bar -->
          <div class="relative">
            <input type="text" id="admin-user-search-input" oninput="renderAdminUsers()" placeholder="Search users by name, username, email, phone..." class="w-full pl-9 pr-3 py-2 bg-white border border-slate-200 rounded-xl text-xs placeholder:text-slate-400 focus:outline-none focus:border-purple-600" />
            <span class="absolute left-3 top-2.5 text-slate-400 text-xs">🔍</span>
          </div>

          <!-- Users List Container -->
          <div id="admin-users-list-container" class="space-y-2.5">
            <!-- Dynamically populated -->
          </div>
        </div>

        <!-- SUBSECTION 3: MARKETPLACE AUDIT (FARMER LISTINGS & BUYER DEMANDS) -->
        <div id="admin-sub-marketplace" class="space-y-4 hidden">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-base font-black text-slate-900 leading-tight">Marketplace &amp; Listings Moderation</h2>
              <p class="text-[11px] text-slate-500 font-medium">Audit crop residue listings and buyer procurement requirements</p>
            </div>
          </div>

          <!-- Marketplace Subtabs -->
          <div class="flex border-b border-slate-200 text-xs font-black">
            <button onclick="switchAdminMarketplaceSubtab('listings')" id="admin-market-subtab-listings" class="flex-1 py-2 text-center border-b-2 border-purple-700 text-purple-700">🌾 Farmer Listings</button>
            <button onclick="switchAdminMarketplaceSubtab('demands')" id="admin-market-subtab-demands" class="flex-1 py-2 text-center text-slate-400 hover:text-slate-700">📋 Buyer Demands</button>
          </div>

          <!-- Listings Pane -->
          <div id="admin-pane-listings" class="space-y-3">
            <div class="flex gap-2">
              <input type="text" id="admin-listing-search" oninput="renderAdminListings()" placeholder="Search residue listings..." class="flex-1 px-3 py-2 bg-white border border-slate-200 rounded-xl text-xs" />
              <select id="admin-listing-status-filter" onchange="renderAdminListings()" class="px-2.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-700">
                <option value="all">All Status</option>
                <option value="available">Active / Available</option>
                <option value="reserved">Reserved</option>
                <option value="cancelled">Inactive / Cancelled</option>
              </select>
            </div>
            <div id="admin-listings-list-container" class="space-y-2.5">
              <!-- Dynamically populated -->
            </div>
          </div>

          <!-- Demands Pane -->
          <div id="admin-pane-demands" class="space-y-3 hidden">
            <div class="flex gap-2">
              <input type="text" id="admin-demand-search" oninput="renderAdminDemands()" placeholder="Search buyer demands..." class="flex-1 px-3 py-2 bg-white border border-slate-200 rounded-xl text-xs" />
              <select id="admin-demand-status-filter" onchange="renderAdminDemands()" class="px-2.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-700">
                <option value="all">All Status</option>
                <option value="open">Active / Open</option>
                <option value="fulfilled">Fulfilled</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </div>
            <div id="admin-demands-list-container" class="space-y-2.5">
              <!-- Dynamically populated -->
            </div>
          </div>
        </div>

        <!-- SUBSECTION 4: ORDERS, SETTLEMENTS & TRANSPORT MANAGEMENT -->
        <div id="admin-sub-orders" class="space-y-4 hidden">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-base font-black text-slate-900 leading-tight">Orders &amp; Transport Logistics</h2>
              <p class="text-[11px] text-slate-500 font-medium">Multi-farmer allocation tracking &amp; aggregator job dispatch</p>
            </div>
          </div>

          <!-- Orders/Transport Subtabs -->
          <div class="flex border-b border-slate-200 text-xs font-black">
            <button onclick="switchAdminOrdersSubtab('orders')" id="admin-orders-subtab-orders" class="flex-1 py-2 text-center border-b-2 border-purple-700 text-purple-700">📦 Orders &amp; Contributions</button>
            <button onclick="switchAdminOrdersSubtab('transport')" id="admin-orders-subtab-transport" class="flex-1 py-2 text-center text-slate-400 hover:text-slate-700">🚛 Transport Jobs</button>
          </div>

          <!-- Orders Pane -->
          <div id="admin-pane-orders" class="space-y-3">
            <div class="flex gap-2">
              <input type="text" id="admin-order-search" oninput="renderAdminOrders()" placeholder="Search order ID, buyer, farmer..." class="flex-1 px-3 py-2 bg-white border border-slate-200 rounded-xl text-xs" />
              <select id="admin-order-status-filter" onchange="renderAdminOrders()" class="px-2.5 py-2 bg-white border border-slate-200 rounded-xl text-xs font-bold text-slate-700">
                <option value="all">All Status</option>
                <option value="pending">Pending</option>
                <option value="in_transit">In Transit</option>
                <option value="completed">Completed</option>
              </select>
            </div>
            <div id="admin-orders-list-container" class="space-y-3">
              <!-- Dynamically populated with multi-farmer contributions -->
            </div>
          </div>

          <!-- Transport Jobs Pane -->
          <div id="admin-pane-transport" class="space-y-3 hidden">
            <div class="flex gap-1.5 overflow-x-auto no-scrollbar pb-1 text-xs">
              <button onclick="setAdminTransportFilter('all')" id="btn-t-filter-all" class="px-3 py-1.5 rounded-xl font-bold bg-purple-700 text-white shadow-xs whitespace-nowrap">All Trips</button>
              <button onclick="setAdminTransportFilter('unassigned')" id="btn-t-filter-unassigned" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">⚠️ Needs Aggregator</button>
              <button onclick="setAdminTransportFilter('active')" id="btn-t-filter-active" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">In Transit</button>
              <button onclick="setAdminTransportFilter('completed')" id="btn-t-filter-completed" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Completed</button>
            </div>
            <div id="admin-transport-jobs-container" class="space-y-3">
              <!-- Dynamically populated -->
            </div>
          </div>
        </div>

        <!-- SUBSECTION 5: ISSUES & DISPUTES ESCALATION DESK -->
        <div id="admin-sub-issues" class="space-y-4 hidden">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-base font-black text-slate-900 leading-tight">Disputes &amp; Support Escalation</h2>
              <p class="text-[11px] text-slate-500 font-medium">Investigate complaints, quality disputes &amp; record resolutions</p>
            </div>
            <span id="badge-disputes-count" class="px-2.5 py-0.5 rounded-full text-[10px] font-black bg-red-100 text-red-800">0 Open</span>
          </div>

          <!-- Status Filter Tabs -->
          <div class="flex gap-1.5 overflow-x-auto no-scrollbar pb-1 text-xs">
            <button onclick="setAdminIssueFilter('all')" id="btn-iss-all" class="px-3 py-1.5 rounded-xl font-bold bg-purple-700 text-white shadow-xs whitespace-nowrap">All Tickets</button>
            <button onclick="setAdminIssueFilter('open')" id="btn-iss-open" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Open</button>
            <button onclick="setAdminIssueFilter('under_review')" id="btn-iss-review" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Under Review</button>
            <button onclick="setAdminIssueFilter('resolved')" id="btn-iss-resolved" class="px-3 py-1.5 rounded-xl font-bold bg-slate-100 text-slate-600 hover:bg-slate-200 whitespace-nowrap">Resolved</button>
          </div>

          <div id="admin-issues-list-container" class="space-y-3">
            <!-- Dynamically populated -->
          </div>
        </div>

        <!-- SUBSECTION 6: ADMIN PROFILE & SECURITY SETTINGS -->
        <div id="admin-sub-profile" class="space-y-4 hidden">
          <!-- Profile Header Card -->
          <div class="bg-gradient-to-br from-purple-50 to-indigo-100/70 p-5 rounded-3xl border border-purple-200 shadow-xs text-center space-y-2">
            <div class="w-16 h-16 rounded-3xl bg-white border-2 border-purple-300 text-3xl flex items-center justify-center mx-auto shadow-xs">
              🛡️
            </div>
            <div>
              <h2 id="admprof-disp-name-head" class="font-black text-lg text-slate-900 leading-tight">System Administrator</h2>
              <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-purple-100 text-purple-800 text-[10px] font-black uppercase tracking-wider mt-1">
                🛡️ Verified Platform Administrator
              </div>
              <div class="mt-1.5">
                <span class="inline-block px-3 py-1 bg-white border border-purple-300 rounded-xl text-xs font-black text-purple-800 shadow-2xs">
                  Profile ID: AGY-ADM-4001
                </span>
              </div>
            </div>
            <div class="text-xs text-purple-900 font-bold">📍 Platform Headquarters, Gandhinagar</div>
          </div>

          <!-- Personal Details Card -->
          <div class="bg-white p-5 rounded-3xl border border-slate-200 shadow-xs space-y-3 text-xs">
            <div class="flex justify-between items-center pb-2 border-b border-slate-100">
              <h3 class="font-black text-slate-900 text-xs uppercase tracking-wider">Account &amp; Security Credentials</h3>
              <button onclick="toggleAdminProfileEdit()" id="btn-edit-admin-prof" class="text-purple-700 font-bold hover:underline">Edit Profile</button>
            </div>

            <!-- View Mode -->
            <div id="admprof-view-mode" class="grid grid-cols-2 gap-3 py-1">
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Full Name</span>
                <span id="admprof-disp-name" class="font-bold text-slate-800 text-xs">System Administrator</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Username</span>
                <span id="admprof-disp-username" class="font-bold text-slate-800 text-xs">admin</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Mobile Number</span>
                <span id="admprof-disp-phone" class="font-bold text-slate-800 text-xs">+91 98765 43213</span>
              </div>
              <div class="p-2.5 bg-slate-50 rounded-xl">
                <span class="text-[10px] text-slate-400 block font-semibold">Email Address</span>
                <span id="admprof-disp-email" class="font-bold text-slate-800 text-xs">admin@agriwaste.com</span>
              </div>
              <div class="p-2.5 bg-purple-50/60 rounded-xl border border-purple-100 col-span-2">
                <span class="text-[10px] text-purple-700 block font-semibold">Administrative Role</span>
                <span class="font-black text-purple-900 text-xs">Super Administrator (Full Platform Moderation)</span>
              </div>
            </div>

            <!-- Edit Mode Form -->
            <form id="admprof-edit-form" onsubmit="handleSaveAdminProfile(event)" class="space-y-3 hidden">
              <div>
                <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Full Name *</label>
                <input type="text" id="admprof-input-name" required class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
              </div>
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Mobile Number (10 digits) *</label>
                  <input type="tel" id="admprof-input-phone" required maxlength="10" class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-600 mb-0.5">Email Address *</label>
                  <input type="email" id="admprof-input-email" required class="w-full px-2.5 py-1.5 border border-slate-300 rounded-lg text-xs" />
                </div>
              </div>
              <p class="text-[10px] text-slate-400">Note: Administrative role assignment is strictly locked and cannot be self-modified.</p>
              <div class="flex gap-2 pt-1">
                <button type="submit" class="flex-1 py-2 bg-purple-700 hover:bg-purple-800 text-white font-bold rounded-xl text-xs">Save Profile Changes</button>
                <button type="button" onclick="toggleAdminProfileEdit()" class="px-3 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs">Cancel</button>
              </div>
            </form>
          </div>

          <!-- Sign Out -->
          <div class="bg-white p-3 rounded-2xl border border-slate-200 shadow-xs">
            <button onclick="handleLogout()" class="w-full py-2.5 bg-red-50 hover:bg-red-100 text-red-700 text-xs font-black rounded-xl transition flex items-center justify-center gap-1.5">
              <span>🚪</span><span>Sign Out of Account</span>
            </button>
          </div>
        </div>

      </section>"""

    target_view_admin = re.search(r'<!-- VIEW 5: ROLE 4 - ADMIN DASHBOARD[\s\S]*?</section>', html)
    if target_view_admin:
        html = html[:target_view_admin.start()] + view_admin_new + html[target_view_admin.end():]
        print("✓ #view-admin replaced with comprehensive 6-subsection UI")
    else:
        print("! Could not find target_view_admin")

    # 3. Add Admin Modals (User Details & Aggregator Assignment) right before </main> or after other modals
    admin_modals = """  <!-- MODAL: ADMIN USER DETAILS -->
  <div id="modal-admin-user-detail" class="fixed inset-0 bg-black/50 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 hidden">
    <div class="bg-white rounded-t-3xl sm:rounded-3xl w-full max-w-md p-5 space-y-3.5 max-h-[90vh] overflow-y-auto no-scrollbar shadow-2xl">
      <div class="flex justify-between items-center pb-2 border-b border-slate-100">
        <h3 class="font-black text-sm text-slate-900 flex items-center gap-1.5">
          <span>👤</span> User Account Record
        </h3>
        <button onclick="closeAdminUserModal()" class="w-7 h-7 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center">&times;</button>
      </div>
      <div id="admin-user-detail-content" class="space-y-3 text-xs">
        <!-- Populated dynamically -->
      </div>
    </div>
  </div>

  <!-- MODAL: ADMIN ASSIGN AGGREGATOR TO TRANSPORT JOB -->
  <div id="modal-admin-assign-aggregator" class="fixed inset-0 bg-black/50 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 hidden">
    <div class="bg-white rounded-t-3xl sm:rounded-3xl w-full max-w-md p-5 space-y-3.5 max-h-[90vh] overflow-y-auto no-scrollbar shadow-2xl">
      <div class="flex justify-between items-center pb-2 border-b border-slate-100">
        <h3 class="font-black text-sm text-slate-900 flex items-center gap-1.5">
          <span>🚛</span> Assign Aggregator to Trip
        </h3>
        <button onclick="closeAdminAssignModal()" class="w-7 h-7 rounded-full bg-slate-100 text-slate-500 font-bold flex items-center justify-center">&times;</button>
      </div>
      <div id="admin-assign-job-summary" class="p-3 bg-purple-50 rounded-2xl border border-purple-100 text-xs space-y-1">
        <!-- Populated via openAdminAssignModal -->
      </div>
      <form onsubmit="handleConfirmAssignAggregator(event)" class="space-y-3 text-xs">
        <input type="hidden" id="admin-assign-job-id" />
        <div>
          <label class="block font-bold text-slate-700 mb-1">Select Active Transport Partner *</label>
          <select id="admin-select-aggregator" required class="w-full px-3 py-2 border border-slate-300 rounded-xl bg-white font-bold text-slate-800 text-xs">
            <!-- Dynamically populated with active aggregators -->
          </select>
        </div>
        <p class="text-[10px] text-slate-400">The assigned transport partner will receive this trip dispatch in their active account.</p>
        <div class="flex gap-2 pt-1">
          <button type="submit" class="flex-1 py-2.5 bg-purple-700 hover:bg-purple-800 text-white font-bold rounded-xl text-xs transition active:scale-95 shadow-xs">
            Confirm Assignment
          </button>
          <button type="button" onclick="closeAdminAssignModal()" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold rounded-xl text-xs">
            Cancel
          </button>
        </div>
      </form>
    </div>
  </div>
"""

    if "<!-- MODAL: CONFIRM PICKUP" in html:
        html = html.replace("<!-- MODAL: CONFIRM PICKUP", admin_modals + "\n  <!-- MODAL: CONFIRM PICKUP")
        print("✓ Admin modals added")
    else:
        print("! Could not find modal pickup target")

    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("✓ HTML structure updated successfully")

if __name__ == '__main__':
    update_html()
