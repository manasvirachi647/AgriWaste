with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'(?:^|[\r\n\s>])div>', text)]
print("Stray div> matches:", matches)
