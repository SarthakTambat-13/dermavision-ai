@echo off
setlocal
title Dr.Derma AI - Backend Test Runner
cd /d "%~dp0"

echo ========================================================
echo Running Dr.Derma AI Backend Verification & Test Suite
echo ========================================================

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] .venv\Scripts\python.exe not found.
    pause
    exit /b 1
)

pushd backend
set "PYTHONPATH=."

echo [1/2] Running read-only database, MediaPipe & ML baseline checks...
"..\.venv\Scripts\python.exe" verify_read_only.py
if errorlevel 1 (
    popd
    echo [FAIL] verify_read_only.py failed!
    pause
    exit /b 1
)

echo.
echo [2/2] Running isolated end-to-end API & security test suite...
"..\.venv\Scripts\python.exe" test_suite.py
set "RC=%errorlevel%"
popd

if not "%RC%"=="0" (
    echo [FAIL] test_suite.py failed with exit code %RC%.
    pause
    exit /b %RC%
)

echo.
echo ========================================================
echo ALL BACKEND TESTS PASSED CLEANLY!
echo ========================================================
pause
