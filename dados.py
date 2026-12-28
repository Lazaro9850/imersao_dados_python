"""Leitura e cálculos do dashboard, separados da interface para serem testáveis."""

from pathlib import Path

import pandas as pd

ARQUIVO = Path(__file__).parent / "dataframe_dados.csv"

ORDEM_SENIORIDADE = ["Junior", "Pleno", "Senior", "Executivo"]

COLUNAS = {
    "ano_de_trabalho": "ano",
    "nivel_de_experiencia": "senioridade",
    "tipo_de_emprego": "contrato",
    "moeda_do_salario": "moeda",
    "residencia_do_empregado": "residencia",
    "taxa_remota": "modalidade",
    "localizacao_da_empresa": "pais_empresa",
    "tamanho_da_empresa": "tamanho_empresa",
}


def carregar(arquivo=ARQUIVO) -> pd.DataFrame:
    """Lê o CSV do repositório e padroniza nomes de colunas e categorias."""
    df = pd.read_csv(arquivo).rename(columns=COLUNAS)
    df["contrato"] = df["contrato"].replace(
        {"Frelancer": "Freelancer", "Meio Periodo": "Meio Período"}
    )
    return df


def filtrar(df: pd.DataFrame, filtros: dict[str, list]) -> pd.DataFrame:
    """Mantém as linhas cujos valores estão nas listas de cada coluna."""
    for coluna, valores in filtros.items():
        df = df[df[coluna].isin(valores)]
    return df


def resumo(df: pd.DataFrame) -> dict:
    """Indicadores principais. Só faz sentido com pelo menos um registro."""
    return {
        "mediana": df["usd"].median(),
        "media": df["usd"].mean(),
        "registros": len(df),
        "cargo_mais_frequente": df["cargo"].mode()[0],
    }


def cargos_mais_bem_pagos(
    df: pd.DataFrame, minimo_registros: int = 30, quantidade: int = 10
) -> pd.DataFrame:
    """Cargos com maior mediana salarial.

    Exige um mínimo de registros para que um único salário fora da curva
    não coloque um cargo raro no topo.
    """
    grupos = df.groupby("cargo")["usd"].agg(mediana="median", registros="size")
    grupos = grupos[grupos["registros"] >= minimo_registros]
    return grupos.nlargest(quantidade, "mediana").reset_index()


def mediana_por_pais(
    df: pd.DataFrame, cargo: str, minimo_registros: int = 5
) -> pd.DataFrame:
    """Mediana salarial de um cargo em cada país de residência."""
    grupos = (
        df[df["cargo"] == cargo]
        .groupby("residencia_iso3")["usd"]
        .agg(mediana="median", registros="size")
    )
    return grupos[grupos["registros"] >= minimo_registros].reset_index()


def evolucao_por_senioridade(df: pd.DataFrame) -> pd.DataFrame:
    """Mediana salarial por ano e nível de senioridade."""
    return (
        df.groupby(["ano", "senioridade"])["usd"]
        .agg(mediana="median", registros="size")
        .reset_index()
    )
