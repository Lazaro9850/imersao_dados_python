import streamlit as st

import dados
import graficos

MINIMO_CARGO = 30
MINIMO_CARGO_NO_PAIS = 5  # fora dos Estados Unidos há poucos registros por cargo
MINIMO_PAIS = 10
POUCOS = 30
TODOS_CARGOS = "Todos os cargos"
TODOS_PAISES = "Todos os países"

st.set_page_config(page_title="Salários na área de dados", page_icon="📊", layout="wide")


@st.cache_data
def carregar_dados():
    return dados.carregar()


@st.cache_data
def opcoes_por_frequencia(coluna):
    return carregar_dados()[coluna].value_counts().index.tolist()


def mostrar(figura, chave):
    st.plotly_chart(
        figura, width="stretch", theme=None, key=chave, config={"displayModeBar": False}
    )


df = carregar_dados()
cor = graficos.CORES["dark" if st.context.theme.type == "dark" else "light"]

st.title("Quanto se ganha na área de dados?")

# --- Filtros: valem para a página inteira ---
c1, c2, c3 = st.columns([3, 3, 4], vertical_alignment="bottom")
cargo = c1.selectbox("Cargo", [TODOS_CARGOS, *opcoes_por_frequencia("cargo")], key="cargo")
pais = c2.selectbox("País", [TODOS_PAISES, *opcoes_por_frequencia("pais")], key="pais")
niveis = c3.pills(
    "Senioridade", dados.ORDEM_SENIORIDADE, selection_mode="multi", key="senioridade"
)

with st.expander("Mais filtros"):
    c1, c2 = st.columns(2)
    outros = {
        "ano": c1.pills("Ano", sorted(df["ano"].unique()), selection_mode="multi", key="ano"),
        "modalidade": c2.pills(
            "Modalidade", ["Presencial", "Híbrido", "Remota"], selection_mode="multi",
            key="modalidade",
        ),
        "contrato": c1.pills(
            "Contrato", sorted(df["contrato"].unique()), selection_mode="multi", key="contrato"
        ),
        "tamanho_empresa": c2.pills(
            "Tamanho da empresa", dados.ORDEM_TAMANHO, selection_mode="multi", key="tamanho_empresa"
        ),
    }
    st.caption("Sem nada marcado, entram todas as opções.")

cargo_escolhido = None if cargo == TODOS_CARGOS else cargo
pais_escolhido = None if pais == TODOS_PAISES else pais
filtro_cargo = {"cargo": [cargo_escolhido] if cargo_escolhido else []}
filtro_pais = {"pais": [pais_escolhido] if pais_escolhido else []}

base = dados.filtrar(df, {"senioridade": niveis, **outros})
selecao = dados.filtrar(base, filtro_cargo | filtro_pais)

if selecao.empty:
    st.warning("Nenhum registro com essa combinação. Tire um dos filtros para ver resultados.")
    st.stop()

# --- Resposta ---
numeros = dados.resumo(selecao)
quem = cargo_escolhido or "Quem trabalha com dados"
onde = f"{pais_escolhido}: " if pais_escolhido else ""
quem = quem if not onde or cargo_escolhido else quem.lower()
st.header(f"{onde}{quem} ganha {dados.formatar(numeros['mediana'])} por ano")
st.markdown(
    f"É a mediana: metade ganha mais, metade ganha menos. A faixa mais comum vai de "
    f"**{dados.formatar(numeros['q25'])}** a **{dados.formatar(numeros['q75'])}**, "
    f"em {dados.inteiro(numeros['registros'])} registros.".replace("$", r"\$")
)
if numeros["registros"] < POUCOS:
    st.info(
        f"Só {numeros['registros']} registros nessa combinação. Use o valor como pista, "
        "não como referência."
    )

esquerda, direita = st.columns(2, gap="large")

with esquerda:
    st.subheader("Como os salários se distribuem")
    salario = st.number_input(
        "Compare com o seu salário anual, em dólares",
        min_value=0, max_value=2_000_000, value=None, step=5_000,
        placeholder="Exemplo: 60000", key="salario",
    )
    mostrar(graficos.distribuicao(selecao, numeros["mediana"], salario, cor), "distribuicao")
    if salario:
        st.markdown(f"Você ganha mais que **{dados.posicao(selecao, salario):.0%}** dos registros.")
    st.caption("O gráfico deixa de fora o 1% mais alto, que o achataria.")

with direita:
    st.subheader("Quanto cada nível ganha, ano a ano")
    evolucao = dados.evolucao_por_senioridade(selecao)
    if evolucao.empty:
        st.info("Nenhum nível tem 10 registros ou mais no mesmo ano com esses filtros.")
    else:
        mostrar(graficos.evolucao(evolucao, cor), "evolucao")
        st.caption("Mediana em milhares de dólares. Só aparecem anos com 10 registros ou mais.")

esquerda, direita = st.columns(2, gap="large")

with esquerda:
    st.subheader("Cargos que pagam mais")
    minimo = MINIMO_CARGO_NO_PAIS if pais_escolhido else MINIMO_CARGO
    ranking = dados.faixas(dados.filtrar(base, filtro_pais), "cargo", minimo)
    if ranking.empty:
        st.info(f"Nenhum cargo tem {minimo} registros ou mais com esses filtros.")
    else:
        topo = dados.topo_com_destaque(ranking, "cargo", cargo_escolhido, 10)
        mostrar(graficos.faixas(topo, "cargo", cargo_escolhido, cor), "cargos")
        st.caption(
            "O ponto é a mediana, em milhares de dólares; a barra, a faixa de metade das pessoas. "
            f"Mínimo de {minimo} registros por cargo."
        )

with direita:
    st.subheader("Países onde se ganha mais")
    paises = dados.faixas(dados.filtrar(base, filtro_cargo), "pais", MINIMO_PAIS)
    if paises.empty:
        st.info(f"Nenhum país tem {MINIMO_PAIS} registros ou mais com esses filtros.")
    else:
        # Sem escolha, o Brasil entra como referência para quem lê daqui.
        referencia = pais_escolhido or "Brasil"
        topo = dados.topo_com_destaque(paises, "pais", referencia, 10)
        mostrar(graficos.faixas(topo, "pais", referencia, cor), "paises")
        posicoes = paises["pais"].tolist()
        lugar = (
            f"{referencia} fica em {posicoes.index(referencia) + 1}º de {len(posicoes)} países. "
            if referencia in posicoes
            else f"{referencia} não tem {MINIMO_PAIS} registros com esses filtros. "
        )
        st.caption(f"{lugar}Mínimo de {MINIMO_PAIS} registros por país.")

with st.expander("Ver os dados"):
    tabela = selecao.drop(columns=["residencia"])
    st.dataframe(tabela.head(1000), hide_index=True)
    st.caption(f"Mostrando até 1.000 de {dados.inteiro(len(tabela))} registros.")
    st.download_button(
        "Baixar estes dados (CSV)",
        data=lambda: tabela.to_csv(index=False).encode("utf-8-sig"),
        file_name="salarios_filtrados.csv",
        mime="text/csv",
    )

st.caption(
    "Cerca de 90% dos registros são de quem mora nos Estados Unidos, então os valores gerais "
    "não representam o Brasil. Valores anuais em dólar, de 2020 a 2025."
)
