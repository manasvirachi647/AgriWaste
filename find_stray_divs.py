with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'(?<!<)div>', text)]
print("Stray div> matches without <: ", matches)
for m in matches:
    print(m, repr(text[m-30:m+30]))
