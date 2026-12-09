with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('id="form-login"')
end_pos = text.find('</form>', pos)
print("form-login content:")
print(text[pos:end_pos+10])
