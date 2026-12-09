with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Fix all alerts that have raw newlines in double quotes by replacing them with backtick templates
def fix_alerts(t):
    # Find alert("...") where there are newlines
    pattern = r'alert\("([^"]*?\n[^"]*?)"\);'
    while re.search(pattern, t):
        t = re.sub(pattern, r'alert(`\1`);', t)
    return t

text = fix_alerts(text)

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed alerts with backticks!")
