with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('Crop Residue Listed Successfully!')
if pos != -1:
    print(repr(text[pos-40:pos+200]))
    # Replace alert around pos
    start = text.rfind('alert(', 0, pos)
    end = text.find(';', pos)
    text = text[:start] + 'alert(`🎉 Crop Residue Listed Successfully!\\n\\nBuyers searching for ${mat} in Gujarat can now see your supply and send purchase offers.`);' + text[end+1:]
    with open('docs/index.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Fixed Crop Residue alert specifically!")
