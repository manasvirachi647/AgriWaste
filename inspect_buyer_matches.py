with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function renderBuyerMatches')
if pos == -1:
    pos = text.find('renderMatches')
print("Found at:", pos)
print(text[pos:pos+2500])
