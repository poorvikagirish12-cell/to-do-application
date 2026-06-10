$ErrorActionPreference = "Stop"

Write-Host "Installing PyInstaller..."
.\.venv\Scripts\python -m pip install pyinstaller

Write-Host "Building backend executable..."
.\.venv\Scripts\pyinstaller --onefile `
  --name taskflow-backend-x86_64-pc-windows-msvc `
  --paths . `
  --hidden-import uvicorn `
  --hidden-import uvicorn.logging `
  --hidden-import uvicorn.loops `
  --hidden-import uvicorn.loops.auto `
  --hidden-import uvicorn.protocols `
  --hidden-import uvicorn.protocols.http `
  --hidden-import uvicorn.protocols.http.auto `
  --hidden-import uvicorn.protocols.websockets `
  --hidden-import uvicorn.protocols.websockets.auto `
  --hidden-import uvicorn.lifespan `
  --hidden-import uvicorn.lifespan.on `
  --hidden-import apscheduler.triggers.interval `
  --hidden-import apscheduler.triggers.cron `
  --hidden-import apscheduler.triggers.date `
  --hidden-import apscheduler.executors.pool `
  --hidden-import apscheduler.jobstores.memory `
  backend\main.py

Write-Host "Copying executable to Tauri bin directory..."
$TargetDir = "frontend\src-tauri\bin"
If (!(Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Force -Path $TargetDir
}
Copy-Item "dist\taskflow-backend-x86_64-pc-windows-msvc.exe" -Destination "$TargetDir\taskflow-backend-x86_64-pc-windows-msvc.exe" -Force

Write-Host "Build complete!"
