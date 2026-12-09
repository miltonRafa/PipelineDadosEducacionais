"""Recálculos independentes dos recortes pós-banca com os dados locais."""
import json
from pathlib import Path

import pandas as pd

from src.silver.saeb import comparar_saeb_2023_oficial_bronze as saeb_2023


def fato(nome):
    return pd.read_parquet(Path("data/gold/fatos") / f"fato_{nome}.parquet")


def auditar_saeb():
    manifesto = Path("data/gold/publicacao.json")
    publicacao = json.loads(manifesto.read_text(encoding="utf-8"))
    bronze = (Path("data/execucoes") / publicacao["id"] / "trabalho"
              / saeb_2023.BRONZE_2023)
    comparacao = saeb_2023.comparar(
        saeb_2023.carregar_oficial(),
        saeb_2023.calcular_candidato(saeb_2023.carregar_bronze(bronze)),
    )
    print("SAEB 2023: erros absolutos em pontos")
    print(comparacao.groupby("METRICA")["DIF_ABS"].agg(["size", "min", "mean", "median", "max"]))
    print(comparacao["DIF_ABS"].agg(["size", "min", "mean", "max"]))
    print("Correspondências a duas casas:", comparacao["BATE_2_DECIMAIS"].sum())
    extremos = [comparacao["DIF_ABS"].idxmin(), comparacao["DIF_ABS"].idxmax()]
    print(comparacao.loc[extremos].to_string(index=False))

    saeb = fato("saeb")
    print("\nSAEB: panorama e recortes por UF, etapa, disciplina e ano")
    print(saeb.groupby(["ETAPA", "DISCIPLINA"])["PROFICIENCIA"].mean())
    print(saeb.query("UF in ['AC', 'MG'] and ANO == 2011").groupby(
        ["ETAPA", "DISCIPLINA"])["PROFICIENCIA"].mean())
    anuais = saeb.groupby(["UF", "ETAPA", "DISCIPLINA", "ANO"])["PROFICIENCIA"].mean()
    extremos = anuais.unstack("ANO")
    variacao = extremos[2023] - extremos[2007]
    for key, value in variacao.loc[["AC", "MG"]].items():
        linha = extremos.loc[key]
        print(key, "2007:", linha[2007], "2023:", linha[2023], "diferença:", round(value, 4))
    print("Menor variação:", variacao.idxmin(), variacao.min())


def auditar_historicos():
    rendimento = fato("rendimento")
    print("\nRendimento por indicador:", rendimento.groupby("INDICADOR")["VALOR"].mean())
    print("Aprovação AC 2007:", rendimento.query(
        "ANO==2007 and UF=='AC' and ETAPA=='ANOS_INICIAIS' and INDICADOR=='APROVACAO'"
    )["VALOR"].mean())
    tdi = fato("tdi")
    anuais = tdi.groupby("ANO")["TDI"].mean()
    print("TDI:", tdi["TDI"].mean(), "2007:", anuais[2007], "2023:", anuais[2023],
          "diferença:", anuais[2023] - anuais[2007])
    print(tdi.groupby("ETAPA")["TDI"].mean())
    print("IDEB:", fato("ideb")["IDEB"].mean())


def auditar_pnd():
    raw = pd.read_csv(
        "data/raw/pnd/microdados2025_pnd_arq1.txt", sep=";", decimal=",",
        usecols=["TP_PRES", "CO_GRUPO", "SG_UF_MUNICIPIO_PROVA", "PROFICIENCIA",
                 "NT_OBJ", "NT_DIS", "NT_GER", "QT_ACERTOS"], low_memory=False,
    )
    notas = raw[["PROFICIENCIA", "NT_OBJ", "NT_DIS", "NT_GER", "QT_ACERTOS"]]
    completos = notas.notna().all(axis=1)
    presentes = raw["TP_PRES"].eq(555)
    elegiveis = completos & presentes
    print("\nPND: fluxo de registros", dict(raw=len(raw), presentes=int(presentes.sum()),
          completos=int(completos.sum()), elegiveis=int(elegiveis.sum()),
          excluidos_sem_cinco_resultados=int((~completos).sum()),
          completos_fora_presenca=int((completos & ~presentes).sum())))
    for coluna in ["SG_UF_MUNICIPIO_PROVA", "CO_GRUPO"]:
        grupos = (~elegiveis).groupby(raw[coluna], dropna=False).agg(["size", "sum", "mean"])
        # Suprimir também complementos pequenos para evitar dedução por diferença.
        grupos = grupos[(grupos["sum"] >= 20) & (grupos["size"] - grupos["sum"] >= 20)]
        print(f"\nExclusões por {coluna}:", grupos.to_string())
    pnd = fato("pnd")
    for nome, recorte in {
        "Total": pnd,
        "MG": pnd.query("UF_PROVA == 'MG'"),
        "MG Pedagogia": pnd.query("UF_PROVA == 'MG' and CO_GRUPO == 2001"),
        "Belo Horizonte MG Pedagogia": pnd.query(
            "UF_PROVA == 'MG' and CO_MUNICIPIO_PROVA == 3106200 and CO_GRUPO == 2001"
        ),
        "Belo Horizonte SP": pnd.query("UF_PROVA == 'SP' and CO_MUNICIPIO_PROVA == 3106200"),
    }.items():
        if recorte.empty:
            print(nome, "sem registros")
            continue
        counts = recorte["PADRAO_DESEMPENHO"].value_counts()
        print(nome, len(recorte), counts.to_dict(), (100 * counts / len(recorte)).round(4).to_dict())
        print(recorte[["NT_OBJ", "NT_DIS", "NT_GER", "QT_ACERTOS"]].mean().to_dict())


if __name__ == "__main__":
    auditar_saeb()
    auditar_historicos()
    auditar_pnd()
