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

## Distribuição do aplicativo

A versão distribuída ao público está disponível na
[Microsoft Store](https://apps.microsoft.com/detail/9P0WB9XF63RT?hl=pt-br&gl=BR&ocid=pdpshare).
O instalador Windows não é publicado como ativo de uma GitHub Release.

## Gerar um MSIX para a Microsoft Store

1. Crie uma conta de desenvolvedor no Partner Center e reserve o nome do
   aplicativo como **MSIX ou PWA**. O nome de exibição do pacote deve
   corresponder ao nome reservado; por padrão, o manifesto usa
   **EduDados Brasil — Indicadores da Educação Básica**, o nome atual da
   publicação na Microsoft Store.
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

O MSIX prepara os dados e relatórios em `C:\PipelineDadosEducacionais`.
Essa pasta de trabalho fica disponível após a desinstalação. O dashboard
continua exigindo o Power BI Desktop e lê a Gold em
`C:\PipelineDadosEducacionais\data\gold`.

## Instalar pela Microsoft Store

Para instalar o aplicativo no Windows, use a
[página oficial na Microsoft Store](https://apps.microsoft.com/detail/9P0WB9XF63RT?hl=pt-br&gl=BR&ocid=pdpshare).

## Distribuição pública

O aplicativo distribuído ao público deve ser obtido pela
[Microsoft Store](https://apps.microsoft.com/detail/9P0WB9XF63RT?hl=pt-br&gl=BR&ocid=pdpshare).
As GitHub Releases não oferecem o instalador do aplicativo.
