import urllib.request, time

time.sleep(15)
req = urllib.request.Request('https://manasvirachi647.github.io/AgriWaste/?v=15', headers={'Cache-Control': 'no-cache', 'Pragma': 'no-cache'})
with urllib.request.urlopen(req) as resp:
    print('Status:', resp.status)
    print('Last-Modified:', resp.headers.get('Last-Modified'))
    body = resp.read().decode('utf-8')
    print('Has agriwaste_fresh_launch_v15:', 'agriwaste_fresh_launch_v15' in body)
    print('Has showCustomToast:', 'function showCustomToast' in body)
    print('Has app-toast-container:', 'id="app-toast-container"' in body)
