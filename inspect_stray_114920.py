with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = 114920
print(repr(text[pos-60:pos+60]))
