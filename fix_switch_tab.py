with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

target = '''      } else {
        document.getElementById("form-login").classList.add("hidden");
        document.getElementById("form-register").classList.remove("hidden");
        document.getElementById("btn-tab-register").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-login").classList.remove("tab-active", "border-b-2");
        updateRegistrationLocations();
        toggleRoleProfileInputs();
      }'''

replacement = '''      } else {
        document.getElementById("form-login").classList.add("hidden");
        document.getElementById("form-register").classList.remove("hidden");
        document.getElementById("btn-tab-register").classList.add("tab-active", "border-b-2");
        document.getElementById("btn-tab-login").classList.remove("tab-active", "border-b-2");
        
        // Guarantee clean empty inputs when user opens Create Account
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
        updateRegistrationLocations();
        toggleRoleProfileInputs();
      }'''

if target in text:
    text = text.replace(target, replacement)
    print("Replaced switchAuthTab successfully!")
else:
    print("target in switchAuthTab not found!")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)
