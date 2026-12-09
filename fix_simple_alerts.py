with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

fixes = [
    ('alert(`Failed to update listing: " + err.message);', 'alert("Failed to update listing: " + err.message);'),
    ('alert(`Failed to submit issue: " + err.message);', 'alert("Failed to submit issue: " + err.message);'),
    ('alert(`Error updating user status: " + err.message);', 'alert("Error updating user status: " + err.message);'),
    ('alert(`Error moderating listing: " + err.message);', 'alert("Error moderating listing: " + err.message);'),
    ('alert(`Error moderating requirement: " + err.message);', 'alert("Error moderating requirement: " + err.message);'),
    ('alert(`Error assigning aggregator: " + err.message);', 'alert("Error assigning aggregator: " + err.message);'),
    ('alert(`Error updating dispute: " + err.message);', 'alert("Error updating dispute: " + err.message);'),
    ('alert(`Error saving profile: " + err.message);', 'alert("Error saving profile: " + err.message);'),
]

for old, new in fixes:
    text = text.replace(old, new)

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Reverted unmatched quotes.")
