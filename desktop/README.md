# Aplicativo Windows

O instalador cria o aplicativo em `C:\PipelineDadosEducacionais`, sem exigir
Python, VS Code ou Git no computador do usuário. O código-fonte permanece
nessa pasta para que o projeto também possa ser aberto no VS Code.

## Funções do aplicativo

- baixa os insumos oficiais na Raw com `--estrito`;
- executa o pipeline completo e mostra as etapas no painel;
- informa o resultado resumido e o caminho do relatório TXT UTF-8 salvo (mantendo compatibilidade com relatórios Markdown antigos);
- exibe o repositório no GitHub e permite copiar seu endereço;
- abre o PBIX e cria o atalho `Painel de Indicadores Educacionais` na Área de
  Trabalho;
- grava um relatório de erro copiável e abre uma mensagem para
  `miltonrs.dev@gmail.com`.

O atalho abre o PBIX no Power BI Desktop instalado no Windows. Antes da
distribuição, o PBIX deve ser configurado para ler a Gold em
`C:\PipelineDadosEducacionais\data\gold`.

## Gerar o instalador no Windows

1. Instale CPython 3.12 x64 e [Inno Setup](https://jrsoftware.org/isinfo.php).
2. No PowerShell, na raiz do projeto, execute:

   ```powershell
   .\desktop\build_windows.ps1
   ```

3. O instalador será criado em `output\windows`.

O build usa PyInstaller no modo *one-folder* para incorporar o runtime e as
bibliotecas analíticas. Por isso o instalador é grande, mas o usuário final não
precisa instalar Python, VS Code ou Git.

## Assinar o instalador para distribuição

Para distribuir pelo GitHub, use um certificado de assinatura de código emitido
por uma autoridade confiável para Windows. O nome que o Windows apresenta como
fornecedor vem da identidade validada no certificado. O campo `AppPublisher`
define o nome exibido pelo Inno Setup.

Com o certificado e sua chave privada disponíveis em `Cert:\CurrentUser\My` e
o SignTool do Windows SDK no PATH, execute no PowerShell:

```powershell
Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert |
    Select-Object Subject, Thumbprint, NotAfter, HasPrivateKey

.\desktop\build_windows.ps1 -SigningThumbprint '<thumbprint>'

Get-AuthenticodeSignature .\output\windows\InstalarPipelineDadosEducacionais_*.exe |
    Select-Object Path, Status, SignerCertificate, TimeStamperCertificate
```

Se necessário, passe o caminho completo do SignTool em `-SignToolPath`.
O build assina os binários do runtime que ainda não têm assinatura e usa o
Inno Setup para assinar o instalador, suas cópias temporárias e o desinstalador.
Antes de publicar o arquivo, confirme `Status = Valid` e teste o download e a
instalação em um Windows 11 com o Controle Inteligente de Aplicativos ativo.
O SmartScreen também avalia a reputação do arquivo baixado e pode exibir um
aviso para um arquivo recém-publicado, mesmo com assinatura válida.

Os workflows atuais do GitHub Actions geram builds sem assinatura. Para
distribuir um build assinado, use o arquivo verificado gerado pelo comando
acima como ativo da Release e evite sobrescrevê-lo ao repetir a publicação.

## Gerar um MSIX para a Microsoft Store

1. Crie uma conta de desenvolvedor no Partner Center e reserve o nome do
   aplicativo como **MSIX ou PWA**.
2. Na página **Identidade do produto**, copie os valores
   `Package/Identity/Name`, `Package/Identity/Publisher` e
   `Package/Properties/PublisherDisplayName`.
3. Em um ambiente com Python 3.12 x64, instale `requirements.lock` e o
   PyInstaller. Use o MakeAppx do Windows SDK para gerar o pacote:

   ```powershell
   .\desktop\build_msix.ps1 -IdentityName '<Name>' -Publisher '<Publisher>' `
       -PublisherDisplayName '<PublisherDisplayName>' -MakeAppxPath '<caminho do makeappx.exe>'
   ```

4. Teste o pacote e envie o MSIX de `output\windows` ao Partner Center com a
   descrição, capturas de tela, URL pública da política de privacidade e notas
   de certificação. O pacote solicita `runFullTrust` para executar o aplicativo
   desktop e os processos de download, transformação e validação iniciados pelo
   usuário. A Microsoft assina o pacote para distribuição pela Store.

O MSIX guarda os dados e relatórios em `%USERPROFILE%\PipelineDadosEducacionais`.
Essa pasta de trabalho fica disponível após a desinstalação. O dashboard
continua exigindo o Power BI Desktop. Para atualizar o PBIX da edição Store,
configure sua fonte Gold para `%USERPROFILE%\PipelineDadosEducacionais\data\gold`
(substitua `%USERPROFILE%` pelo caminho real no Power BI).

## Obter o instalador publicado

Para uso normal, baixe o instalador na versão mais recente do projeto:

https://github.com/miltonRafa/PipelineDadosEducacionais/releases/latest

Na seção **Arquivos para download**, baixe `InstalarPipelineDadosEducacionais_*.exe` e execute-o
no Windows 64 bits. O instalador cria `C:\PipelineDadosEducacionais` e não exige
Python, Git ou VS Code.

## Gerar pelo GitHub Actions

Se você não tiver acesso ao computador usado para o desenvolvimento, não é
necessário versionar as pastas `build/` e `dist/`. O repositório possui um
workflow que recria o instalador em um servidor Windows do GitHub:

1. Abra a aba **Actions** no repositório do GitHub.
2. Selecione **Gerar instalador Windows**.
3. Clique em **Run workflow** e confirme a branch.
4. Quando terminar, abra a execução concluída "Publicar artefado do instalador" e baixe o artefato
   `instalador-pipeline-dados-educacionais`.

O artefato contém o arquivo `InstalarPipelineDadosEducacionais_*.exe`. As
pastas `build/`, `dist/` e `output/windows/` são saídas geradas e permanecem
fora do Git.

Link direto do workflow:

https://github.com/miltonRafa/PipelineDadosEducacionais/actions/workflows/windows-installer.yml

O artefato do Actions e temporario e pode exigir autenticacao no GitHub. Para
uma distribuicao permanente, publique o instalador como ativo de uma Release.
