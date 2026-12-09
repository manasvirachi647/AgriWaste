with open('docs/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'Express Interest|handleExpressInterest|handleBuyerSendOffer|handleSendOffer', text, re.IGNORECASE)]
print('Matches:', matches)
for m in matches:
    print(text[m-50:m+250])
    print('---')
