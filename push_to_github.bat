@echo off
title AgriShield AI - Push to GitHub
echo ======================================================================
echo  AgriShield AI: Upload Project to GitHub
echo ======================================================================
echo.

set "GIT_BIN=tools\git\cmd\git.exe"
if not exist "%GIT_BIN%" (
    set "GIT_BIN=git"
)

echo Checking Git repository status...
"%GIT_BIN%" status
echo.

echo ----------------------------------------------------------------------
echo Please enter your GitHub Repository URL.
echo Example: https://github.com/YourUsername/plant-disease-identification.git
echo ----------------------------------------------------------------------
set /p REPO_URL="Enter GitHub Repo URL: "

if "%REPO_URL%"=="" (
    echo [ERROR] No URL provided. Aborting upload.
    pause
    exit /b 1
)

echo.
echo Setting remote origin to: %REPO_URL%
"%GIT_BIN%" remote remove origin 2>nul
"%GIT_BIN%" remote add origin %REPO_URL%

echo Renaming branch to main...
"%GIT_BIN%" branch -M main

echo Pushing all files, models, and code to GitHub...
"%GIT_BIN%" push -u origin main

echo.
if %ERRORLEVEL% EQU 0 (
    echo ======================================================================
    echo  SUCCESS! Your project has been uploaded to GitHub.
    echo ======================================================================
) else (
    echo ======================================================================
    echo  NOTE: If prompted, please enter your GitHub Personal Access Token (PAT)
    echo  or authenticate via Git Credential Manager.
    echo ======================================================================
)

pause
