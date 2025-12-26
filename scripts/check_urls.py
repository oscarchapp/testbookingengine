from django.test import Client
c = Client()
for p in ['/dashboard-debug/','/dashboard_debug/','/dashboard_debug','/dashboard/']:
    r = c.get(p)
    print(p, r.status_code)
    if r.status_code != 200:
        try:
            print('content:', r.content[:200])
        except Exception:
            pass
