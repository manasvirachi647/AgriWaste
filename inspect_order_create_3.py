with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('const orderItems = buyerAllocation.contributions.map')
print(text[pos:pos+1500])
