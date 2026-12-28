from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import dados

APP = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture(scope="module")
def df():
    return dados.carregar()


def abrir():
    app = AppTest.from_file(APP, default_timeout=60).run()
    assert not app.exception
    return app


def test_categorias_padronizadas(df):
    assert set(df["senioridade"]) == set(dados.ORDEM_SENIORIDADE)
    assert "Freelancer" in set(df["contrato"])
    assert "Frelancer" not in set(df["contrato"])


def test_ranking_ignora_cargo_com_poucos_registros():
    df = pd.DataFrame({"cargo": ["Raro"] + ["Comum"] * 30, "usd": [900_000] + [100_000] * 30})
    assert dados.cargos_mais_bem_pagos(df)["cargo"].tolist() == ["Comum"]


def test_mediana_por_pais_exige_minimo_de_registros():
    df = pd.DataFrame(
        {"cargo": ["X"] * 6, "residencia_iso3": ["BRA"] * 5 + ["USA"], "usd": [1, 2, 3, 4, 5, 99]}
    )
    resultado = dados.mediana_por_pais(df, "X")
    assert resultado["residencia_iso3"].tolist() == ["BRA"]
    assert resultado["mediana"].tolist() == [3]


def test_app_abre_com_todos_os_registros(df):
    app = abrir()
    assert app.metric[2].value == f"{len(df):,}"


@pytest.mark.parametrize("coluna", ["ano", "senioridade", "contrato", "tamanho_empresa"])
def test_filtro_vazio_avisa_em_vez_de_quebrar(coluna):
    app = abrir()
    app.multiselect(key=coluna).set_value([]).run()
    assert not app.exception
    assert "Nenhum registro" in app.warning[0].value


def test_filtro_com_poucos_registros_nao_quebra():
    app = abrir()
    app.multiselect(key="ano").set_value([2020])
    app.multiselect(key="contrato").set_value(["Freelancer"]).run()
    assert not app.exception
