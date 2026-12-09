import re

with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Bump storage key to fresh version to wipe out any cached demo state
html = re.sub(r'const FRESH_STORAGE_KEY = ".*?";', 'const FRESH_STORAGE_KEY = "agriwaste_fresh_launch_v10";', html)
html = html.replace('agriwaste_store_v7', 'agriwaste_store_v10')
html = html.replace('agriwaste_store_v8', 'agriwaste_store_v10')

# 2. Make startup ALWAYS open view-auth with clean inputs and never auto-login to Ramesh or any account
old_check_session = '''    async function checkExistingSession() {
      if (authToken) {
        try {
          const me = await apiRequest('/auth/me');
          if (me && me.id) {
            currentUser = {
              id: me.id,
              name: me.full_name,
              username: me.username,
              email: me.email,
              phone: me.phone_number || "",
              role: me.role,
              location: me.district ? `${me.district}, Gujarat` : "Gujarat"
            };
            isBackendLive = true;
            renderAuthenticatedState();
            return;
          }
        } catch(e) {
          authToken = null;
          localStorage.removeItem("agriwaste_jwt_token");
        }
      }

      const savedUser = localStorage.getItem("agriwaste_current_user");
      if (savedUser && !authToken) {
        try {
          currentUser = JSON.parse(savedUser);
          renderAuthenticatedState();
          return;
        } catch(e){}
      }
    }'''

new_check_session = '''    async function checkExistingSession() {
      // ALWAYS open Login / Sign Up screen fresh on link open or page load
      currentUser = null;
      authToken = null;
      localStorage.removeItem("agriwaste_current_user");
      localStorage.removeItem("agriwaste_jwt_token");
      hideAllViews();
      const vAuth = document.getElementById("view-auth");
      if (vAuth) vAuth.classList.remove("hidden");
      const topBar = document.getElementById("top-bar");
      if (topBar) topBar.classList.add("hidden");
      const botNav = document.getElementById("bottom-nav");
      if (botNav) botNav.classList.add("hidden");
      switchAuthTab('login');
      updateRegistrationLocations();
      toggleRoleProfileInputs();
    }'''

if old_check_session in html:
    html = html.replace(old_check_session, new_check_session)
    print("Replaced checkExistingSession to always open auth view")
else:
    print("WARNING: old_check_session not found directly, checking regex")
    html = re.sub(r'async function checkExistingSession\(\)\s*\{[\s\S]*?renderAuthenticatedState\(\);\s*return;\s*\}\s*catch\(e\)\{\}\s*\}\s*\}', new_check_session, html, count=1)
    print("Replaced checkExistingSession with regex")

# 3. Clean up any static placeholder mentions of Ramesh Patel or ramesh@kisan.in
html = html.replace('ramesh@example.com', 'user@example.com')
html = html.replace('ramesh@kisan.in', '—')
html = html.replace("currentUser.name || 'Ramesh Patel'", "currentUser.name || 'Farmer'")
html = html.replace('currentUser.name || "Ramesh Patel"', 'currentUser.name || "Farmer"')
html = html.replace('currentUser.email || "ramesh@kisan.in"', 'currentUser.email || "—"')
html = html.replace("${iss.reporter || 'Ramesh Patel'}", "${iss.reporter || 'Farmer'}")
html = html.replace("Farmer: <b>${l.farmer_name || 'Ramesh Patel'}</b>", "Farmer: <b>${l.farmer_name || 'Verified Farmer'}</b>")
html = html.replace("Farmer: ${j.farmer_name || 'Ramesh Patel'}", "Farmer: ${j.farmer_name || 'Verified Farmer'}")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated docs/index.html step 1")
