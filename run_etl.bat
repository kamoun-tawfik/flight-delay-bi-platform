@echo off
echo ========================================
echo US Flight Delay BI - ETL Scheduled Run
echo ========================================
echo Start Time: %date% %time%
echo.

cd /d D:\flight_bi_project

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo.
echo [1/3] Loading RAW data...
python scripts\load_raw_data.py
if %errorlevel% neq 0 (
    echo ERROR: RAW data load failed!
    goto :error
)

echo.
echo [2/3] Transforming to STAGE...
python scripts\transform_to_stage.py
if %errorlevel% neq 0 (
    echo ERROR: STAGE transformation failed!
    goto :error
)

echo.
echo [3/3] Loading DWH...
python scripts\load_dwh.py
if %errorlevel% neq 0 (
    echo ERROR: DWH load failed!
    goto :error
)

echo.
echo ========================================
echo ETL COMPLETED SUCCESSFULLY!
echo End Time: %date% %time%
echo ========================================

goto :end

:error
echo.
echo ========================================
echo ETL FAILED at %date% %time%
echo ========================================
exit /b 1

:end
exit /b 0