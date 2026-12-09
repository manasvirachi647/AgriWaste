with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function renderBuyerRequirements')
print(text[pos+2000:pos+5000])
