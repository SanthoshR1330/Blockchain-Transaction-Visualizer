@echo off
echo ========================================
echo Spark Data Processor
echo ========================================
echo.

REM Check if CSV file is provided
if "%~1"=="" (
    echo Using default dataset: ssf_dataset.csv
    C:\Python312\python.exe spark_processor.py ssf_dataset.csv
) else (
    echo Using dataset: %~1
    C:\Python312\python.exe spark_processor.py "%~1"
)

pause
