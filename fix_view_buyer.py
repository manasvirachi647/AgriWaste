with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('document.getElementById("view-buyer`);', 'document.getElementById("view-buyer");')

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed view-buyer quote.")
