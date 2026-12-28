import plotly.express as px
import streamlit as st

import dados

st.set_page_config(
    page_title="Salários na Área de Dados",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def carregar_dados():
    return dados.carregar()


def mostrar(grafico):
    grafico.update_layout(margin={"l": 0, "r": 0, "t": 50, "b": 0})
    st.plotly_chart(grafico, width="stretch")


df = carregar_dados()

# --- Filtros ---
st.sidebar.header("🔍 Filtros")


def filtro(rotulo, coluna, opcoes=None):
    opcoes = opcoes or sorted(df[coluna].unique())
    return st.sidebar.multiselect(rotulo, opcoes, default=opcoes, key=coluna)


filtros = {
    "ano": filtro("Ano", "ano"),
    "senioridade": filtro("Senioridade", "senioridade", dados.ORDEM_SENIORIDADE),
    "contrato": filtro("Tipo de contrato", "contrato"),
    "tamanho_empresa": filtro(
        "Tamanho da empresa", "tamanho_empresa", ["Pequena", "Média", "Grande"]
    ),
}
df_filtrado = dados.filtrar(df, filtros)

# --- Cabeçalho ---
st.title("📊 Salários na Área de Dados")
st.markdown(
    "Salários anuais em dólar, de 2020 a 2025. "
    "Use os filtros à esquerda para refinar a análise."
)

if df_filtrado.empty:
    st.warning("Nenhum registro com esses filtros. Selecione ao menos uma opção em cada um.")
    st.stop()

# --- Indicadores ---
indicadores = dados.resumo(df_filtrado)
col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Salário mediano",
    f"${indicadores['mediana']:,.0f}",
    help="Metade dos registros ganha mais e metade ganha menos. "
    "Sofre menos influência de salários extremos do que a média.",
)
col2.metric("Salário médio", f"${indicadores['media']:,.0f}")
col3.metric("Registros", f"{indicadores['registros']:,}")
col4.metric("Cargo mais frequente", indicadores["cargo_mais_frequente"])

st.divider()

# --- Gráficos ---
esquerda, direita = st.columns(2)

with esquerda:
    ranking = dados.cargos_mais_bem_pagos(df_filtrado)
    if ranking.empty:
        st.info("Nenhum cargo tem 30 registros ou mais com esses filtros.")
    else:
        grafico = px.bar(
            ranking,
            x="mediana",
            y="cargo",
            orientation="h",
            title="Cargos mais bem pagos (mínimo de 30 registros)",
            labels={"mediana": "Mediana anual (USD)", "cargo": "", "registros": "Registros"},
            hover_data=["registros"],
        )
        grafico.update_yaxes(categoryorder="total ascending")
        mostrar(grafico)

with direita:
    # Corta o 1% mais alto só no desenho, para a cauda longa não achatar o gráfico.
    limite = df_filtrado["usd"].quantile(0.99)
    grafico = px.histogram(
        df_filtrado[df_filtrado["usd"] <= limite],
        x="usd",
        nbins=40,
        title="Distribuição dos salários (sem o 1% mais alto)",
        labels={"usd": "Salário anual (USD)"},
    )
    grafico.update_yaxes(title="Registros")
    mostrar(grafico)

esquerda, direita = st.columns(2)

with esquerda:
    grafico = px.line(
        dados.evolucao_por_senioridade(df_filtrado),
        x="ano",
        y="mediana",
        color="senioridade",
        markers=True,
        category_orders={"senioridade": dados.ORDEM_SENIORIDADE},
        title="Evolução por senioridade",
        labels={
            "ano": "Ano",
            "mediana": "Mediana anual (USD)",
            "senioridade": "Senioridade",
            "registros": "Registros",
        },
        hover_data=["registros"],
    )
    grafico.update_xaxes(dtick=1)
    grafico.update_yaxes(rangemode="tozero")
    mostrar(grafico)

with direita:
    modalidades = (
        df_filtrado["modalidade"].value_counts(normalize=True).rename("proporcao").reset_index()
    )
    grafico = px.bar(
        modalidades,
        x="proporcao",
        y="modalidade",
        orientation="h",
        text_auto=".1%",
        title="Modalidade de trabalho",
        labels={"proporcao": "Proporção dos registros", "modalidade": ""},
    )
    grafico.update_xaxes(tickformat=".0%")
    grafico.update_yaxes(categoryorder="total ascending")
    mostrar(grafico)

st.subheader("Comparação entre países")
cargos = df_filtrado["cargo"].value_counts().index.tolist()
cargo = st.selectbox("Cargo", cargos)
por_pais = dados.mediana_por_pais(df_filtrado, cargo)
if por_pais.empty:
    st.info("Nenhum país tem 5 registros ou mais desse cargo com esses filtros.")
else:
    grafico = px.choropleth(
        por_pais,
        locations="residencia_iso3",
        color="mediana",
        color_continuous_scale="Blues",
        title=f"{cargo}: mediana por país (mínimo de 5 registros)",
        labels={
            "mediana": "Mediana (USD)",
            "residencia_iso3": "País",
            "registros": "Registros",
        },
        hover_data=["registros"],
    )
    grafico.update_geos(
        projection_type="natural earth",
        projection_rotation_lon=0,
        lataxis_range=[-58, 85],
        showframe=False,
    )
    mostrar(grafico)

with st.expander("Ver dados detalhados"):
    st.dataframe(df_filtrado.head(1000), hide_index=True)
    st.caption(f"Mostrando até 1.000 de {len(df_filtrado):,} registros.")
    st.download_button(
        "Baixar dados filtrados (CSV)",
        data=lambda: df_filtrado.to_csv(index=False).encode("utf-8-sig"),
        file_name="salarios_filtrados.csv",
        mime="text/csv",
    )
