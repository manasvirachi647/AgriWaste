with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="form-register"')
print(text[pos+2000:pos+6000])
