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
        $knownPaths = @(
            "$env:ProgramFiles\Inno Setup 7\ISCC.exe",
            "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
            "${env:ProgramFiles(x86)}\Inno Setup 7\ISCC.exe",
            "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
            "$env:LOCALAPPDATA\Programs\Inno Setup 7\ISCC.exe",
            "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
        )
        $knownPath = $knownPaths | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
        if ($knownPath) {
            $iscc = Get-Item -LiteralPath $knownPath
        }
    }
    if (-not $iscc) {
        throw "Inno Setup 6 não foi encontrado. Instale-o e execute este script novamente."
    }
    $isccPath = if ($iscc -is [System.Management.Automation.CommandInfo]) { $iscc.Source } else { $iscc.FullName }
    & $isccPath desktop\installer.iss
    if ($LASTEXITCODE -ne 0) {
        throw "A compilação do instalador falhou (código de saída: $LASTEXITCODE)."
    }
    Write-Host "Instalador gerado em: $root\output\windows"
}
finally {
    Pop-Location
}
