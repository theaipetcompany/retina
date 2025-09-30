@echo off
echo Running YOLO Demo Test Suite...
echo.

REM Activate virtual environment
call ..\venv\Scripts\activate.bat

REM Run tests with verbose output
pytest -v test_emotion_system.py

REM Run tests with coverage report
echo.
echo Generating coverage report...
pytest --cov=..\src\emotion_system test_emotion_system.py

echo.
echo Test execution complete.
pause
