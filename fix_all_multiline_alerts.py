with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Replace literal newlines inside double-quoted alert strings
def replace_alert(match):
    content = match.group(1)
    # convert " + var + " into ${var}
    # replace double quotes with backticks
    return f'alert(`{content}`);'

# Let's search all alerts in text
pos = 0
fixed = []
while True:
    start = text.find('alert("', pos)
    if start == -1:
        break
    end = text.find('");', start)
    if end == -1:
        pos = start + 7
        continue
    sub = text[start+7:end]
    if '\n' in sub:
        print("Found multiline double-quoted alert:", repr(sub[:50]))
        # Replace
        new_sub = 'alert(`' + sub.replace('"\n\n"', '\\n\\n') + '`);'
        text = text[:start] + new_sub + text[end+3:]
        pos = start + len(new_sub)
    else:
        pos = end + 3

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Finished alert replacement.")
