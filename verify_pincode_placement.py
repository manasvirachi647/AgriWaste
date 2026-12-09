with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="reg-pincode-container"')
print("reg-pincode-container at:", pos)
print(text[pos-200:pos+400])
