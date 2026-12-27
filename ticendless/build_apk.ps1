$ErrorActionPreference = "Stop"

$ProjectDir = $PSScriptRoot
$MainDir = Join-Path $ProjectDir "src\main"
$SdkDir = "C:\Users\cruiz\AppData\Local\Android\Sdk"
$BuildTools = "$SdkDir\build-tools\35.0.0"
$AndroidJar = "$SdkDir\platforms\android-35\android.jar"
$Aapt2 = "$BuildTools\aapt2.exe"
$Zipalign = "$BuildTools\zipalign.exe"
$Apksigner = "$BuildTools\apksigner.bat"
$Keystore = "$env:USERPROFILE\.android\debug.keystore"

$BuildDir = Join-Path $ProjectDir "build"
$CompiledZip = Join-Path $BuildDir "compiled_res.zip"
$UnalignedApk = Join-Path $BuildDir "ticendless-unaligned.apk"
$AlignedApk = Join-Path $BuildDir "ticendless-aligned.apk"
$FinalApk = Join-Path $ProjectDir "ticendless-release.apk"

if (Test-Path $BuildDir) { Remove-Item -Recurse -Force $BuildDir }
New-Item -ItemType Directory -Force -Path $BuildDir | Out-Null

Write-Host "[1/4] Compiling resources with aapt2..."
& $Aapt2 compile --dir (Join-Path $MainDir "res") -o $CompiledZip
if ($LASTEXITCODE -ne 0) { throw "aapt2 compile failed" }

Write-Host "[2/4] Linking APK with aapt2..."
& $Aapt2 link `
    -o $UnalignedApk `
    -I $AndroidJar `
    --manifest (Join-Path $MainDir "AndroidManifest.xml") `
    --min-sdk-version 33 `
    --target-sdk-version 34 `
    --version-code 2 `
    --version-name "1.1.0" `
    --auto-add-overlay `
    $CompiledZip
if ($LASTEXITCODE -ne 0) { throw "aapt2 link failed" }

Write-Host "[3/4] Aligning APK with zipalign..."
& $Zipalign -f -p 4 $UnalignedApk $AlignedApk
if ($LASTEXITCODE -ne 0) { throw "zipalign failed" }

Write-Host "[4/4] Signing APK with apksigner..."
& $Apksigner sign `
    --ks $Keystore `
    --ks-key-alias androiddebugkey `
    --ks-pass pass:android `
    --key-pass pass:android `
    --out $FinalApk `
    $AlignedApk
if ($LASTEXITCODE -ne 0) { throw "apksigner failed" }

Write-Host "DONE! Signed APK created at: $FinalApk"
