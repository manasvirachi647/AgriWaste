with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="bnav-')
print("Found bnav- at:", pos)
print(text[pos-100:pos+1500])
