with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="farmer-hamburger-btn"')
print(text[pos-50:pos+300])
