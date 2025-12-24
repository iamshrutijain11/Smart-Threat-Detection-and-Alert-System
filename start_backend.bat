@echo off
echo Starting Smart Threat Detection Backend...
echo.

echo Activating Python environment and starting FastAPI server...
cd backend

echo Installing/updating dependencies...
pip install -r requirements.txt

echo.
echo Starting FastAPI server...
echo The backend API will be available at: http://localhost:8000
echo API documentation at: http://localhost:8000/docs
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause