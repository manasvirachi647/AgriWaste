with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('// 1. HOME SCREEN & KPIs (FEATURE 1)\n    async \n')
print("Found at:", pos)
if pos != -1:
    print(repr(text[pos:pos+150]))
