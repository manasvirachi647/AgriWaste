with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="form-register"')
print("Found at:", pos)
print(text[pos:pos+3500])
