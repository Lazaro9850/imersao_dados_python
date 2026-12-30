"""Leitura e cálculos do dashboard, separados da interface para serem testáveis."""

from pathlib import Path

import pandas as pd
from babel import Locale

ARQUIVO = Path(__file__).parent / "dataframe_dados.csv"

ORDEM_SENIORIDADE = ["Júnior", "Pleno", "Sênior", "Executivo"]
ORDEM_TAMANHO = ["Pequena", "Média", "Grande"]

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

CORRECOES = {
    "senioridade": {"Junior": "Júnior", "Senior": "Sênior"},
    "contrato": {"Frelancer": "Freelancer", "Meio Periodo": "Meio Período"},
}


def carregar(arquivo=ARQUIVO) -> pd.DataFrame:
    """Lê o CSV do repositório e padroniza colunas, categorias e nomes de países."""
    # "NA" é a sigla da Namíbia: sem keep_default_na=False o pandas leria como vazio.
    df = pd.read_csv(arquivo, keep_default_na=False).rename(columns=COLUNAS).replace(CORRECOES)
    nomes = Locale("pt", "BR").territories
    # O nome sai da sigla de duas letras porque o código de três falta no Kosovo.
    df["pais"] = df["residencia"].map(lambda sigla: nomes.get(sigla, sigla))
    return df.drop(columns="residencia_iso3")


def filtrar(df: pd.DataFrame, filtros: dict[str, list]) -> pd.DataFrame:
    """Mantém as linhas escolhidas em cada coluna. Lista vazia não filtra nada."""
    for coluna, valores in filtros.items():
        if valores:
            df = df[df[coluna].isin(valores)]
    return df


def resumo(df: pd.DataFrame) -> dict:
    """Indicadores principais. Só faz sentido com pelo menos um registro."""
    q25, mediana, q75 = df["usd"].quantile([0.25, 0.5, 0.75])
    return {
        "q25": q25,
        "mediana": mediana,
        "q75": q75,
        "media": df["usd"].mean(),
        "registros": len(df),
    }


def faixas(df: pd.DataFrame, coluna: str, minimo_registros: int) -> pd.DataFrame:
    """Mediana e faixa central (do 25% ao 75%) de cada grupo, da maior para a menor.

    Exige um mínimo de registros para que um único salário fora da curva
    não coloque um grupo raro no topo.
    """
    grupos = df.groupby(coluna)["usd"].agg(
        q25=lambda s: s.quantile(0.25),
        mediana="median",
        q75=lambda s: s.quantile(0.75),
        registros="size",
    )
    grupos = grupos[grupos["registros"] >= minimo_registros]
    return grupos.sort_values("mediana", ascending=False).reset_index()


def topo_com_destaque(grupos: pd.DataFrame, coluna: str, destaque: str | None, quantidade: int):
    """Os primeiros da lista e, se ficou de fora, também o grupo em destaque."""
    topo = grupos.head(quantidade)
    if destaque and destaque not in set(topo[coluna]):
        topo = pd.concat([topo, grupos[grupos[coluna] == destaque]])
    return topo


def evolucao_por_senioridade(df: pd.DataFrame, minimo_registros: int = 10) -> pd.DataFrame:
    """Mediana salarial por ano e nível, sem os anos com poucos registros."""
    grupos = (
        df.groupby(["ano", "senioridade"])["usd"]
        .agg(mediana="median", registros="size")
        .reset_index()
    )
    return grupos[grupos["registros"] >= minimo_registros]


def posicao(df: pd.DataFrame, salario: float) -> float:
    """Parte dos registros (de 0 a 1) com salário menor que o informado."""
    return float((df["usd"] < salario).mean())


def formatar(valor: float) -> str:
    """Salário no formato brasileiro, arredondado para mil dólares."""
    return f"US$ {valor / 1000:.0f} mil"


def inteiro(valor: int) -> str:
    """Número inteiro com ponto separando os milhares."""
    return f"{valor:,}".replace(",", ".")
