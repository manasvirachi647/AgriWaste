with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 427093
print(text[pos:pos+2000])
