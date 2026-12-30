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
    assert set(df["tamanho_empresa"]) == set(dados.ORDEM_TAMANHO)
    assert "Freelancer" in set(df["contrato"])
    assert "Frelancer" not in set(df["contrato"])


def test_todo_registro_tem_pais_com_nome(df):
    assert not df.isna().any().any()
    assert {"Brasil", "Estados Unidos", "Kosovo"} <= set(df["pais"])
    assert (df["pais"].str.len() > 2).all()


def test_lista_vazia_nao_filtra(df):
    assert len(dados.filtrar(df, {"ano": []})) == len(df)
    assert set(dados.filtrar(df, {"ano": [2020]})["ano"]) == {2020}


def test_faixas_ignoram_grupo_com_poucos_registros():
    df = pd.DataFrame({"cargo": ["Raro"] + ["Comum"] * 30, "usd": [900_000] + [100_000] * 30})
    assert dados.faixas(df, "cargo", 30)["cargo"].tolist() == ["Comum"]


def test_faixas_calculam_quartis():
    df = pd.DataFrame({"pais": ["X"] * 5, "usd": [10, 20, 30, 40, 50]})
    linha = dados.faixas(df, "pais", 5).iloc[0]
    assert (linha["q25"], linha["mediana"], linha["q75"]) == (20, 30, 40)


def test_destaque_entra_mesmo_fora_do_topo():
    grupos = pd.DataFrame({"pais": ["A", "B", "C"], "mediana": [3, 2, 1]})
    assert dados.topo_com_destaque(grupos, "pais", "C", 2)["pais"].tolist() == ["A", "B", "C"]
    assert dados.topo_com_destaque(grupos, "pais", "A", 2)["pais"].tolist() == ["A", "B"]
    assert dados.topo_com_destaque(grupos, "pais", "Z", 2)["pais"].tolist() == ["A", "B"]


def test_posicao_do_salario():
    df = pd.DataFrame({"usd": [10, 20, 30, 40]})
    assert dados.posicao(df, 30) == 0.5
    assert dados.posicao(df, 5) == 0


def test_numeros_no_formato_brasileiro():
    assert dados.formatar(146_206) == "US$ 146 mil"
    assert dados.inteiro(133_339) == "133.339"


def test_app_abre_com_todos_os_registros(df):
    app = abrir()
    assert dados.formatar(df["usd"].median()) in app.header[0].value
    assert dados.inteiro(len(df)) in app.markdown[0].value


def test_cargo_e_pais_mudam_a_resposta(df):
    app = abrir()
    app.selectbox(key="cargo").set_value("Data Scientist")
    app.selectbox(key="pais").set_value("Brasil").run()
    assert not app.exception
    esperado = df[(df["cargo"] == "Data Scientist") & (df["pais"] == "Brasil")]["usd"].median()
    valor = dados.formatar(esperado)
    assert app.header[0].value == f"Brasil: Data Scientist ganha {valor} por ano"


def test_comparar_salario():
    app = abrir()
    app.number_input(key="salario").set_value(60_000).run()
    assert not app.exception
    assert any("Você ganha mais que" in m.value for m in app.markdown)


def test_combinacao_sem_registros_avisa_em_vez_de_quebrar():
    app = abrir()
    app.selectbox(key="pais").set_value("Kosovo")
    app.selectbox(key="cargo").set_value("Data Scientist").run()
    assert not app.exception
    assert "Nenhum registro" in app.warning[0].value


def test_todo_pais_abre_sem_erro(df):
    app = abrir()
    for pais in ("Kosovo", "Brasil", "Estados Unidos"):
        app.selectbox(key="pais").set_value(pais).run()
        assert not app.exception
