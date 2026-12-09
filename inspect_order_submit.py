with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function handleConfirmPlaceOrder')
if pos == -1:
    pos = text.find('handlePlaceOrder')
if pos == -1:
    pos = text.find('ob-submit')
if pos == -1:
    pos = text.find('store.orders.unshift')
    if pos == -1:
        pos = text.find('store.orders.push')
print("Found at:", pos)
print(text[pos-100:pos+1500])
