with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('Crop Residue Listed Successfully!')
print("Found at:", pos)
if pos != -1:
    print(repr(text[pos-40:pos+200]))
