# Registro da instalação limpa a partir do lock

- Data: 18 dez. 2026.
- Repositório/commit: `PipelineDadosEducacionais`, `87dfd0bd7fc33de6751ae29f0f2d8b0a29726c40`.
- Sistema: Windows 11 x64 (`10.0.22631`).
- Python: CPython 3.12.10 x64 (`C:\Program Files\Python312\python.exe`).
- Ambiente: venv novo e isolado em `%TEMP%\pipeline-lockcheck-42b757996267431baa2cdd999b9f0ce7`.
- pip do ambiente: 25.0.1.
- Comandos executados, conforme o README:

```powershell
py -3.12 -m venv <ambiente-temporario>
<ambiente-temporario>\Scripts\python.exe -m pip install -r requirements.lock
<ambiente-temporario>\Scripts\python.exe -m pip check
```

## Resultado

A instalação terminou com sucesso. As 105 especificações de pacote aplicáveis
no Windows foram encontradas no ambiente e todas coincidem com as versões
fixadas em `requirements.lock`. Nenhuma dependência estava ausente ou com
versão divergente; `pip check` respondeu `No broken requirements found`.

SHA-256 de `requirements.lock` usado nesta execução:
`5c3b90dc00cb4a061b7b949d97ef0071246b08e3a3c4b1f924c8e5bd5da21b44`.

## Execução completa no mesmo ambiente

Após a instalação, o comando `python src/pipeline.py full` foi executado pelo
mesmo venv, no commit acima. O registro de execução é
`data/execucoes/0ceb844df9e64a3e90d3584b09bff712`; o relatório detalhado está em
[`relatorios/validacao_full_20261218T190434216929Z.md`](relatorios/validacao_full_20261218T190434216929Z.md).

- Resultado: concluído e aprovado.
- Etapas: 36 aprovadas, incluindo a verificação inicial da Raw e 35 etapas de
  processamento.
- Controles de dados: 19/19 aprovados.
- Raw: 54/54 arquivos presentes e hashes válidos.
- Fatos Gold: Rendimento 2.754, TDI 918, IDEB 486, SAEB 972 e PND 759.140
  registros.
- Duração reportada das etapas: 99,7 s.

O log do console contém avisos não bloqueantes de depreciação do pandas para
engines de leitura Excel (`xlrd`, `pyxlsb` e o engine padrão de `.xlsx`) e para
`ExcelFile.parse`. Nenhuma etapa ou controle falhou.

A suíte automatizada foi executada nesse mesmo venv em 18 dez. 2026:
`python -m unittest discover -s tests -v`. Resultado: 181 testes aprovados em
9,954 s; os 228 subtestes continuam reportados separadamente. Houve avisos
não bloqueantes de depreciação do pandas durante testes de leitura Excel.

O lock fixa versões, mas não contém hashes dos artefatos baixados; por isso,
esta execução confirma o ambiente instalado e o processamento neste Windows,
sem provar identidade binária dos pacotes nem reprodução por terceiros.