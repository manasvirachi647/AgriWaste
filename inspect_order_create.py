with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('window.handleConfirmMultiFarmerOrder')
print(text[pos-1500:pos+200])
