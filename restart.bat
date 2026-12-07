@echo off
del /f shop.db
python -m uvicorn app.main:app --reload --port 8000