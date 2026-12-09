with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('div>\n\n\n  <!-- MODAL')
print("Found stray div> at:", pos)
print(repr(text[pos-40:pos+40]))
