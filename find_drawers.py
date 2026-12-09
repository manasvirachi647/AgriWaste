with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'farmer-drawer|buyer-drawer|aggregator-drawer|drawer', text, re.IGNORECASE)]
print("Drawer matches:", matches)
for m in matches[:10]:
    print(m, repr(text[m-20:m+100]))
