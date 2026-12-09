with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="form-register"')
end_pos = text.find('</form>', pos)
print(text[end_pos-800:end_pos+10])
