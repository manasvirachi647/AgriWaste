with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'switchBuyerTab', text))
print("switchBuyerTab count:", len(matches))
for m in matches[:6]:
    print(m.start(), repr(text[m.start()-40:m.start()+80]))
