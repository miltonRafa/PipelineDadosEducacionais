# Notebooks demonstrativos do pipeline

Os notebooks desta pasta apresentam, para cada indicador, o percurso entre a
fonte Raw e a tabela fato Gold consumida pelo Power BI. Eles chamam os scripts
oficiais do repositorio e nao reimplementam as regras de transformacao.

| Notebook | Indicador | Saida para o BI |
|---|---|---|
| `01_rendimento.ipynb` | Rendimento Escolar | `fato_rendimento.parquet` |
| `02_tdi.ipynb` | Distorcao idade-serie | `fato_tdi.parquet` |
| `03_ideb.ipynb` | IDEB | `fato_ideb.parquet` |
| `04_saeb.ipynb` | SAEB | `fato_saeb.parquet` |
| `05_pnd.ipynb` | PND 2025 | `fato_pnd.parquet` |

## Uso

Na primeira execução, prepare as dependências e os dados a partir da raiz do repositório:

```powershell
python -m pip install -r requirements.lock
python scripts/baixar_raw.py --estrito
python src/pipeline.py full
python -m jupyter lab
```

O comando `full` confere o manifesto Raw, executa as transformações e validações e publica a Gold. Se já existe uma publicação completa, basta abrir o Jupyter e executar as células em ordem.

Por padrão, cada notebook lê o identificador de `data/gold/publicacao.json`, consulta Raw, Bronze e Silver em `data/execucoes/<id>/trabalho/data/` e abre a fato em `data/gold/fatos/`. A leitura confere o registro arquivado e o hash da fato e usa o bloqueio do pipeline para manter as camadas na mesma publicação. O inventário informa o identificador e o arquivo Bronze exibido.

Para reconstruir todas as bases pelo próprio notebook, habilite `RECONSTRUIR_PUBLICACAO` em um único notebook. As auditorias exploratórias são opcionais: `EXECUTAR_AUDITORIAS` chama os scripts do indicador sobre a Raw da área de trabalho. Para verificar a integridade e a atualidade do modelo completo, execute `python src/pipeline.py validate-gold`.

A aquisição e a atualização dos insumos estão descritas em [Automação da Raw](../docs/automacao_raw.md).
