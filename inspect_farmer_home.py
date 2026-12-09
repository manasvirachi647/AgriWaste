with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function renderFarmerHomeKPIs')
print(text[pos:pos+2500])
