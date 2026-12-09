with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_login = text.find('async function handleManualLogin(')
pos_reg = text.find('async function handleManualRegister(')
pos_logout = text.find('function handleLogout(')

print("--- handleManualLogin ---")
print(text[pos_login:pos_reg])

print("\n--- handleManualRegister ---")
print(text[pos_reg:pos_logout])
