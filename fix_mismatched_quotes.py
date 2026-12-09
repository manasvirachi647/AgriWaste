with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = list(re.finditer(r'("[^"\n]*?`|`[^`\n]*?")', text))
print("Mismatched quote count:", len(matches))
for m in matches:
    print(repr(m.group(0)))
    # If starts with " and ends with `, replace ` with "
    val = m.group(0)
    if val.startswith('"') and val.endswith('`'):
        text = text[:m.start()] + val[:-1] + '"' + text[m.end():]
    elif val.startswith('`') and val.endswith('"'):
        text = text[:m.start()] + val[:-1] + '`' + text[m.end():]

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Cleaned mismatched quotes.")
