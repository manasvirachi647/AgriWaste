with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Remove stray "async \n"
html = html.replace('// 1. HOME SCREEN & KPIs (FEATURE 1)\n    async \n', '// 1. HOME SCREEN & KPIs (FEATURE 1)\n')

# 2. Extract Toast and Notification code and move it to the top of the script
toast_func_start = html.find('// ===================================================\n    // ATTRACTIVE COLORFUL TOAST NOTIFICATION SYSTEM')
toast_func_end = html.find('window.updateNotificationDots = updateNotificationDots;\n', toast_func_start)
if toast_func_start != -1 and toast_func_end != -1:
    toast_block = html[toast_func_start:toast_func_end + len('window.updateNotificationDots = updateNotificationDots;\n')]
    # Remove from middle
    html = html[:toast_func_start] + html[toast_func_end + len('window.updateNotificationDots = updateNotificationDots;\n'):]
    
    # Place right after global variables at top
    target_pos = html.find('let activeMarketCategory = \'all\';')
    if target_pos != -1:
        insert_idx = target_pos + len('let activeMarketCategory = \'all\';\n')
        globals_top = '''
    let currentFarmerSubTab = 'home';
    let currentBuyerTab = 'home';
    let currentAggregatorTab = 'home';
''' + toast_block + '\n'
        html = html[:insert_idx] + globals_top + html[insert_idx:]
        print("Moved Toast and Notification system and tab state to top of script")
    else:
        print("Could not find activeMarketCategory")
else:
    print("Could not find toast block")

# 3. Change lower declarations of let currentBuyerTab to avoid duplication
html = html.replace("let currentBuyerTab = 'home';", "currentBuyerTab = 'home';")
html = html.replace("let currentFarmerSubTab = 'home';", "currentFarmerSubTab = 'home';")
html = html.replace("let currentAggregatorTab = 'home';", "currentAggregatorTab = 'home';")

# 4. Bump storage key to v16
import re
html = re.sub(r'const FRESH_STORAGE_KEY = "[^"]+";', 'const FRESH_STORAGE_KEY = "agriwaste_fresh_launch_v16";', html)
html = html.replace('agriwaste_store_v15', 'agriwaste_store_v16')

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Saved fixes to docs/index.html")
