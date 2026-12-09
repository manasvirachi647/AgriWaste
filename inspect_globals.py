with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('let isBackendLive = false;')
print(text[pos:pos+500])
