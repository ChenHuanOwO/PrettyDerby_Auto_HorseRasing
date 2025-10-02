# Umamusume Auto System - Installation and Run Script
# This script uses PowerShell to avoid batch file encoding issues

# Set console encoding to UTF-8 to avoid display issues
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8

Write-Host "=== Umamusume Auto System - Installation and Run Script ===" -ForegroundColor Green
Write-Host ""

# Check PowerShell version
$psVersion = $PSVersionTable.PSVersion.Major
if ($psVersion -lt 5) {
    Write-Host "Warning: Your PowerShell version is old ($psVersion), there may be compatibility issues." -ForegroundColor Yellow
    Write-Host "It is recommended to upgrade to PowerShell 5.0 or higher."
    Write-Host ""
}

# Check if Python is available
Write-Host "Checking Python environment..."
Try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Found Python: $pythonVersion"
} Catch {
    Write-Host "❌ Python environment not found!" -ForegroundColor Red
    Write-Host "Please make sure Python is installed correctly and added to system PATH."
    Read-Host "Press Enter to exit..."
    exit 1
}

Write-Host ""

# Check if pip is available
Try {
    $pipVersion = pip --version 2>&1
    Write-Host "✅ Found pip: $pipVersion"
} Catch {
    Write-Host "❌ pip not found!" -ForegroundColor Red
    Write-Host "Please try running 'python -m ensurepip --upgrade' to install pip."
    Read-Host "Press Enter to exit..."
    exit 1
}

Write-Host ""

# Install dependencies
Write-Host "Installing required dependencies..." -ForegroundColor Cyan
Write-Host "(Using Tsinghua mirror source, timeout set to 120 seconds)"

# First uninstall conflicting packages
Write-Host "Uninstalling potentially conflicting packages..."
python -m pip uninstall -y numpy opencv-python

# Then install compatible versions
Write-Host "Installing compatible versions..."
$dependencies = @(
    "numpy==1.26.4",  # Specific compatible numpy version
    "opencv-python==4.9.0.80",  # Compatible OpenCV version
    "pyautogui",
    "Pillow"
)

$success = $true
foreach ($dep in $dependencies) {
    Try {
        Write-Host "Installing: $dep"
        python -m pip install $dep -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120
    } Catch {
        Write-Host "❌ Failed to install $dep!" -ForegroundColor Red
        $success = $false
        break
    }
}

if (-not $success) {
    Write-Host ""
    Write-Host "Error occurred during installation, please check network connection or try running PowerShell as administrator."
    Read-Host "Press Enter to exit..."
    exit 1
}

Write-Host ""

# Verify installation results
Write-Host "Verifying dependencies installation..." -ForegroundColor Cyan

$testResults = @{}
$testModules = @(
    @{Name="tkinter"; ImportName="tkinter"},
    @{Name="pyautogui"; ImportName="pyautogui"},
    @{Name="opencv-python"; ImportName="cv2"},
    @{Name="numpy"; ImportName="numpy"},
    @{Name="Pillow"; ImportName="PIL"}
)

foreach ($mod in $testModules) {
    Try {
        Write-Host "Testing $($mod.Name)..." -NoNewline
        python -c "import $($mod.ImportName)"
        $testResults[$mod.Name] = $true
        Write-Host " OK"
    } Catch {
        $testResults[$mod.Name] = $false
        Write-Host " FAILED"
        Write-Host "Error: $_" -ForegroundColor Red
    }
}

Write-Host ""

# Check project files
Write-Host "Checking project files..." -ForegroundColor Cyan
$projectFiles = @(
    "umamusume_auto.py",
    "advanced_gui.py",
    "gui.py"
)

$filesFound = $true
foreach ($file in $projectFiles) {
    if (Test-Path $file) {
        Write-Host "✅ Found file: $file"
    } else {
        Write-Host "❌ File not found: $file" -ForegroundColor Red
        $filesFound = $false
    }
}

Write-Host ""

# Display run options
Write-Host "=== Run Options ===" -ForegroundColor Green
Write-Host ""

if ($testResults["tkinter"] -and $filesFound) {
    Write-Host "1. Start GUI version (Recommended)"
}
Write-Host "2. Start non-GUI version"
Write-Host "Q. Exit"

$choice = Read-Host "Please select an option (1/2/Q)"

switch ($choice.ToUpper()) {
    "1" {
        if ($testResults["tkinter"] -and $filesFound) {
            Write-Host "Starting GUI version..."
            python advanced_gui.py
        } else {
            Write-Host "❌ Cannot start GUI version, tkinter not installed or project files incomplete." -ForegroundColor Red
            Read-Host "Press Enter to exit..."
        }
    }
    "2" {
        if ($filesFound) {
            Write-Host "Starting non-GUI version..."
            python umamusume_auto.py
        } else {
            Write-Host "❌ Cannot start non-GUI version, project files incomplete." -ForegroundColor Red
            Read-Host "Press Enter to exit..."
        }
    }
    "Q" {
        Write-Host "Exiting script."
    }
    default {
        Write-Host "Invalid option."
        Read-Host "Press Enter to exit..."
    }
}