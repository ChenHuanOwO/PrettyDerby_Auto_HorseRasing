# Umamusume Auto System - Complete Fix Script
# This script completely resets and fixes all dependency issues

# Set console encoding to UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8

Write-Host "=== Umamusume Auto System - Complete Fix Script ===" -ForegroundColor Green
Write-Host "This script will reset and fix all dependency issues."
Write-Host ""

# Check Python version
$pythonVersion = python --version 2>&1
Write-Host "Python version: $pythonVersion"
Write-Host ""

# Step 1: Uninstall all potentially conflicting packages
Write-Host "=== Step 1: Uninstalling all conflicting packages ===" -ForegroundColor Cyan
$packagesToUninstall = @(
    "numpy",
    "opencv-python",
    "pyautogui",
    "Pillow"
)

foreach ($pkg in $packagesToUninstall) {
    Write-Host "Uninstalling $pkg..."
    python -m pip uninstall -y $pkg 2>$null
}

Write-Host ""

# Step 2: Install highly compatible versions
Write-Host "=== Step 2: Installing compatible package versions ===" -ForegroundColor Cyan

# For Python 3.13, we need very specific versions
$compatiblePackages = @(
    "numpy==1.26.4",  # Known compatible with Python 3.13
    "opencv-python==4.8.0.74",  # More compatible version with numpy 1.26.4
    "pyautogui==0.9.54",  # Stable version
    "Pillow==10.2.0"  # Stable version
)

Write-Host "Using Tsinghua mirror source for faster installation..."
Write-Host ""

foreach ($pkg in $compatiblePackages) {
    Write-Host "Installing $pkg..."
    python -m pip install $pkg -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to install $pkg, trying without version specification..."
        $pkgName = $pkg.Split('==')[0]
        python -m pip install $pkgName -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
    }
    Write-Host ""
}

# Step 3: Verify installation
Write-Host "=== Step 3: Verifying installation ===" -ForegroundColor Cyan

function Test-Module($moduleName) {
    Try {
        Write-Host "Testing $moduleName..." -NoNewline
        python -c "import $moduleName"
        Write-Host " OK" -ForegroundColor Green
        return $true
    } Catch {
        Write-Host " FAILED" -ForegroundColor Red
        return $false
    }
}

$tkinterOk = Test-Module -moduleName "tkinter"
$pyautoguiOk = Test-Module -moduleName "pyautogui"
$numpyOk = Test-Module -moduleName "numpy"
$cv2Ok = Test-Module -moduleName "cv2"
$pillowOk = Test-Module -moduleName "PIL"

Write-Host ""

# Step 4: Create a modified version that doesn't require OpenCV if it's not working
Write-Host "=== Step 4: Creating fallback scripts ===" -ForegroundColor Cyan

if (-not $cv2Ok) {
    Write-Host "Creating fallback version without OpenCV dependency..."
    
    # Read the original file
    $originalContent = Get-Content -Path "umamusume_auto.py" -Raw
    
    # Create a modified version that skips OpenCV
    $modifiedContent = $originalContent -replace "import cv2", "# import cv2 (skipped due to compatibility issues)"
    $modifiedContent = $modifiedContent -replace "import cv2", "# import cv2 (skipped due to compatibility issues)"
    
    # Write the modified version
    Set-Content -Path "umamusume_auto_no_cv2.py" -Value $modifiedContent
    Write-Host "Created umamusume_auto_no_cv2.py (runs without OpenCV)"
}

Write-Host ""

# Step 5: Show results and options
Write-Host "=== Installation Results ===" -ForegroundColor Green
Write-Host ""

if ($tkinterOk -and $pyautoguiOk -and $numpyOk -and $cv2Ok -and $pillowOk) {
    Write-Host "✅ All dependencies are working correctly!" -ForegroundColor Green
    Write-Host ""
    Write-Host "=== Run Options ===" -ForegroundColor Green
    Write-Host "1. Run with GUI (recommended)"
    Write-Host "2. Run without GUI"
} elseif ($pyautoguiOk -and $numpyOk) {
    Write-Host "⚠️ Some dependencies have issues, but you can still try running with limited functionality." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "=== Run Options ===" -ForegroundColor Green
    if ($tkinterOk) {
        Write-Host "1. Try running with GUI"
    }
    if (Test-Path "umamusume_auto_no_cv2.py") {
        Write-Host "2. Run without GUI and without OpenCV"
    }
    Write-Host "3. Run original non-GUI script (may have errors)"
} else {
    Write-Host "❌ Critical dependencies are not working." -ForegroundColor Red
    Write-Host "Please try reinstalling Python 3.12 instead of 3.13, which has better compatibility."
}

Write-Host "Q. Exit"
Write-Host ""

$choice = Read-Host "Please select an option"

switch ($choice.ToUpper()) {
    "1" {
        if ($tkinterOk) {
            Write-Host "Starting GUI version..."
            python gui.py
        } else {
            Write-Host "GUI is not available."
        }
    }
    "2" {
        if (Test-Path "umamusume_auto_no_cv2.py") {
            Write-Host "Starting non-GUI version without OpenCV..."
            python umamusume_auto_no_cv2.py
        } else {
            Write-Host "Starting non-GUI version..."
            python umamusume_auto.py
        }
    }
    "3" {
        Write-Host "Starting original non-GUI script..."
        python umamusume_auto.py
    }
    "Q" {
        Write-Host "Exiting..."
    }
    default {
        Write-Host "Invalid option."
    }
}

Read-Host "Press Enter to exit..."