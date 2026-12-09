with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'matches|matched', text, re.IGNORECASE)]
print('Match count:', len(matches))
for m in matches[:15]:
    snippet = text[m-30:m+70].replace('\n', ' ')
    if 'function' in snippet or 'render' in snippet or 'container' in snippet:
        print(m, snippet)
