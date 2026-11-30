# ==============================================================================
# VRE-BIO PEMA Runtime Launcher & Verifier
# ==============================================================================
$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$toolSourceDir = Split-Path -Parent $scriptDir

$imageName = "vre-bio-pema-runtime:latest"
$containerName = "VRE-BIO-pema-runtime-container"
$volumeName = "VRE-BIO-pema-runtime-data"

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "   VRE-BIO PEMA Runtime Environment                             " -ForegroundColor Cyan
Write-Host "   Location: tools/pema/runtime                             " -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan

# 1. Build image if not present
$imageExists = docker images -q $imageName
if (-not $imageExists) {
    Write-Host "[Docker] Building image $imageName..." -ForegroundColor Yellow
    docker build -t $imageName $scriptDir
} else {
    Write-Host "[Docker] Image $imageName already built." -ForegroundColor Green
}

# 2. Ensure Volume exists
$volCheck = docker volume ls -q -f "name=$volumeName"
if (-not $volCheck) {
    Write-Host "[Docker] Creating persistent volume: $volumeName..." -ForegroundColor Yellow
    docker volume create $volumeName | Out-Null
}

# 3. Clean any existing container if present
$existingContainer = docker ps -a -q -f "name=^/${containerName}$"
if ($existingContainer) {
    docker rm -f $containerName | Out-Null
}

# 4. Run verification
Write-Host "[Docker] Launching $containerName with mounted tool source..." -ForegroundColor Green
if (Test-Path $toolSourceDir) {
    docker run --rm `
        --name $containerName `
        -v "${toolSourceDir}:/workspace/tool:ro" `
        -v "${volumeName}:/workspace/outputs" `
        $imageName `
        python3 /workspace/verify_runtime.py
} else {
    docker run --rm `
        --name $containerName `
        -v "${volumeName}:/workspace/outputs" `
        $imageName `
        python3 /workspace/verify_runtime.py
}

Write-Host "`n[VRE-BIO] PEMA Runtime Environment verified successfully!" -ForegroundColor Green
