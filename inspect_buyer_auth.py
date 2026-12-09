with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('else if (currentUser.role === \'buyer\') {')
print(text[pos:pos+1500])
