@echo off
rem Kurulum ve calistirma tek adim: paketleri kurar, sunucuyu acar, ekrani tarayicida gosterir.
cd /d "%~dp0.."
where uv >nul 2>nul || (echo uv bulunamadi. Kurulum: winget install astral-sh.uv & pause & exit /b 1)
start "" /min cmd /c "timeout /t 12 /nobreak >nul & start http://127.0.0.1:8788/sor"
uv run --no-project --python 3.12 --with-requirements rag/requirements.txt python -m uvicorn dev_server:app --port 8788
