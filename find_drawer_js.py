with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('window.toggleFarmerDrawer')
if pos == -1:
    pos = text.find('function toggleFarmerDrawer')
if pos == -1:
    pos = text.find('toggleFarmerDrawer =')
print("Found at:", pos)
print(text[pos:pos+1500])
