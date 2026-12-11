; Instalador Windows. Requer Inno Setup 6 e o build PyInstaller em dist/.
#define AppName "Pipeline de Dados Educacionais"
#define AppVersion "1.2.5"
#define AppPublisher "Milton Rafael"
#define AppURL "https://github.com/miltonRafa/PipelineDadosEducacionais"
#define PbixFile "analise_indicadores_PND_oficial.pbix"

[Setup]
AppId={{7B422A3E-A3B9-45F5-9A91-498777E8A52D}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
DefaultDirName=C:\PipelineDadosEducacionais
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\output\windows
OutputBaseFilename=InstalarPipelineDadosEducacionais_{#AppVersion}
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
WizardStyle=modern
LicenseFile=..\LICENSE
#ifdef Authenticode
SignTool=PipelineAuthenticode
SignedUninstaller=yes
#endif

[Files]
; Código, documentação e PBIX permanecem disponíveis para abertura no VS Code.
Source: "..\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: ".git\*,.venv\*,.pytest_cache,.pytest_cache\*,__pycache__\*,data\raw\*,data\bronze\*,data\gold\*,data\execucoes\*,data\relatorios\*,build\*,dist\*,output\windows\*"
; Runtime sem Python instalado no computador do usuário.
Source: "..\dist\PipelineEducacional\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Dirs]
Name: "{app}\data\raw"
Name: "{app}\data\bronze"
Name: "{app}\data\gold"
Name: "{app}\data\execucoes"
Name: "{app}\data\relatorios"

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\PipelineEducacional.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Painel de Indicadores Educacionais"; Filename: "{app}\powerbi\pbix\{#PbixFile}"; WorkingDir: "{app}\powerbi\pbix"
Name: "{group}\{#AppName}"; Filename: "{app}\PipelineEducacional.exe"; WorkingDir: "{app}"
Name: "{group}\Painel Power BI"; Filename: "{app}\powerbi\pbix\{#PbixFile}"; WorkingDir: "{app}\powerbi\pbix"
Name: "{group}\Repositório no GitHub"; Filename: "{#AppURL}"

[Run]
Filename: "{app}\PipelineEducacional.exe"; Description: "Abrir {#AppName}"; Flags: nowait postinstall skipifsilent
