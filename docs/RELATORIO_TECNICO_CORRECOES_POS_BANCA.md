# Relatório técnico das correções pós-banca

**TCC:** Aplicação de Engenharia de Dados e Business Intelligence na Análise de Indicadores Educacionais da Educação Básica Brasileira.

**Data:** 9 de dezembro de 2026. **Branch:** correcao-pos-banca-final.

## Base da revisão

- Parecer [Parecer técnico-científico](Analise%20TCC%20Milton.docx), referente ao PDF de 101 páginas, e [esclarecimentos apresentados à banca](Relatorio_orientacoes_da_banca.docx).
- Cópia de trabalho anterior de 101 páginas, [PDF revisado](../output/pdf/Template_TCC_UEMG_revisado.pdf) de 101 páginas e [PDF bibliográfico pós-banca](../output/pdf/Template_TCC_UEMG_pos_banca_referencias.pdf) de 103 páginas. O PDF de 101 páginas preservado na main é a referência versionada usada para a comparação com o parecer. A identificação do exemplar exato entregue à banca depende de confirmação do autor.
- main em 79741a40118cc37d00f8b63765fad152b7898ca0. Power BI em 8d7c1308ec0715ba5df5e6dc7bbb984eae05bdc0. Referências em c75a7c27025094766eab9ae3ef0e2c4dfa59131f. Integração em 397745ae1d3a19d23675198ba4c52a81258342a6, com os dois commits como pais. Os commits de revisão subsequentes constam do histórico da branch.
- Os insumos, os CSVs antigos do Power BI e os registros de execução recuperados da Lixeira foram copiados para uso temporário fora do repositório. O pipeline foi executado numa cópia isolada do checkout de integração. Os PDFs anteriores e o PBIX permaneceram preservados.
- Arquivos alterados: README, documentação do modelo, capítulos de fundamentação, correlatos, metodologia, resultados e conclusão, apêndice de controles, lista de siglas, preâmbulo e classe do TCC, base BibTeX, teste de contrato do repositório e auxiliar da auditoria histórica do SAEB. Entram também o recálculo auditável, as consultas DAX, os dois anexos de resultados e os três documentos de entrega.

## Revisão acadêmica e bibliográfica

Foram mantidas as cinco referências incorporadas pelo commit bibliográfico: Branco, Dias Júnior e Jezine (2024), Sousa (2025), Andrade, Moreno e Pastor-Sánchez (2023), Regly e Souza (2023) e Microsoft (2025). A revisão final não introduziu novas entradas BibTeX. A [auditoria bibliográfica](referencias_pos_banca/auditoria_bibliografica.md) identifica os textos integrais e as passagens consultadas. Complementos sobre ETL/ELT, contratos, evolução de leiaute e reprodução são explicações operacionais aplicadas às decisões observáveis no projeto.

A conferência cruzada encontrou 32 chaves bibliográficas distintas e 32 usadas no LaTeX, sem chaves ausentes ou duplicadas. A autoria do Inep e Dias Júnior foi uniformizada e os sufixos foram recalculados pelo BibTeX. A referência de Moreno e Oliveira recebeu URL conferida na página editorial e manteve o DOI explicitado nela. Volume, número e paginação ficaram em aberto. O registro de Andrade e Andrade confirmou autoras e volume e recebeu o endereço original. A página de Dias et al. confirmou v. 2, n. 8 e DOI, e o PDF apresenta pp. 1–22. O DOI de Ilha e Moreira Junior é de SciELO Preprints. A revisão de metadados e localizadores foi parcial para as demais obras.

A conferência normativa usou as orientações públicas do [SiBi-UEMG](https://www.uemg.br/graduacao/biblioteca), da [EdUEMG](https://editora.uemg.br/noticias/218-eduemg-lanca-a-segunda-edicao-da-obra-normalizacao-de-publicacoes-tecnico-cientificas-da-uemg) e do [SIB/UFES](https://biblioteca.ufes.br/normalizacao) para NBR 10520:2023, 6023:2025 e 14724:2024. Foi preservado o modelo institucional versionado, inclusive configuração frente e verso. A aplicabilidade de orientações específicas do curso de Sistemas de Informação de Ituiutaba e a conformidade normativa integral permanecem sem certificação.

## Execução técnica e condições

Windows 11 Pro, compilação 10.0.26300, AMD Ryzen 5 8500G (6 núcleos, 12 processadores lógicos) e 14.657.765.376 bytes de RAM física reportada (13,65 GiB). Python 3.12.10 com requirements.lock (pandas 3.1.1, pyarrow 26.0.1, requests 2.34.2, nbclient 0.11.0 e psutil 7.2.2) e pytest 9.2.0. Power BI Desktop 2.160.1151.0. Esses dados descrevem o computador da revisão de dezembro.

Comandos: python -m pip install -r requirements.lock; python -m pytest -q; python -m src.pipeline full (quatro execuções); python -m src.pipeline validate-gold; python -m scripts.auditar_pos_banca. Os cinco notebooks foram executados por NotebookClient, com diretório notebooks da cópia isolada, a partir da publicação Gold concluída. A primeira tentativa em paralelo com o pipeline foi bloqueada pelo lock de publicação, e a reexecução sequencial completou os cinco. As consultas Power BI foram executadas via ADOMD no modelo local. O TCC usou pdflatex, BibTeX e novas passagens pdflatex. O latexmk falhou por ausência de Perl e foi substituído pela sequência direta.

| Camada | Objeto avaliado | Finalidade | Cenário | Resultado esperado | Resultado obtido | Evidência | Situação |
|---|---|---|---|---|---|---|---|
| Raw | Manifesto | Integridade binária | Positivo | 54 hashes iguais | 54 aceitos em cada execução | IDs abaixo e manifesto do repositório | Aprovado |
| Raw | HTTPS Rendimento 2007 | Aquisição autenticada | Real | TLS validado e arquivo estrito | CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate | baixar_raw.py --estrito --indicador rendimento --ano 2007 --destino temporário | Limitação confirmada |
| Bronze | Fidelidade e esquema | Preservar fonte e leiaute | Positivo e negativo | Arquivos válidos, rejeição de alterações indevidas | 48 saídas; validadores e testes concluídos | Quatro execuções, test_bronze_fidelidade.py | Aprovado |
| Silver | Correspondência e regras | Verificar cobertura, domínio e origem | Positivo e negativo | Cinco séries reconstruídas; rejeição de combinações inválidas | Cinco saídas e cinco validadores concluídos | Execuções, suíte test_saeb_semantica_silver.py e test_precisao_numerica.py | Aprovado |
| Gold | Projeção, grão e integridade referencial | Validar fatos e dimensões | Positivo e negativo | Dez tabelas, chaves e combinações válidas | Dez tabelas, validação de publicação concluída | validate-gold e manifestos | Aprovado |
| Pipeline | Executar e comparar | Repetibilidade binária | Positivo | Mesmos caminhos e hashes | 63/63 arquivos iguais entre quatro execuções | SHA-256 das Bronze/Silver e 10 verificações de cada manifesto Gold | Aprovado |
| Repositório | Suíte automatizada | Regressão e contratos | Positivo e negativo | Todos os testes aprovados | 178 testes e 228 subtestes aprovados; 18 avisos de dependências | pytest -q | Aprovado |
| Notebooks | 01 a 05 | Demonstração com dados reais | Positivo | Cinco execuções completas | Cinco concluídas | Outputs temporários com prefixos 01 a 05 | Aprovado |
| Power BI | Metadados e expressões | Comparar o modelo aberto com o DAX | Positivo | 30 nomes e expressões equivalentes | 30/30 após normalização de espaços | INFO.VIEW.MEASURES e arquivo DAX | Aprovado |
| Power BI | 12 contextos, todas as 30 medidas no cenário geral | Executar consultas no motor | Positivo e negativo | Valores, zeros e vazios conforme filtro | Execução concluída; exemplos abaixo | [Consultas](../powerbi/consultas_validacao_pos_banca.dax) e [resultados](evidencias_pos_banca/consultas_dax_resultados.json) | Aprovado nos recortes |
| Power BI | Interações de interface | Conferir navegação, foco, contraste e filtros | Manual | Demonstrar cada cenário final | Testes anteriores relatados pelo autor; revisão inspecionou os visuais e as capturas disponíveis | PBIX e figuras | Parcial |

O primeiro teste de contrato encontrou duas incompatibilidades de documentação sobre as 30 medidas. Foram atualizados a contagem esperada e o guia do modelo; a execução seguinte passou. Os 18 avisos de teste registram mudanças futuras de APIs e escolhas de motor de leitura do pandas. A tolerância implementada para a soma de aprovação, reprovação e abandono é 0,3 p.p. a partir de 100. A comparação independente do valor com a origem também valida a precisão, além desse controle de soma.

## Reexecuções e desempenho

| Execução full | Duração a partir do estado | Resultado |
|---|---:|---|
| 4383d6a0289b48609a4b95ffb9766c97 | 87,12 s | Concluída |
| 64e93fe476cb417f8de6fbeb1e0daf6d | 97,90 s | Concluída |
| 85a41820dcb84da3a5202631b82f25f2 | 147,00 s, tempo externo amostrado | Concluída |
| 49c6125678ad46a088509fc471bf4031 | 90,94 s, instrumentação por etapa | Concluída |

O terceiro comando foi medido de ponta a ponta, com amostragem a cada 0,5 segundo. O maior RSS somado observado do orquestrador e descendentes foi 1.092.001.792 bytes, cerca de 1,02 GiB. A soma pode contabilizar páginas compartilhadas e a amostragem pode perder picos. A cópia local da Raw ocupava 446.398.470 bytes no disco lógico, incluindo dois arquivos auxiliares fora do conjunto de 54; as saídas Parquet ocuparam 80.736.774 bytes na Bronze, 6.058.941 na Silver e 2.137.266 na Gold. Os tempos incluem preflight, processamento, validador e publicação local. Na quarta execução, os subprocessos somaram 0,50 s no preflight, 41,19 s na Bronze, 20,82 s na Silver e 13,77 s na Gold. A diferença para o tempo total inclui a preparação, publicação e demais operações do orquestrador. O tempo de aquisição pela internet não foi medido. [Estados, etapas e hashes das quatro execuções](evidencias_pos_banca/reproducao_parquets.json). As condições desses ensaios não sustentam um benchmark entre arquiteturas.

O HTTPS estrito do pacote de Rendimento 2007 falhou pela cadeia de certificados apresentada no ambiente. Para um segundo URL no mesmo servidor de downloads, curl/Schannel e requests observaram encerramento da conexão TLS. Não houve desativação da validação nem troca de hashes. O manifesto versionado registra os bytes de referência e a origem histórica. A prova de integridade binária depende da confiança nesse manifesto, a autenticação depende do canal, e a correção semântica depende de verificações da cobertura e do significado dos dados. As cópias anteriores testadas permitem execução local e recuperação da Gold, conforme a documentação existente.

## Auditorias de resultados

**Rendimento.** Arquivo TX RENDIMENTO UFS 2007.xls, aba REND. POR UF, célula O36, linha de origem 36 e coluna col_015. Bronze 78,3, Silver AC / 2007 / ANOS_INICIAIS / PUBLICA / APROVACAO / 78,3, Gold na fato de Rendimento. A consulta efetiva da medida Taxa de Aprovação nesse recorte retornou 78,3. A captura do cartão especificamente filtrado ficou em aberto.

**SAEB.** Compararam-se 108 pares, 27 por disciplina e etapa, com peso do número de presentes na escola e referência no agregado de UF de 2023. Correspondências após arredondar a duas casas: 0. Erro absoluto médio: 1,389714 ponto; mínimo: 0,034529; máximo: 6,150034. Por etapa e disciplina, as médias foram AI/LP 0,937030, AI/MT 1,010801, AF/LP 1,820663 e AF/MT 1,790360. Os extremos foram Ceará AF/LP (265,44 oficial, 265,474529 recálculo) e RS AF/MT (255,18 e 261,330034). A comparação não permite atribuição causal ou identificação do mecanismo de agregação responsável pela diferença. A planilha oficial continua sendo a fonte da série.

**PND.** De 1.087.359 registros originais, 327.253 ficaram fora pela presença e 966 com presença válida ficaram fora por completude quando a regra é apresentada na ordem presença → resultados completos. No caminho alternativo de conferência, 759.152 têm todos os resultados e 12 desses não atendem à presença. A população final é de 759.140 registros. As taxas variam por UF de aplicação e área. O [recálculo agregado](evidencias_pos_banca/recalculos_gold_saeb_pnd.md) apresenta os denominadores por agrupamento e suprime grupos em que excluídos ou mantidos sejam inferiores a 20. Comparar notas com a população original seria inválido para registros com resultados indisponíveis. A comparação de retenção é descritiva, sem imputação. Classificação pela NT_GER, sem inferência de pessoas únicas, residência ou aprovação em concurso.

**Power BI.** O PBIX consultado tem SHA-256 ECB67E544A76CCBF9FE9FA68A7398D0957B7264E7CF9FE2D8D3D743BBA496E5C. Dois CSVs recuperados de novembro continham 27 medidas; a conferência final usou a extração direta das 30 do modelo aberto no Power BI. A inspeção identificou a medida SAEB geral como dependência técnica do filtro de ano, e não como valor analítico nos gráficos. O recálculo independente coincidiu com os 30 resultados no cenário geral e com 65 resultados da PND em cinco contextos filtrados. O contraste de 12 cenários verificou SAEB comparável vazio quando etapa ou disciplina são múltiplas, vazios com zero/uma edição e porcentagens da PND com filtro de padrão. Em MG/Pedagogia, o filtro Básico alterou a contagem para 16.451, mas o percentual Básico permaneceu em 41,21% (denominador 39.917). Belo Horizonte em MG/Pedagogia retornou 4.830; a combinação com SP retornou vazio. A inspeção observou que as medidas fixas de LP/MT substituem filtro direto de disciplina, e que o filtro de etapa é intersectado por KEEPFILTERS. Os valores brutos de taxas históricas usam escala 0–100; as proporções PND usam 0–1. A comparação focou expressões, dependências, resultados e unidades. Detalhes de formato visual e interações adicionais continuam sujeitos à conferência no Desktop.

As quatro capturas versionadas do panorama, desempenho por UF, aprendizagem e fluxo e variação exibem configurações anteriores. O autor informou que preparará os arquivos para esta entrega. O TCC assinala a pendência sem apresentar as imagens anteriores como definitivas. A TDI nas 27 UFs e a distribuição geral da PND foram conferidas visual e numericamente. A captura de metodologia mostra o fluxo e o modelo dimensional. Sem novas capturas e validação visual completa, o PDF é uma versão compilada para conferência.

## Matriz dos apontamentos da banca

| Apontamento da banca | Situação anterior | Correção realizada | Arquivo ou seção | Evidência | Situação final |
|---|---|---|---|---|---|
| Paginação, impressão frente e verso e pré-textuais | Modelo frente e verso | Estrutura preservada e sumário recompilado | Preâmbulo | PDF, lista e sumário; impressão a confirmar com o curso | Parcialmente atendido |
| Figura 1: título e fonte | Título abaixo | Título acima no diagrama de ingestão | Metodologia | Figura 1 | Corrigido nesta revisão |
| Lista de siglas | Ausente | Ativada lista específica do TCC | Pré-textuais | PDF | Corrigido nesta revisão |
| Engenharia de Dados: ciclo, contratos, observabilidade e esquemas | Literatura ampliada | Controles e evolução de leiaute relacionados à implementação | Fundamentação | Contratos e manifesto | Corrigido nesta revisão |
| ETL/ELT e justificativa | Parcial | Destino analítico e papel da carga intermediária explicitados | Fundamentação | Fluxo em quatro camadas | Corrigido nesta revisão |
| Raw, qualidade sintática/semântica e reprodução | Conceitos próximos | Distinção operacional e limite de reprodução externa | Fundamentação e resultados | Execuções isoladas | Corrigido nesta revisão |
| Aditividade, grão, dimensões e Parquet | Grão introdutório | Constelação, medidas não aditivas e responsabilidades de armazenamento/modelo | Fundamentação | Modelo e contratos Gold | Corrigido nesta revisão |
| Visualização, interação, acessibilidade e leitura | Referência nova já integrada | Critérios articulados com inspeção e lacunas de interface | Fundamentação e Power BI | Regly e Souza e visuais | Parcialmente atendido |
| Fórmulas, unidades, populações e restrições | Explicação narrativa | Quadro com documentação oficial, mantendo cálculo SAEB como estatística publicada | Fundamentação | Nota IDEB, dicionário e notas PND | Corrigido nesta revisão |
| Ampliação dos correlatos e documentação da busca | Já ampliados na branch bibliográfica | Preservadas cinco fontes e comparação | Trabalhos Relacionados | Auditoria bibliográfica | Já atendido anteriormente |
| Explicitar desenvolvimento e avaliar DSR | Classificação aplicada, descritiva, quantitativa e documental | Etapas efetivamente realizadas mapeadas; adotar DSR retroativamente não descreve o estudo | Metodologia | Processo de desenvolvimento | Corrigido nesta revisão |
| Inventário, data, edição física e fim em 2023 | Manifesto detalhado | Síntese por indicador e justificativa do horizonte comum | Metodologia | Manifesto de 54 insumos | Corrigido nesta revisão |
| HTTPS, confiança e recuperação | HTTP estrito registrado | Diagnóstico e controles explicitados; falha TLS permaneceu | Metodologia | Tentativa de Rendimento 2007 | Parcialmente atendido |
| Rastreabilidade e independência de avaliador | Origem até Silver | Estendida até medida efetivamente consultada e indicada relação com visual | Resultados | 78,3 na fonte, camadas e DAX | Corrigido nesta revisão |
| Harmonização e comparabilidade temporal | Matriz de leiautes | Explicitados limites e mantidas regras; sinalização de todas as quebras nos visuais pendente | Metodologia | Matriz e ressalvas; SAEB 2007/2009 | Parcialmente atendido |
| IDEB por etapa e amostra oficial | Filtros disponíveis | Distinção entre estatística oficial e painel; amostra independente adicional em aberto | Metodologia e resultados | Validadores e filtros | Parcialmente atendido |
| SAEB: 108 médias e diferenças | Apenas correspondências | Média, máximo, mínimo, distribuição e exemplos recalculados | Resultados | Anexo de recálculos | Corrigido nesta revisão |
| Rendimento: taxas, denominadores e bordas | Controle no código | Denominador e tolerância documentados, suíte de precisão executada; caso de fronteira específico em aberto | Fundamentação e relatório | Validador Silver | Parcialmente atendido |
| TDI e média nacional | Ambiguidade de interpretação | Rótulo descritivo e ausência de denominadores compatíveis explicitados | Fundamentação e resultados | Gold sem pesos | Corrigido nesta revisão |
| PND: exclusões, área/UF e sensibilidade | Critérios descritos | Fluxo e taxas por grupos; sensibilidade de notas excluídas inviável | Resultados | Recálculo agregado | Corrigido nesta revisão |
| Relações UF/município e perda de identificador | Modelo e regra documentados | Filtros compatível/incompatível executados, projeção e limite explicados | Modelagem, resultados e DAX | 4.830 versus vazio | Corrigido nesta revisão |
| Fórmulas, filtros e médias por etapa | Parte corrigida no PBIX | 30 medidas conferidas, recortes e fórmulas documentados | Metodologia e Power BI | 12 consultas efetivas | Corrigido nesta revisão |
| Interações, contraste, navegação e usabilidade | Testes manuais relatados | Inspeção técnica parcial e consultas; pesquisa com usuários requer desenho próprio | Dashboards | Definição dos visuais e pendências | Parcialmente atendido |
| Matriz de testes, duração e logs | Totais históricos | Execuções datadas e matriz de situações | Relatório técnico | IDs, resultados e suíte | Corrigido nesta revisão |
| Ambiente, CPU, RAM e versão Power BI | Dados incompletos | Ambiente local identificado | Relatório técnico | Windows, CPU, RAM e Desktop | Corrigido nesta revisão |
| Limitações incorporadas ao painel | Avisos parciais | Seletor de etapa e aviso no scatter; demais interações da interface pendentes | Resultados e PBIX | Definição do visual | Parcialmente atendido |
| Benchmark, amostra e reprodução externa | Verificação anterior | Repetição em Windows e caracterização técnica; avaliação externa e comparação controlada futuras | Resultados e relatório | 63 hashes em quatro execuções | Parcialmente atendido |
| Panorama com métricas por etapa | Medidas corrigidas; imagem antiga | Quatro valores confirmados na Gold e modelo; captura pendente | Resultados, Figura 4 | DAX e Gold | Parcialmente atendido |
| Desempenho por UF, ordenação, regras de empate e ranking completo | Barras antigas na imagem | Separação e ordenação por Anos Finais confirmadas; ranking completo não foi inferido | Resultados, Figura 5 | Definição dos visuais | Parcialmente atendido |
| Aprendizagem e fluxo, associação e vínculo IDEB | Captura antiga | Dispersão comparável e recorte salvo confirmados; Pearson/Spearman extrapolariam a análise descritiva | Resultados, Figura 6 | PBIX; captura pendente | Parcialmente atendido |
| Variações, extremos, trajetória e sinais | Captura antiga | Desagregação, extremos, sinal e exemplo negativo; trajetória deve ser lida nas séries | Resultados, Figura 7 | Gold; captura pendente | Parcialmente atendido |
| TDI de sete ou 27 UFs, mediana e amplitudes | Imagem de 27 UFs e texto de sete | Texto e legenda corrigidos; estatística adicional por região não foi incorporada | Resultados, Figura 8 | 24,9%; −18,3 p.p.; 17,5%/32,3% | Parcialmente atendido |
| PND e interpretação dos três níveis | Níveis publicados | Mantidos e conferidos; detalhamento agregado e completude documentados | Resultados, Figura 9 | Gold, PBIX e tira de percentuais | Corrigido nesta revisão |
| Discussão dos resultados e hipóteses | Discussão breve | Relacionada a dois correlatos e aos limites descritivos | Resultados | Branco et al. e Sousa | Corrigido nesta revisão |
| Conclusão e objetivos com ressalvas | Sem quadro | Objetivos (a) a (f) ligados a evidência e limitação | Conclusão | Tabela de objetivos | Corrigido nesta revisão |
| Citações parentéticas, caixa e et al. | Pacote antigo | Adaptada a capitalização; itálico e sintaxe de múltiplos autores requerem revisão editorial complementar | LaTeX | PDF e BibTeX | Parcialmente atendido |
| Autor institucional e sufixos | Duas formas do Inep | Uma entrada de autor institucional e sufixos recompilados | BibTeX | Chaves e PDF | Corrigido nesta revisão |
| Repetição do autor, URLs e datas | Estilo anterior | Removida omissão do autor e delimitadores angulares dos URLs, conferidas URLs selecionadas e registradas datas reais novas | LaTeX e BibTeX | Bibliografia compilada | Parcialmente atendido |
| Sobrenomes e responsabilidade institucional | Dias Júnior reduzido na saída | Proteção do sobrenome composto e revisão de nomes selecionados | BibTeX | Saída compilada | Parcialmente atendido |
| Títulos, siglas e destaque tipográfico | Estilo do pacote | Conferência parcial dos títulos e preservação de destaque | BibTeX | PDF | Parcialmente atendido |
| Moreno/Oliveira, Andrade/Andrade e Dias et al. | Metadados incompletos | Registro editorial, URL, DOI e dados disponíveis conferidos; volume de Moreno e Oliveira não confirmado | BibTeX | Páginas editoriais | Parcialmente atendido |
| Soares e Ilha/Moreira Junior | DOI registrado | Identificação de SciELO Preprints preservada; eventual versão posterior e rechecagem do DOI de Soares permanecem abertas | BibTeX | Arquivos locais | Parcialmente atendido |
| Trabalhos acadêmicos e repositórios | Campos desiguais | Tipos existentes preservados; conferência integral de todos os repositórios permanece aberta | BibTeX | Arquivos de referência locais | Parcialmente atendido |
| Livros clássicos e DOI | Entradas identificáveis | Mantidas sem inventar DOI | BibTeX | Gil, Prodanov/Freitas, Kimball/Ross, Loh | Já atendido anteriormente |
| Citações diretas e localizadores | Notas da PND precisas | Localizadores das fórmulas oficiais preservados; revisão de todas as citações diretas permanece aberta | Fundamentação | Documentos Inep | Parcialmente atendido |
| Auditoria cruzada | Parcial | 32 chaves citadas, sem chave ausente, ociosa ou duplicada | LaTeX e BibTeX | Conferência automática e compilação | Corrigido nesta revisão |
| Figuras, tabelas, listas e sumário | Texto e imagens divergentes | Revisados títulos, legenda da TDI, listas e referências; pendem quatro imagens | Metodologia e resultados | PDF compilado | Parcialmente atendido |
| Margens, folha de aprovação e normalização institucional | Modelo existente | Mantida estrutura; confirmação das regras específicas de Ituiutaba em aberto | Pré-textuais e classe | Modelo de origem e guias institucionais | Parcialmente atendido |
| Teste formal de usabilidade com participantes | Sem protocolo | Requer coleta específica e participação de usuários | Conclusão | Delimitação do estudo | Trabalho futuro |
| Correlações estatísticas e novas populações | Análise descritiva | Preservado o recorte; Pearson/Spearman e novos denominadores mudariam o objeto | Resultados e metodologia | Delimitação do TCC | Não aplicável ao escopo |

As sete prioridades do parecer estão distribuídas pelas linhas acima. As dez perguntas sugeridas são respondidas pelas seções de metodologia, resultados, detalhamento técnico e conclusão: integridade e semântica, percurso de uma célula, agregação SAEB, comparação por etapa, recorte temporal, mudança de leiaute, HTTP, completude PND, testes DAX e contribuição do pipeline.

## Auditoria da compilação

O [PDF do TCC](../output/pdf/Template_TCC_UEMG_pos_banca_final.pdf) tem 109 páginas. O [relatório resumido](RELATORIO_RESUMIDO_CORRECOES_POS_BANCA.pdf) tem duas. A compilação estabilizou sumário, listas, referências e citações. Não houve citações ou referências cruzadas indefinidas. Permanecem avisos do modelo de capa, substituição de fontes em versalete e um excesso horizontal de aproximadamente 2 pt no sumário. A inspeção da capa confirmou que título, identificação institucional e local/ano estão visíveis. As quatro marcações de captura pendente são intencionais.

A matriz tem 50 itens, sendo 22 corrigidos nesta revisão, dois atendidos anteriormente, 24 parcialmente atendidos, um para trabalho futuro e um fora do escopo.

## Pendências de fechamento

Inserir as quatro capturas definitivas prometidas pelo autor, confirmar o estado dos filtros e recompilar. Completar a revisão de metadados e normalização indicada na matriz e confirmar o exemplar defendido e as instruções específicas de entrega e impressão. A auditoria de dezembro ampliou a evidência de repetibilidade local e do modelo semântico. A reprodução por terceiro e a avaliação formal de usabilidade continuam em aberto.
