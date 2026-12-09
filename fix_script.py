with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

target = '''alert("✅ Order Accepted!

Transport request has been dispatched to Aggregators. When the aggregator accepts the request, the trip begins and live vehicle tracking is shared with you and the buyer.");'''

replacement = '''alert(`✅ Order Accepted!\\n\\nTransport request has been dispatched to Aggregators. When the aggregator accepts the request, the trip begins and live vehicle tracking is shared with you and the buyer.`);'''

if target in text:
    text = text.replace(target, replacement)
    print("Found and replaced target!")
else:
    print("Target not found directly, looking for alert prefix...")
    idx = text.find('alert("✅ Order Accepted!')
    if idx != -1:
        end_idx = text.find(';', idx)
        print("Found at:", idx, "to", end_idx)
        print("Sub:", repr(text[idx:end_idx+1]))
        text = text[:idx] + replacement + text[end_idx+1:]
        print("Replaced by index!")

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)
