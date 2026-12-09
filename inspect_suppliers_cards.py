with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('async function renderBuyerSuppliers()')
print(text[pos+1000:pos+3500])
