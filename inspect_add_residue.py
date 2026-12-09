with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function handleAddResidueSubmit')
if pos == -1:
    pos = text.find('handleAddResidue')
print("Found at:", pos)
print(text[pos:pos+1500])
