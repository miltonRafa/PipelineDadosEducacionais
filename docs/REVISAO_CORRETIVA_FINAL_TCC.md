# Revisão corretiva final do TCC pós-banca

**11 de dezembro de 2026.** O exemplar revisado tem 111 páginas no arquivo e termina na página impressa 109. A comparação partiu do exemplar da distribuição v1.2.5. As páginas mencionadas abaixo seguem a numeração impressa. [PDF definitivo](../output/pdf/Template_TCC_UEMG_pos_banca_final.pdf)

## Correções no texto

| Local | Problema e correção | Evidência |
|---|---|---|
| pp. 40 e 42 | A composição tipográfica fundia os dois hífens. A extração do novo PDF devolve literalmente `python scripts/gerar_manifesto_raw.py --check`, `--http` e `--estrito`. O mesmo ajuste preserva o marcador de ausência `--` nas Tabelas 20 e 26. | Opções declaradas em [gerar_manifesto_raw.py](../scripts/gerar_manifesto_raw.py) e [baixar_raw.py](../scripts/baixar_raw.py). |
| Tabela 4 e pp. 47–48 | A expressão “notas negativas” confundia a proficiência TRI com as notas. Entre os 759.140 registros elegíveis, 389.188 valores de `PROFICIENCIA` são negativos, com mínimo de −3,976610. Os mínimos observados de nota objetiva, discursiva, geral e acertos são zero. | [Diagnóstico da Silver](camada_silver.md) e [Nota Técnica 44/2025 do Inep, pp. 5–6](../referencias/INEP_2025_Nota_Tecnica_44.pdf). |
| pp. 53–54 | A barra invertida do caminho do Windows passou a ser copiada corretamente como `C:\PipelineDadosEducacionais`. A distribuição é identificada pela versão. A descrição dos cinco notebooks passou a distinguir a leitura padrão da publicação validada e a reconstrução opcional. | [Instalador](../desktop/installer.iss), [notebooks](../notebooks/) e [release v1.2.5](https://github.com/miltonRafa/PipelineDadosEducacionais/releases/tag/v1.2.5). |
| pp. 53 e 60 | O total de 35 conta as etapas posteriores à conferência da Raw. São 17 de processamento e 18 de validação. Ao incluir a conferência inicial, chegam-se a 36 etapas e 19 controles. A contagem de novembro foi preservada. | [Orquestrador na revisão avaliada](https://github.com/miltonRafa/PipelineDadosEducacionais/blob/397745ae1d3a19d23675198ba4c52a81258342a6/src/pipeline.py) e [registro das execuções](evidencias_pos_banca/reproducao_parquets.json). |
| pp. 61–62 | A seção de resultados passou a identificar a revisão do pipeline, o registro da suíte de testes e o fechamento do painel. Isso permite localizar os artefatos após novas releases. | Histórico e correspondência detalhados abaixo. |
| Apêndice A e Tabelas 9, 10 e 12 | O rendimento é descrito pelos seis períodos mapeados na tabela. As fontes abaixo das três tabelas identificam as planilhas de Rendimento e TDI e os resultados e dicionários do SAEB, com a interpretação por edição implementada na Silver. | [Mapeamentos e transformadores](../src/silver/) e [inventário de fontes](fontes_dados.csv). |
| Tabelas 21 e 26, p. 107 | Acrescentadas as fontes das regras de seleção e dos contratos dos validadores. Na página impressa 107, a marca local do cabeçalho passou a mostrar **D.2. Contratos por indicador**, em concordância com a seção. | [Critérios de inclusão](../tcc/apendices/criterios_inclusao.tex) e [controles de qualidade](../tcc/apendices/controles_qualidade.tex). |
| Referências | A opção bibliográfica anterior, `abnt-etal-list=99`, gerava aviso de chave inexistente e abreviava autorias na lista. A opção suportada `abnt-etal-list=0` lista todos os autores. Ajustado o acento de Magalhães para que o BibTeX produza **MAGALHÃES**. Mantidas as 32 obras. | Arquivo de opções do abnTeX2, bibliografia compilada e [auditoria bibliográfica existente](../referencias/pos_banca/auditoria_bibliografica.md). |

## Qual versão foi avaliada

- **Pipeline.** O registro das quatro execuções de 9 de dezembro aponta para `397745ae1d3a19d23675198ba4c52a81258342a6`. O manifesto CSV, a relação de hashes da Raw, o arquivo de dependências e o DAX versionado coincidem entre essa revisão e a v1.2.5. Os 54 pares caminho/SHA-256 do CSV coincidem com a lista de checksums. [Registro do processamento](evidencias_pos_banca/reproducao_parquets.json)
- **Testes.** O fechamento técnico anterior registrou 178 testes e 228 subtestes. A reexecução de 11 de dezembro está documentada em `4d1519e`. Nesta revisão, a suíte foi executada em uma cópia isolada desse commit com pytest 9.2.0 e novamente na árvore de trabalho. Ambas aprovaram 181 testes e 228 subtestes, com 18 avisos de dependências. [Revisão da suíte](https://github.com/miltonRafa/PipelineDadosEducacionais/tree/4d1519e)
- **Power BI.** O PBIX do fechamento em `7775234` tem SHA-256 `1e621f5438e7cdbc2ad6470ee07816b8cb9b122ace1b2b7d8f45ea8db1c43ca8`, igual ao registrado. Seu componente interno DataModel coincide com o da revisão do pipeline. O PBIX da distribuição v1.2.5 tem outro hash. Os números do TCC remetem ao modelo avaliado, às sete capturas e às consultas preservadas. [Fechamento do Power BI](evidencias_pos_banca/fechamento_power_bi.json)
- **Acesso público.** Foram verificados por HTTP o repositório, as três revisões citadas, a página da release v1.2.5 e o download do instalador. Todos responderam com código 200. O download retornou um executável de 110.694.410 bytes, com cabeçalho MZ. Essa verificação cobriu a disponibilidade do arquivo. [Repositório](https://github.com/miltonRafa/PipelineDadosEducacionais) · [Instalador v1.2.5](https://github.com/miltonRafa/PipelineDadosEducacionais/releases/download/v1.2.5/InstalarPipelineDadosEducacionais_1.2.5.exe)

## Conferência dos resultados

| Item | Resultado e base de conferência |
|---|---|
| Raw e saídas | O inventário contém 1 arquivo de IDEB, 17 de Rendimento, 17 de TDI, 16 de SAEB e 3 de PND. O registro de reprodução relaciona 63 Parquets por caminho e hash, distribuídos em 48 Bronze, 5 Silver e 10 Gold. [Manifesto](fontes_dados.csv) · [Hashes dos Parquets](evidencias_pos_banca/reproducao_parquets.json) |
| Cardinalidades | Rendimento: 27 UFs × 17 anos × 2 etapas × 3 taxas = 2.754. TDI: 918. IDEB: 486. SAEB: 972. As quatro fatos somam 5.130 observações. A quinta fato contém os 759.140 registros da PND. As dimensões têm 27 UFs, 18 anos, 2 etapas, 17 áreas de prova e 750 municípios. [Documentação da Gold](camada_gold.md) |
| PND | 265.915 abaixo do básico (35,03%), 309.425 no básico (40,76%) e 183.800 no adequado (24,21%) recompõem a população analítica. Básico ou adequado soma 493.225 (64,97%). A classificação usa a nota geral publicada, com cortes inclusivos em 50 e 70. A expressão `0,8 × NT_OBJ + 2 × NT_DIS` confere a consistência da nota. O denominador se restringe à presença 555 com cinco resultados completos. [Recálculos](evidencias_pos_banca/recalculos_gold_saeb_pnd.md) |
| Indicadores no painel | A consulta sem filtros confirma IDEB médio 4,5, aprovação 87,5%, reprovação 9,5%, abandono 3,0% e TDI 24,9%, com o arredondamento da figura. As médias SAEB em Português e Matemática são 190,2 e 203,5 nos Anos Iniciais e 240,6 e 243,0 nos Anos Finais. O recálculo escolar de 2023 diverge do agregado oficial nas 108 combinações, com diferença absoluta média de 1,3897 ponto. [Consultas DAX](evidencias_pos_banca/consultas_dax_resultados.json) · [Recálculos da Gold](evidencias_pos_banca/recalculos_gold_saeb_pnd.md) |
| Modelo semântico | O fechamento registra 30 medidas, 12 contextos consultados e 81 valores conferidos no gráfico de dispersão de 2011 (27 UFs × 3 indicadores). As 27 expressões da auditoria de novembro correspondem ao modelo examinado naquela ocasião. [Conferência do PBIX](evidencias_pos_banca/fechamento_power_bi.json) |
| Ambiente e tempos | No registro de dezembro constam Python 3.12.10, pandas 3.1.1 e PyArrow 26.0.1. Os tempos foram mantidos com seu método de medição: 87,12 s e 97,90 s pelo início/fim, 147,00 s pelo cronômetro externo e 90,94 s na execução instrumentada. Nesta última, a Raw levou 0,50 s, Bronze 41,19 s, Silver 20,82 s e Gold 13,77 s, além do trabalho do orquestrador. O pico amostrado de 1,02 GiB pertence à execução de 147,00 s. [Dependências](../requirements.lock) · [Registros e método de medição](RELATORIO_TECNICO_CORRECOES_POS_BANCA.md) |

A questão de pesquisa, os seis objetivos e a matriz da conclusão convergem para a integração e a rastreabilidade dos dados nos recortes declarados. Permanecem as ressalvas sobre comparabilidade histórica, granularidade das fontes, interpretação descritiva e avaliação parcial da interface. As verificações de dados reais e de consultas no Power BI se apoiam nas evidências arquivadas. Esta revisão reexecutou a suíte de software. A ausência das camadas de dados no checkout impediu uma nova reprodução integral da Raw à Gold, e não houve nova sessão interativa do Power BI Desktop.

## Compilação e inspeção do PDF

A compilação partiu de um diretório limpo, com pdfLaTeX, BibTeX, MakeIndex e três passagens finais de pdfLaTeX. MakeIndex encontrou zero entradas, conforme o documento. O log final não contém erros, citações ou referências cruzadas indefinidas, nem linhas excedentes (`Overfull hbox`). Persistem os avisos da classe e dos pacotes sobre `babel`, `cmap`, substituição de fontes em versalete, caixas com preenchimento insuficiente e uma caixa vertical de 73,68982 pt no pré-texto. A inspeção da capa e da folha de rosto confirmou a composição anterior, sem corte visível.

As 111 páginas foram renderizadas e inspecionadas. A comparação página a página encontrou 90 renderizações idênticas. As 21 páginas físicas com diferenças foram 42, 44, 47, 49, 50, 55, 56, 63, 64, 81–84, 87–90, 92, 99, 102 e 109. As mudanças correspondem a texto corrigido, fontes de tabelas e recomposição das referências. A leitura ampliada das Tabelas 9, 21 e 26 confirmou a posição das fontes e a legibilidade dos dados. A extração de palavras encontrou todas as caixas dentro da página. Os versos em branco e a abertura dos capítulos mantêm a disposição institucional.

O sumário foi regenerado com 82 entradas. Os 92 marcadores do PDF mantiveram os títulos e páginas de destino. As listas de figuras e tabelas foram cruzadas com as páginas efetivas das 10 figuras e 27 tabelas, todas com indicação de fonte. A numeração dos quatro apêndices foi preservada. A cópia de texto recuperou os três argumentos e o caminho do instalador com os caracteres esperados.

## Arquivos modificados

- Capítulos de [metodologia](../tcc/capitulos/desenvolvimento.tex) e [resultados](../tcc/capitulos/resultados.tex).
- Apêndices de [mapeamento](../tcc/apendices/mapeamento_layouts.tex), [harmonização](../tcc/apendices/harmonizacao_categorias.tex), [inclusão](../tcc/apendices/criterios_inclusao.tex) e [qualidade](../tcc/apendices/controles_qualidade.tex).
- [Arquivo principal](../tcc/main_tcc_uemg.tex), na opção de autoria bibliográfica, e [base BibTeX](../tcc/bib/abntex2-modelo-references.bib), na grafia de Magalhães.
- Este relatório e o [PDF definitivo](../output/pdf/Template_TCC_UEMG_pos_banca_final.pdf). SHA-256 do PDF: `2a10c2d83e0e7144715f1dd4b6b478b94ca4ce69180aae7193d6f392205cc5f3`.

## Pendências para o depósito

| Prioridade | Item | Responsável e providência |
|---|---|---|
| IMPORTANTE | Folha de aprovação ausente do PDF | Autor e coordenação. O relatório pós-banca registra a orientação de envio separado. Providenciar a folha oficial assinada para o depósito por esse canal. |
| IMPORTANTE | Ficha catalográfica definitiva ausente | Autor e biblioteca. O arquivo disponível no template é um exemplo com dados fictícios. Confirmar a exigência para este depósito e, se aplicável, obter a ficha oficial. |

Nenhuma pendência crítica de compilação ou de consistência dos resultados foi identificada. Nenhuma assinatura, data de aprovação ou informação catalográfica foi criada.
