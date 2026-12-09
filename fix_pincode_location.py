with open('docs/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

pin_block = '''          <div id="reg-pincode-container">
            <label class="block text-xs font-bold text-slate-700 mb-1">PIN Code (6 digits) *</label>
            <input type="text" id="reg-pincode" maxlength="6" inputmode="numeric" placeholder="e.g. 382110" class="w-full px-3 py-2 text-xs border border-slate-300 rounded-xl bg-white font-semibold text-slate-900" />
          </div>\n\n'''

target = '<button type="submit" class="w-full py-3 bg-agri-700'
if target in html:
    html = html.replace(target, pin_block + '          ' + target, 1)
    print("Inserted reg-pincode-container right before register submit button at the end of the form!")
else:
    print("Target submit button not found!")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
