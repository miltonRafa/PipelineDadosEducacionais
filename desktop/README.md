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
