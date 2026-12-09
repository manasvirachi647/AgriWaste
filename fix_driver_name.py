with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    'stepDesc = `Driver Vikram Singh is transporting the batch to ${o.delivery_address || \'the plant\'}.`;',
    'stepDesc = `Driver ${o.driver_name || o.transporter_name || "Assigned Driver"} is transporting the batch to ${o.delivery_address || "the plant"}.`;'
)

text = text.replace(
    'driver_name: "Vikram Singh",',
    'driver_name: "Transporter Driver",'
)

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Replaced hardcoded Vikram Singh references.")
