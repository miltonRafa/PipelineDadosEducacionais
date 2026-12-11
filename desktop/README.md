# Aplicativo Windows

O instalador cria o aplicativo em `C:\PipelineDadosEducacionais`, sem exigir
Python, VS Code ou Git no computador do usuário. O código-fonte permanece
nessa pasta para que o projeto também possa ser aberto no VS Code.

## Funções do aplicativo

- baixa os insumos oficiais na Raw com `--estrito`;
- executa o pipeline completo e mostra as etapas no painel;
- informa o resultado resumido e o caminho do relatório Markdown salvo;
- exibe o repositório no GitHub e permite copiar seu endereço;
- abre o PBIX e cria o atalho `Painel de Indicadores Educacionais` na Área de
  Trabalho;
- grava um relatório de erro copiável e abre uma mensagem para
  `miltonrs.dev@gmail.com`.

O atalho abre o PBIX no Power BI Desktop instalado no Windows. Antes da
distribuição, o PBIX deve ser configurado para ler a Gold em
`C:\PipelineDadosEducacionais\data\gold`.

## Gerar o instalador no Windows

1. Instale CPython 3.12 x64 e [Inno Setup 6](https://jrsoftware.org/isinfo.php).
2. No PowerShell, na raiz do projeto, execute:

   ```powershell
   .\desktop\build_windows.ps1
   ```

3. O instalador será criado em `output\windows`.

O build usa PyInstaller no modo *one-folder* para incorporar o runtime e as
bibliotecas analíticas. Por isso o instalador é grande, mas o usuário final não
precisa instalar Python, VS Code ou Git.
