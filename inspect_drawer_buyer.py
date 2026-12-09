with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="farmer-drawer"')
print(text[pos+2500:pos+6000])
