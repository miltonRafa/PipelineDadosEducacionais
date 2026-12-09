# Recálculos com os dados locais

```text
SAEB 2023: erros absolutos em pontos
         size       min      mean    median       max
METRICA
AF_LP      27  0.034529  1.820663  1.707079  4.972034
AF_MT      27  0.051592  1.790360  1.615971  6.150034
AI_LP      27  0.064896  0.937030  0.724530  3.827187
AI_MT      27  0.106899  1.010801  0.775043  3.907593
size    108.000000
min       0.034529
mean      1.389714
max       6.150034
Name: DIF_ABS, dtype: float64
Correspondências a duas casas: 0
UF METRICA  OFICIAL  CALCULADO  DIFERENCA  DIF_ABS  BATE_2_DECIMAIS  ESCOLAS  PRESENTES
CE   AF_LP   265.44 265.474529   0.034529 0.034529            False     1872   103862.0
RS   AF_MT   255.18 261.330034   6.150034 6.150034            False     2101    62975.0

SAEB: panorama e recortes por UF, etapa, disciplina e ano
ETAPA          DISCIPLINA
ANOS_FINAIS    LP            240.590247
               MT            243.016914
ANOS_INICIAIS  LP              190.2107
               MT            203.480741
Name: PROFICIENCIA, dtype: Float64
ETAPA          DISCIPLINA
ANOS_FINAIS    LP            242.505
               MT             250.29
ANOS_INICIAIS  LP            193.015
               MT            211.255
Name: PROFICIENCIA, dtype: Float64
('AC', 'ANOS_FINAIS', 'LP') 2007: 223.8 2023: 251.93 diferença: 28.13
('AC', 'ANOS_FINAIS', 'MT') 2007: 232.48 2023: 246.69 diferença: 14.21
('AC', 'ANOS_INICIAIS', 'LP') 2007: 170.3 2023: 207.22 diferença: 36.92
('AC', 'ANOS_INICIAIS', 'MT') 2007: 181.67 2023: 216.22 diferença: 34.55
('MG', 'ANOS_FINAIS', 'LP') 2007: 236.4 2023: 253.43 diferença: 17.03
('MG', 'ANOS_FINAIS', 'MT') 2007: 251.51 2023: 250.43 diferença: -1.08
('MG', 'ANOS_INICIAIS', 'LP') 2007: 178.13 2023: 213.23 diferença: 35.1
('MG', 'ANOS_INICIAIS', 'MT') 2007: 197.67 2023: 224.05 diferença: 26.38
Menor variação: ('MS', 'ANOS_FINAIS', 'MT') -5.069999999999993

Rendimento por indicador: INDICADOR
ABANDONO      2.993246
APROVACAO     87.47244
REPROVACAO    9.534314
Name: VALOR, dtype: Float64
Aprovação AC 2007: 78.3
TDI: 24.905119825708063 2007: 34.37222222222222 2023: 16.025925925925925 diferença: -18.346296296296295
ETAPA
ANOS_FINAIS      32.269935
ANOS_INICIAIS    17.540305
Name: TDI, dtype: Float64
IDEB: 4.495473251028807

PND: fluxo de registros {'raw': 1087359, 'presentes': 760106, 'completos': 759152, 'elegiveis': 759140, 'excluidos_sem_cinco_resultados': 328207, 'completos_fora_presenca': 12}

Exclusões por SG_UF_MUNICIPIO_PROVA:                          size    sum      mean
SG_UF_MUNICIPIO_PROVA
AC                       5992   2236  0.373164
AL                      20260   4678  0.230898
AM                      17573   5953  0.338758
AP                       7437   2074  0.278876
BA                      55442  14849  0.267829
CE                      55550  12138  0.218506
DF                      18768   6573  0.350224
ES                      31289   9630  0.307776
GO                      25971   8651  0.333102
MA                      37526   9801  0.261179
MG                      97149  32245  0.331913
MS                      24991   8214  0.328678
MT                      25351   8073  0.318449
PA                      66833  16798  0.251343
PB                      19349   6356  0.328492
PE                      46385  12912  0.278366
PI                      28354   7542  0.265994
PR                      39741  13637  0.343147
RJ                      72258  24964  0.345484
RN                      31375   6727  0.214406
RO                      12581   3166  0.251649
RR                       5632   1718  0.305043
RS                      27114   8804  0.324703
SC                      33622  10533  0.313277
SE                      19335   4534  0.234497
SP                     254001  82774  0.325881
TO                       7480   2639  0.352807

Exclusões por CO_GRUPO:             size     sum      mean
CO_GRUPO
702        72527   22186  0.305900
904        73183   21594  0.295069
905        25518    7866  0.308253
906         8574    2604  0.303709
1402       14565    3999  0.274562
1502       20191    5570  0.275865
1602       59730   16993  0.284497
2001      560575  168049  0.299780
2402       65813   19390  0.294623
2501       24511    8212  0.335033
3002       43952   12174  0.276984
3202       12084    3942  0.326216
3502       65911   21820  0.331052
4005        4239    1723  0.406464
4301        6522    2191  0.335940
5402       11897    3920  0.329495
6407       17567    5986  0.340753
Total 759140 {'BASICO': 309425, 'ABAIXO_DO_BASICO': 265915, 'ADEQUADO': 183800} {'BASICO': 40.7599, 'ABAIXO_DO_BASICO': 35.0285, 'ADEQUADO': 24.2116}
{'NT_OBJ': 57.52819163790606, 'NT_DIS': 5.656902876939695, 'NT_GER': 57.33635906420423, 'QT_ACERTOS': 41.97557762731512}
MG 64904 {'BASICO': 26412, 'ABAIXO_DO_BASICO': 23600, 'ADEQUADO': 14892} {'BASICO': 40.6939, 'ABAIXO_DO_BASICO': 36.3614, 'ADEQUADO': 22.9447}
{'NT_OBJ': 57.01435658819179, 'NT_DIS': 5.589143196105017, 'NT_GER': 56.789771662763464, 'QT_ACERTOS': 41.34936213484531}
MG Pedagogia 39917 {'BASICO': 16451, 'ABAIXO_DO_BASICO': 15683, 'ADEQUADO': 7783} {'BASICO': 41.213, 'ABAIXO_DO_BASICO': 39.289, 'ADEQUADO': 19.498}
{'NT_OBJ': 56.00124257835008, 'NT_DIS': 5.202877220231981, 'NT_GER': 55.20674850314402, 'QT_ACERTOS': 40.201367838264396}
Belo Horizonte MG Pedagogia 4830 {'BASICO': 2016, 'ADEQUADO': 1614, 'ABAIXO_DO_BASICO': 1200} {'BASICO': 41.7391, 'ADEQUADO': 33.4161, 'ABAIXO_DO_BASICO': 24.8447}
{'NT_OBJ': 62.7963768115942, 'NT_DIS': 5.901138716356107, 'NT_GER': 62.03937888198757, 'QT_ACERTOS': 44.915942028985505}
Belo Horizonte SP sem registros
```
