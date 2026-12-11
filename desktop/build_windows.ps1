param(
    [switch]$SkipDependencies,
    [ValidatePattern('^[0-9A-Fa-f]{40}$')]
    [string]$SigningThumbprint,
    [string]$SignToolPath = "signtool.exe"
)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$python = (Get-Command python -ErrorAction Stop).Source
$timestampUrl = "http://timestamp.digicert.com"

if ($SigningThumbprint) {
    $certificate = Get-Item "Cert:\CurrentUser\My\$SigningThumbprint" -ErrorAction SilentlyContinue
    if (-not $certificate -or -not $certificate.HasPrivateKey) {
        throw "Certificado de assinatura com chave privada não encontrado em Cert:\CurrentUser\My."
    }
    $signTool = (Get-Command $SignToolPath -CommandType Application -ErrorAction Stop).Source
}

Push-Location $root
try {
    & $python -c "import sys; assert sys.version_info[:2] == (3, 12), sys.version"
    if ($LASTEXITCODE -ne 0) { throw "O build requer Python 3.12." }
    if (-not $SkipDependencies) {
        & $python -m pip install --upgrade pip
        if ($LASTEXITCODE -ne 0) { throw "Falha ao atualizar o pip." }
        & $python -m pip install -r requirements.lock
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar as dependências fixadas." }
        & $python -m pip install pyinstaller
        if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar o PyInstaller." }
    }

    & $python -m PyInstaller --noconfirm --clean desktop\PipelineEducacional.spec
    if ($LASTEXITCODE -ne 0) { throw "O PyInstaller não concluiu o build." }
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
    $compilerArguments = @()
    if ($SigningThumbprint) {
        $runtimeBinaries = Get-ChildItem dist\PipelineEducacional -Recurse -File |
            Where-Object { $_.Extension -in ".exe", ".dll", ".pyd" }
        foreach ($binary in $runtimeBinaries) {
            $signature = Get-AuthenticodeSignature -LiteralPath $binary.FullName
            if ($signature.Status -eq "NotSigned") {
                & $signTool sign /sha1 $SigningThumbprint /fd SHA256 /tr $timestampUrl /td SHA256 $binary.FullName
                if ($LASTEXITCODE -ne 0) { throw "Falha ao assinar $($binary.FullName)." }
                $signature = Get-AuthenticodeSignature -LiteralPath $binary.FullName
            }
            if ($signature.Status -ne "Valid") {
                throw "Assinatura inválida em $($binary.FullName): $($signature.Status)."
            }
        }

        $signedOutput = Join-Path $root ("build\signed-" + [guid]::NewGuid().ToString("N"))
        New-Item -ItemType Directory -Path $signedOutput | Out-Null
        $signCommand = '$q{0}$q sign /sha1 {1} /fd SHA256 /tr {2} /td SHA256 $f' -f $signTool, $SigningThumbprint, $timestampUrl
        $compilerArguments = @("/DAuthenticode=1", "/SPipelineAuthenticode=$signCommand", "/O$signedOutput")
    }

    & $isccPath @compilerArguments desktop\installer.iss
    if ($LASTEXITCODE -ne 0) {
        throw "A compilação do instalador falhou (código de saída: $LASTEXITCODE)."
    }
    if ($SigningThumbprint) {
        $installer = Get-ChildItem $signedOutput -Filter "InstalarPipelineDadosEducacionais_*.exe" -File |
            Select-Object -First 1
        if (-not $installer) { throw "O Inno Setup não gerou o instalador assinado." }
        $signature = Get-AuthenticodeSignature -LiteralPath $installer.FullName
        if ($signature.Status -ne "Valid" -or
            $signature.SignerCertificate.Thumbprint -ne $SigningThumbprint -or
            -not $signature.TimeStamperCertificate) {
            throw "O instalador precisa de assinatura válida do fornecedor e carimbo de tempo."
        }
        New-Item -ItemType Directory -Path (Join-Path $root "output\windows") -Force | Out-Null
        Copy-Item -LiteralPath $installer.FullName -Destination (Join-Path $root "output\windows")
    }
    Write-Host "Instalador gerado em: $root\output\windows"
}
finally {
    Pop-Location
}
