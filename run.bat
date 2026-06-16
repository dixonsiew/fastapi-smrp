@echo off
call venv\Scripts\activate.bat
python -m uvicorn fastapi_app.main:app --host 0.0.0.0 --port 8100 --reload
