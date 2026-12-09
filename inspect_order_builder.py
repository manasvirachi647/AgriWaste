with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function handlePlaceMultiFarmerOrder')
if pos == -1:
    pos = text.find('handlePlaceOrder')
if pos == -1:
    pos = text.find('modal-order-builder')
print(text[pos:pos+2500])
