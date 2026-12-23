# Create-DesktopShortcut.ps1
# Creates a Windows desktop shortcut for Weather Intelligence.
# Run this script from the project folder or by double-clicking it in PowerShell.

$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$MainFile = Join-Path $ProjectDir "main.py"
$IconFile = Join-Path $ProjectDir "assets\weather-symbol.ico"
$ShortcutName = "Weather Intelligence.lnk"
$DesktopDir = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $DesktopDir $ShortcutName

if (-not (Test-Path $MainFile)) {
    throw "main.py was not found. Keep this script in the Weather-Intelligence project root."
}

# Prefer the project's virtual environment so the app uses its own dependencies.
$VenvPythonW = Join-Path $ProjectDir ".venv\Scripts\pythonw.exe"
$VenvPython  = Join-Path $ProjectDir ".venv\Scripts\python.exe"

$PythonW = $null
$Arguments = ""

if (Test-Path $VenvPythonW) {
    $PythonW = $VenvPythonW
    $Arguments = "`"$MainFile`""
}
else {
    # Otherwise, use an installed windowed Python interpreter.
    $PythonWCommand = Get-Command "pythonw.exe" -ErrorAction SilentlyContinue
    $PyWCommand = Get-Command "pyw.exe" -ErrorAction SilentlyContinue

    if ($PythonWCommand) {
        $PythonW = $PythonWCommand.Source
        $Arguments = "`"$MainFile`""
    }
    elseif ($PyWCommand) {
        $PythonW = $PyWCommand.Source
        $Arguments = "-3 `"$MainFile`""
    }
    else {
        $PythonCommand = Get-Command "python.exe" -ErrorAction SilentlyContinue
        if ($PythonCommand) {
            $PythonW = $PythonCommand.Source
            $Arguments = "`"$MainFile`""
            Write-Warning "pythonw.exe / pyw.exe was not found. The app may open with a console window."
        }
        else {
            throw "Python was not found. Install Python 3.10+ and enable it in PATH, or create .venv in this project first."
        }
    }
}

$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $PythonW
$Shortcut.Arguments = $Arguments
$Shortcut.WorkingDirectory = $ProjectDir
$Shortcut.Description = "Launch Weather Intelligence"
if (Test-Path $IconFile) {
    $Shortcut.IconLocation = $IconFile
}
$Shortcut.Save()

Write-Host ""
Write-Host "Desktop shortcut created successfully:" -ForegroundColor Green
Write-Host $ShortcutPath
Write-Host ""
Write-Host "The shortcut points to:"
Write-Host $PythonW
Write-Host "Project directory:"
Write-Host $ProjectDir
