import os, time, sys
os.chdir(r'C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project')

import subprocess

# Kill existing
subprocess.run('taskkill /F /IM python.exe /T', shell=True, creationflags=0x08000000, capture_output=True)
time.sleep(2)

# Start server detached
proc = subprocess.Popen(
    [sys.executable, '-m', 'uvicorn', 'zap10shop.api.app:app', '--host', '127.0.0.1', '--port', '8005'],
    creationflags=0x00000008  # CREATE_NO_WINDOW
)
print('Started PID:', proc.pid)

# Wait for it
for i in range(15):
    time.sleep(2)
    try:
        import urllib.request
        r = urllib.request.urlopen('http://127.0.0.1:8005/', timeout=5)
        print(f'SERVER READY after {(i+1)*2}s - Status: {r.status}')
        sys.exit(0)
    except Exception:
        pass

print('Server did not respond in 30s')
