import re

def reset_to_fresh():
    with open('docs/index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Remove 1-CLICK ROLE-BASED DEMO LOGIN block from HTML
    demo_login_pattern = re.compile(r'<!-- 1-CLICK ROLE-BASED DEMO LOGIN -->[\s\S]*?<!-- AUTH TABS -->')
    if demo_login_pattern.search(html):
        html = demo_login_pattern.sub('<!-- AUTH TABS -->', html)
        print("✓ Demo login buttons block removed from HTML")
    else:
        print("! Could not find demo login pattern")

    # 2. Clean input placeholders in auth view
    html = html.replace('placeholder="e.g. ramesh123 or ramesh@example.com"', 'placeholder="Enter username, email, or mobile number"')
    html = html.replace('placeholder="ramesh123"', 'placeholder="Choose a username"')
    html = html.replace('placeholder="e.g. Ramesh Patel"', 'placeholder="Enter your full name"')
    html = html.replace('placeholder="Company Name (e.g. Gujarat BioPower Ltd)"', 'placeholder="Company / Factory Name"')
    print("✓ Input placeholders cleaned")

    # 3. Clean static template placeholders
    html = html.replace('<div id="drawer-farmer-name" class="font-black text-sm text-slate-900 leading-tight">Ramesh Patel</div>',
                        '<div id="drawer-farmer-name" class="font-black text-sm text-slate-900 leading-tight">—</div>')
    html = html.replace('<h2 id="farmer-dash-greeting" class="text-lg font-black text-slate-900 leading-tight mt-0.5">Ramesh Patel 👋</h2>',
                        '<h2 id="farmer-dash-greeting" class="text-lg font-black text-slate-900 leading-tight mt-0.5">Welcome 👋</h2>')
    html = html.replace('<h2 id="bprof-company-name" class="font-black text-lg text-slate-900 leading-tight">Gujarat BioPower Ltd</h2>',
                        '<h2 id="bprof-company-name" class="font-black text-lg text-slate-900 leading-tight">—</h2>')
    html = html.replace('<span id="bprof-disp-company" class="font-bold text-slate-800 text-xs">Gujarat BioPower Ltd</span>',
                        '<span id="bprof-disp-company" class="font-bold text-slate-800 text-xs">—</span>')
    html = html.replace('<h2 id="trans-dash-greeting" class="text-lg font-black text-slate-900 leading-tight">Harpreet Singh 👋</h2>',
                        '<h2 id="trans-dash-greeting" class="text-lg font-black text-slate-900 leading-tight">Welcome 👋</h2>')
    html = html.replace('<h2 id="aprof-name" class="font-black text-lg text-slate-900 leading-tight">Harpreet Singh</h2>',
                        '<h2 id="aprof-name" class="font-black text-lg text-slate-900 leading-tight">—</h2>')
    html = html.replace('<span id="aprof-disp-name" class="font-bold text-slate-800 text-xs">Harpreet Singh</span>',
                        '<span id="aprof-disp-name" class="font-bold text-slate-800 text-xs">—</span>')
    html = html.replace('<span id="aprof-disp-username" class="font-bold text-slate-800 text-xs">kisan_trans</span>',
                        '<span id="aprof-disp-username" class="font-bold text-slate-800 text-xs">—</span>')
    html = html.replace('<h2 id="prof-name" class="font-black text-lg text-slate-900 leading-tight">Ramesh Patel</h2>',
                        '<h2 id="prof-name" class="font-black text-lg text-slate-900 leading-tight">—</h2>')
    html = html.replace('<span id="prof-disp-name" class="font-bold text-slate-800 text-xs">Ramesh Patel</span>',
                        '<span id="prof-disp-name" class="font-bold text-slate-800 text-xs">—</span>')
    print("✓ Static name placeholders cleaned")

    # 4. Replace defaultUsers and store with completely empty arrays
    target_store_block = re.search(r'// Local in-memory / localStorage fallback store for seamless offline draft mode[\s\S]*?async function apiRequest', html)
    if target_store_block:
        new_store_block = """// Local in-memory / localStorage store - Starts completely fresh with 0 preloaded data
    const defaultUsers = [];

    let store = {
      users: [],
      listings: [],
      requirements: [],
      orders: [],
      transportJobs: [],
      issues: []
    };

    // Purge any old demonstration localStorage records on fresh app launch
    const FRESH_STORAGE_KEY = "agriwaste_fresh_v7";
    if (localStorage.getItem("agriwaste_version") !== FRESH_STORAGE_KEY) {
      localStorage.clear();
      localStorage.setItem("agriwaste_version", FRESH_STORAGE_KEY);
    }

    try {
      const saved = localStorage.getItem("agriwaste_store_v7");
      if (saved) {
        store = { ...store, ...JSON.parse(saved) };
      }
    } catch(e) {}

    function persist() {
      try { localStorage.setItem("agriwaste_store_v7", JSON.stringify(store)); } catch(e){}
    }
    function saveStoreToLocal() {
      try { localStorage.setItem("agriwaste_store_v7", JSON.stringify(store)); } catch(e){}
    }

    async function apiRequest"""

        html = html[:target_store_block.start()] + new_store_block + html[target_store_block.end() - len('async function apiRequest'):]
        print("✓ Store and defaultUsers cleared to empty arrays; localStorage purge added")
    else:
        print("! Could not find target_store_block")

    # 5. Remove quickDemoLogin function from JavaScript
    quick_demo_pattern = re.compile(r'function quickDemoLogin\(role\) \{[\s\S]*?async function handleManualLogin')
    if quick_demo_pattern.search(html):
        html = quick_demo_pattern.sub('async function handleManualLogin', html)
        print("✓ quickDemoLogin function removed from script")
    else:
        print("! Could not find quickDemoLogin pattern")

    # 6. Update empty state text for Farmer My Listings
    old_fl_empty = """<div class="font-bold text-slate-800">No Listings in this category</div>
            <p>List your stubble and crop residue to receive purchase orders from industries.</p>
            <button onclick="openAddResidueModal()" class="px-4 py-2 bg-agri-700 text-white font-bold rounded-xl text-xs shadow-xs">+ Add Residue Listing</button>"""
    new_fl_empty = """<div class="font-bold text-slate-800">You haven't added any listings yet.</div>
            <p>List your stubble and crop residue to receive purchase orders from industries.</p>
            <button onclick="openAddResidueModal()" class="px-4 py-2 bg-agri-700 text-white font-bold rounded-xl text-xs shadow-xs">+ Add Waste Listing</button>"""
    html = html.replace(old_fl_empty, new_fl_empty)

    # 7. Update empty state text for Buyer My Requirements
    old_br_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📋</span>
              <div class="font-bold text-slate-800 text-xs">No Procurement Demands Yet</div>
              <p class="text-[11px] text-slate-400">Post your crop residue specifications to source directly from verified farmers.</p>
              <button onclick="openPostRequirementModal()" class="mt-1 px-4 py-2 bg-harvest-600 text-white font-bold rounded-xl text-xs shadow-xs">+ Post Requirement</button>
            </div>"""
    new_br_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📋</span>
              <div class="font-bold text-slate-800 text-xs">You haven't posted any requirements yet.</div>
              <p class="text-[11px] text-slate-400">Post your crop residue specifications to source directly from verified farmers.</p>
              <button onclick="openPostRequirementModal()" class="mt-1 px-4 py-2 bg-harvest-600 text-white font-bold rounded-xl text-xs shadow-xs">+ Post Requirement</button>
            </div>"""
    html = html.replace(old_br_empty, new_br_empty)

    # 8. Update empty state text for Buyer My Orders
    old_bo_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📦</span>
              <div class="font-bold text-slate-800 text-xs">No Orders Found</div>
              <p class="text-[11px] text-slate-400">Connect with suppliers and confirm allocation to track procurement orders.</p>
            </div>"""
    new_bo_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📦</span>
              <div class="font-bold text-slate-800 text-xs">No orders yet.</div>
              <p class="text-[11px] text-slate-400">Connect with suppliers and confirm allocation to track procurement orders.</p>
            </div>"""
    html = html.replace(old_bo_empty, new_bo_empty)

    # 9. Update empty state text for Aggregator Assigned Jobs
    old_aj_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📋</span>
              <div class="font-bold text-slate-800 text-xs">No Pending Assigned Jobs</div>
              <p class="text-[11px] text-slate-400">New collection jobs dispatched by Admin or Buyers will appear here for your review.</p>
            </div>"""
    new_aj_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">📋</span>
              <div class="font-bold text-slate-800 text-xs">No transport jobs assigned yet.</div>
              <p class="text-[11px] text-slate-400">New collection jobs dispatched by Admin or Buyers will appear here for your review.</p>
            </div>"""
    html = html.replace(old_aj_empty, new_aj_empty)

    # 10. Update empty state text for Aggregator Active Trips
    old_at_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">🚛</span>
              <div class="font-bold text-slate-800 text-xs">No Active Trips Found</div>
              <p class="text-[11px] text-slate-400">Accepted jobs ready for pickup or currently in transit will appear here.</p>
            </div>"""
    new_at_empty = """<div class="p-6 bg-white rounded-3xl border border-slate-200 text-center space-y-2 shadow-xs">
              <span class="text-3xl">🚛</span>
              <div class="font-bold text-slate-800 text-xs">No active trips right now.</div>
              <p class="text-[11px] text-slate-400">Accepted jobs ready for pickup or currently in transit will appear here.</p>
            </div>"""
    html = html.replace(old_at_empty, new_at_empty)

    # 11. Update empty state text for Marketplace Feed
    old_mp_empty = """container.innerHTML = `<div class="p-8 text-center text-xs text-slate-400">No crop residue listings found matching your search.</div>`;"""
    new_mp_empty = """container.innerHTML = `<div class="p-8 bg-white rounded-3xl border border-dashed border-slate-200 text-center space-y-2 text-xs text-slate-400"><span class="text-3xl block">🌾</span><div class="font-bold text-slate-700">No listings available yet.</div><p class="text-[11px]">Farmers can list their agricultural crop residue to appear in this live marketplace.</p></div>`;"""
    html = html.replace(old_mp_empty, new_mp_empty)

    # 12. Fix fallback in Admin render
    html = html.replace("|| defaultUsers[3]", "|| { name: 'System Administrator', username: 'admin', role: 'admin', email: 'admin@agriwaste.com', phone: '9876543213' }")

    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("✓ docs/index.html successfully updated to fresh state")

if __name__ == '__main__':
    reset_to_fresh()
