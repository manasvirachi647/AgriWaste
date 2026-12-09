with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('<!-- MODAL 2:')
print("Found at:", pos)
print(repr(text[pos-50:pos+30]))
