with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function openRequirementMatches')
print(text[pos:pos+2000])
