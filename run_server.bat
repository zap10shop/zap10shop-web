@echo off
cd /d "C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project"
taskkill /F /IM python.exe /T 2>nul
timeout /T 2 /NOBREAK >nul 2>&1
start "Zap10Shop Server" python -m uvicorn zap10shop.api.app:app --host 127.0.0.1 --port 8005
echo Server starting...
timeout /T 5 /NOBREAK >nul 2>&1
echo Done! Open http://localhost:8005 in your browser
