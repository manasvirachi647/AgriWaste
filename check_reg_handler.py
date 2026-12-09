with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('async function handleManualRegister')
if pos == -1:
    pos = text.find('function handleManualRegister')
print("handleManualRegister at:", pos)
print(text[pos:pos+1500])
