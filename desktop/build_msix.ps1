[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidatePattern('^[A-Za-z0-9.-]{3,50}$')]
    [string]$IdentityName,

    [Parameter(Mandatory)]
    [string]$Publisher,

    [Parameter(Mandatory)]
    [string]$PublisherDisplayName,

    [string]$AppDisplayName = "EduDados Brasil — Indicadores da Educação Básica",

    [ValidatePattern('^\d+\.\d+\.\d+\.0$')]
    [string]$Version = "1.2.5.0",

    [string]$MakeAppxPath = "makeappx.exe",
    [switch]$SkipRuntimeBuild
)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$makeAppx = (Get-Command $MakeAppxPath -CommandType Application -ErrorAction Stop).Source
$stage = Join-Path $root ("build\msix-" + [guid]::NewGuid().ToString("N"))
$payload = Join-Path $stage "project"
$output = Join-Path $root "output\windows"

Push-Location $root
try {
    if (-not $SkipRuntimeBuild) {
        python -m PyInstaller --noconfirm --clean desktop\PipelineEducacional.spec
        if ($LASTEXITCODE -ne 0) { throw "O PyInstaller não concluiu o build." }
    }
    $runtime = "dist\PipelineEducacional"
    if (-not (Test-Path "$runtime\PipelineEducacional.exe" -PathType Leaf)) {
        throw "Runtime do PyInstaller não encontrado em $runtime."
    }

    New-Item -ItemType Directory -Path $stage, $output -Force | Out-Null
    Copy-Item "$runtime\*" $stage -Recurse

    $projectFiles = @(
        "LICENSE",
        "docs/fontes_dados.csv",
        "docs/raw_checksums_sha256.txt",
        "powerbi/pbix/analise_indicadores_PND_oficial.pbix"
    )
    $projectFiles += Get-ChildItem src, scripts -Recurse -Filter "*.py" -File |
        ForEach-Object { $_.FullName.Substring($root.Length + 1) }
    foreach ($file in $projectFiles) {
        $target = Join-Path $payload $file
        New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
        Copy-Item -LiteralPath $file -Destination $target
    }
    Set-Content -LiteralPath (Join-Path $payload "store-package-version.txt") -Value $Version -Encoding ascii

    Add-Type -AssemblyName System.Drawing
    $assets = New-Item -ItemType Directory -Path (Join-Path $stage "Assets")
    foreach ($size in 44, 50, 150) {
        $bitmap = [System.Drawing.Bitmap]::new($size, $size)
        $graphic = [System.Drawing.Graphics]::FromImage($bitmap)
        try {
            $graphic.Clear([System.Drawing.Color]::FromArgb(19, 38, 62))
            $graphic.ScaleTransform($size / 100.0, $size / 100.0)
            $graphic.FillRectangle([System.Drawing.Brushes]::White, 24, 50, 12, 25)
            $graphic.FillRectangle([System.Drawing.Brushes]::White, 44, 38, 12, 37)
            $graphic.FillRectangle([System.Drawing.Brushes]::White, 64, 24, 12, 51)
            $bitmap.Save((Join-Path $assets.FullName "Logo$size.png"), [System.Drawing.Imaging.ImageFormat]::Png)
        }
        finally {
            $graphic.Dispose()
            $bitmap.Dispose()
        }
    }

    $publisherXml = [System.Security.SecurityElement]::Escape($Publisher)
    $displayXml = [System.Security.SecurityElement]::Escape($PublisherDisplayName)
    $appNameXml = [System.Security.SecurityElement]::Escape($AppDisplayName)
    $manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="$IdentityName" Publisher="$publisherXml" Version="$Version" ProcessorArchitecture="x64"/>
  <Properties>
    <DisplayName>$appNameXml</DisplayName>
    <PublisherDisplayName>$displayXml</PublisherDisplayName>
    <Logo>Assets\Logo50.png</Logo>
  </Properties>
  <Resources><Resource Language="pt-BR"/></Resources>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0"/>
  </Dependencies>
  <Applications>
    <Application Id="PipelineEducacional" Executable="PipelineEducacional.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="$appNameXml"
                          Description="Pipeline de dados educacionais do Inep"
                          BackgroundColor="#13263E"
                          Square150x150Logo="Assets\Logo150.png"
                          Square44x44Logo="Assets\Logo44.png"/>
    </Application>
  </Applications>
  <Capabilities>
    <rescap:Capability Name="runFullTrust"/>
  </Capabilities>
</Package>
"@
    Set-Content -LiteralPath (Join-Path $stage "AppxManifest.xml") -Value $manifest -Encoding UTF8
    $package = Join-Path $output "$($IdentityName)_$($Version)_x64.msix"
    & $makeAppx pack /d $stage /p $package /o
    if ($LASTEXITCODE -ne 0) { throw "O MakeAppx não concluiu o empacotamento." }
    Write-Host "Pacote MSIX: $package"
}
finally {
    Pop-Location
}
