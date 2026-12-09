with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Remove reg-pincode-container from wherever it is
import re
html = re.sub(r'\s*<div id="reg-pincode-container">[\s\S]*?</div>\s*', '\n', html)

# 2. Insert reg-pincode-container specifically inside form-register, right before its submit button
reg_form_pos = html.find('id="form-register"')
if reg_form_pos != -1:
    reg_form_end = html.find('</form>', reg_form_pos)
    btn_pos = html.rfind('<button type="submit"', reg_form_pos, reg_form_end)
    pin_block = '''
          <div id="reg-pincode-container">
            <label class="block text-xs font-bold text-slate-700 mb-1">PIN Code (6 digits) *</label>
            <input type="text" id="reg-pincode" maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white font-semibold text-slate-900" />
          </div>\n\n          '''
    html = html[:btn_pos] + pin_block + html[btn_pos:]
    print("Placed reg-pincode-container right before submit button inside form-register!")
else:
    print("Could not find form-register!")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
