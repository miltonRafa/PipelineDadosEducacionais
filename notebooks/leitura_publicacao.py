"""Leitura das camadas de uma mesma publicação pelos notebooks demonstrativos."""
from pathlib import Path

import pandas as pd

from src import publicacao


def ler_camadas(raiz: Path, indicador: str):
    """Carrega uma amostra Bronze (a tabela toda na PND), Silver e Gold."""
    gold_dir = raiz / "data/gold"
    manifesto = gold_dir / "publicacao.json"
    orientar = "Prepare a Raw e execute python src/pipeline.py full na raiz do projeto."
    with publicacao.execution_lock(raiz):
        if not manifesto.is_file():
            raise FileNotFoundError(f"Publicação Gold ausente. {orientar}")
        registro = publicacao.read_json(manifesto)
        identificador = registro["id"]
        if (not isinstance(identificador, str) or len(identificador) != 32
                or any(c not in "0123456789abcdef" for c in identificador)):
            raise ValueError("Identificador inválido no manifesto Gold.")
        execucao = raiz / "data/execucoes" / identificador
        if (registro.get("estado") != "concluida" or
                publicacao.read_json(execucao / "publicacao.json") != registro or
                publicacao.read_json(execucao / "estado.json").get("estado") != "concluida"):
            raise RuntimeError(f"Publicação sem execução concluída correspondente. {orientar}")

        base = execucao / "trabalho/data"
        raw = base / "raw" / indicador
        bronze = base / "bronze" / indicador
        periodo = "2025" if indicador == "pnd" else "2007_2023"
        silver = base / "silver" / indicador / f"{indicador}_{periodo}.parquet"
        fato = f"fatos/fato_{indicador}.parquet"
        gold = gold_dir / fato
        arquivos_bronze = sorted(bronze.glob("*.parquet"))
        amostras = [p for p in arquivos_bronze if "resultados_uf" not in p.name]
        if not (raw.is_dir() and amostras and silver.is_file() and gold.is_file()):
            raise FileNotFoundError(f"Camadas incompletas em {execucao} ou {gold_dir}. {orientar}")
        if publicacao.digest(gold) != registro["arquivos"].get(fato):
            raise RuntimeError(f"A fato {gold.name} diverge do manifesto da publicação.")
        inventario = pd.DataFrame({
            "camada": ["Raw", "Bronze", "Silver", "Gold"],
            "arquivos": [sum(p.is_file() for p in raw.rglob("*")), len(arquivos_bronze), 1, 1],
            "destino": [str(p) for p in (raw, bronze, silver, gold)],
        })
        print(f"Publicação {identificador} | Bronze exibida: {amostras[0].name}")
        return inventario, pd.read_parquet(amostras[0]), pd.read_parquet(silver), pd.read_parquet(gold)
