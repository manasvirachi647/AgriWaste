import urllib.request, time

for attempt in range(8):
    time.sleep(10)
    try:
        req = urllib.request.Request('https://manasvirachi647.github.io/AgriWaste/?v=16', headers={'Cache-Control': 'no-cache', 'Pragma': 'no-cache'})
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            is_deployed = 'agriwaste_fresh_launch_v16' in body
            print(f'Attempt {attempt+1}: Status {resp.status}, Deployed: {is_deployed}')
            if is_deployed:
                print('Deployment confirmed!')
                break
    except Exception as e:
        print('Error:', e)
