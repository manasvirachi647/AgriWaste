with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="reg-pincode-container"')
print("Found reg-pincode-container at:", pos)
if pos != -1:
    print(repr(text[pos-30:pos+300]))
