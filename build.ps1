# Dosya Dönüştürücü: derle, denetle, kur.
#
#   powershell -ExecutionPolicy Bypass -File build.ps1
#
# 1. Arayüzü derler (ui/dist)
# 2. PyInstaller ile tek klasörlük paketi yapar (build/dist/FileConverter)
# 3. Paketlenmiş .exe ile örnek setin tamamını dönüştürür; hata varsa kurmadan durur
# 4. Çalışan uygulamayı kapatıp %LOCALAPPDATA%\Programs\FileConverter klasörüne kurar
# 5. Masaüstüne ve Başlat menüsüne "Dosya Dönüştürücü" kısayolunu koyar
# Dil ve tema tercihleri %APPDATA%\FileConverter içinde durduğu için korunur.

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = Join-Path $root '.venv\python.exe'
$build = Join-Path $root 'build'
$package = Join-Path $build 'dist\FileConverter'
$installDir = Join-Path $env:LOCALAPPDATA 'Programs\FileConverter'
$appName = 'Dosya Dönüştürücü'

function Step($text) { Write-Host "`n== $text" -ForegroundColor Cyan }

Step 'Arayüz derleniyor'
Push-Location (Join-Path $root 'ui')
try { npm run build; if ($LASTEXITCODE) { throw 'Arayüz derlenemedi.' } } finally { Pop-Location }

Step 'Paket hazırlanıyor (PyInstaller)'
& $python -m PyInstaller --noconfirm --clean --log-level WARN `
    --distpath (Join-Path $build 'dist') --workpath (Join-Path $build 'work') (Join-Path $root 'FileConverter.spec')
if ($LASTEXITCODE) { throw 'PyInstaller başarısız oldu.' }

Step 'Paket denetleniyor: örnek dosyaların hepsi dönüştürülüyor'
$smokeOut = Join-Path $build 'smoke'
if (Test-Path $smokeOut) { Remove-Item $smokeOut -Recurse -Force }
$exe = Join-Path $package 'FileConverter.exe'
$check = Start-Process $exe -ArgumentList '--smoke', "`"$(Join-Path $root 'tests\smoke_samples')`"", "`"$smokeOut`"" -Wait -PassThru
$results = Get-Content (Join-Path $smokeOut 'sonuc.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$failed = @($results | Where-Object { -not $_.ok })
Write-Host "$(@($results).Count) dönüşüm, $($failed.Count) hata"
if ($check.ExitCode -ne 0 -or $failed.Count) {
    $failed | ForEach-Object { Write-Host "  $($_.file) -> $($_.target)" -ForegroundColor Red }
    throw "Paket denetimi başarısız. Ayrıntı: $smokeOut\sonuc.json ve %APPDATA%\FileConverter\hata.log"
}

Step "Kuruluyor: $installDir"
Get-Process FileConverter -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$installDir*" } | Stop-Process -Force
Start-Sleep -Milliseconds 500
robocopy $package $installDir /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "Dosyalar kopyalanamadı (robocopy $LASTEXITCODE)." }

Step 'Kısayollar oluşturuluyor'
$shell = New-Object -ComObject WScript.Shell
$installedExe = Join-Path $installDir 'FileConverter.exe'
foreach ($folder in [Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs')) {
    $link = $shell.CreateShortcut((Join-Path $folder "$appName.lnk"))
    $link.TargetPath = $installedExe
    $link.WorkingDirectory = $installDir
    $link.IconLocation = "$installedExe,0"
    $link.Description = 'Dosyaları internetsiz dönüştürür'
    $link.Save()
    Write-Host "  $folder\$appName.lnk"
}

Write-Host "`nTamam. Masaüstündeki '$appName' simgesiyle açabilirsin." -ForegroundColor Green
