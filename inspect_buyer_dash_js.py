with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('async function renderBuyerDashboard')
if pos == -1:
    pos = text.find('function renderBuyerDashboard')
print("Found renderBuyerDashboard at:", pos)
print(text[pos:pos+2000])
