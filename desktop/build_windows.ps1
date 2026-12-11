param(
    [switch]$SkipDependencies
)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = (Get-Command python -ErrorAction Stop).Source

Push-Location $root
try {
    & $python -c "import sys; assert sys.version_info[:2] == (3, 12), sys.version"
    if (-not $SkipDependencies) {
        & $python -m pip install --upgrade pip
        & $python -m pip install -r requirements.lock
        & $python -m pip install pyinstaller
    }

    & $python -m PyInstaller --noconfirm --clean desktop\PipelineEducacional.spec
    $iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if (-not $iscc) {
        $knownPath = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
        if (Test-Path $knownPath) {
            $iscc = Get-Item $knownPath
        }
    }
    if (-not $iscc) {
        throw "Inno Setup 6 não foi encontrado. Instale-o e execute este script novamente."
    }
    & $iscc.Source desktop\installer.iss
    if ($LASTEXITCODE -ne 0) {
        throw "A compilação do instalador falhou (código de saída: $LASTEXITCODE)."
    }
    Write-Host "Instalador gerado em: $root\output\windows"
}
finally {
    Pop-Location
}
