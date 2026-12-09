with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="buyer-sub-home"')
print("Found buyer-sub-home at:", pos)
print(text[pos:pos+1500])
