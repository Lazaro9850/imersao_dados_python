"""Gráficos do dashboard. Cada função recebe uma tabela pronta e devolve a figura."""

import plotly.graph_objects as go

import dados

# A cor de destaque marca só o que a pessoa escolheu. Os níveis usam um tom por degrau.
CORES = {
    "light": {
        "principal": "#1f5cb8",
        "faixa": "#a9c8f0",
        "destaque": "#e4572e",
        "texto": "#0d1a30",
        "apoio": "#52627c",
        "grade": "#dfe7f3",
        "niveis": ["#7fb8f0", "#3f8ae0", "#1f5cb8", "#12305f"],
    },
    "dark": {
        "principal": "#4a8be6",
        "faixa": "#2a4677",
        "destaque": "#ee6c45",
        "texto": "#eef3fb",
        "apoio": "#a5b4ce",
        "grade": "#22304b",
        "niveis": ["#2f62b0", "#4a8be6", "#86b6f5", "#d3e4fc"],
    },
}


def _base(cor, altura, **margem):
    figura = go.Figure()
    figura.update_layout(
        height=altura,
        margin={"l": 0, "r": 16, "t": 8, "b": 0} | margem,
        separators=",.",
        showlegend=False,
        dragmode=False,
        font={"family": "Instrument Sans, sans-serif", "size": 14, "color": cor["texto"]},
        hoverlabel={"font_size": 14, "align": "left"},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    figura.update_xaxes(automargin=True)
    figura.update_yaxes(automargin=True)
    return figura


def _eixo_salario(cor, **extra):
    return {
        "ticksuffix": " mil",
        "tickangle": 0,
        "nticks": 5,
        "gridcolor": cor["grade"],
        "tickfont": {"color": cor["apoio"], "size": 13},
        "zeroline": False,
        "title": None,
    } | extra


def faixas(tabela, coluna, destaque, cor):
    """Barra do 25% ao 75% com um ponto na mediana, uma linha por grupo."""
    tabela = tabela.iloc[::-1]
    cores = [cor["destaque"] if nome == destaque else cor["principal"] for nome in tabela[coluna]]
    detalhe = [
        f"<b>{nome}</b><br>Mediana: {dados.formatar(m)}"
        f"<br>Metade ganha de {dados.formatar(a)} a {dados.formatar(b)}"
        f"<br>{dados.inteiro(n)} registros<extra></extra>"
        for nome, a, m, b, n in tabela[
            [coluna, "q25", "mediana", "q75", "registros"]
        ].itertuples(index=False)
    ]
    figura = _base(cor, 72 + 36 * len(tabela), t=24)
    figura.add_bar(
        y=tabela[coluna],
        x=(tabela["q75"] - tabela["q25"]) / 1000,
        base=tabela["q25"] / 1000,
        orientation="h",
        width=0.4,
        marker={"color": cor["faixa"], "cornerradius": 4},
        hovertemplate=detalhe,
    )
    figura.add_scatter(
        y=tabela[coluna],
        x=tabela["mediana"] / 1000,
        mode="markers+text",
        marker={"color": cores, "size": 13, "line": {"width": 0}},
        text=[f"<b>{valor / 1000:.0f}</b>" for valor in tabela["mediana"]],
        textposition="top center",
        textfont={"size": 12, "color": cor["texto"]},
        hovertemplate=detalhe,
    )
    figura.update_xaxes(**_eixo_salario(cor, rangemode="tozero", ticksuffix=""))
    figura.update_yaxes(ticks="", ticklabelstandoff=10)
    return figura


def distribuicao(tabela, mediana, salario, cor):
    """Histograma com a mediana e, se houver, o salário informado."""
    # Corta o 1% mais alto só no desenho, para a cauda longa não achatar o gráfico.
    limite = max(tabela["usd"].quantile(0.99), salario or 0)
    figura = _base(cor, 340, t=56)
    figura.add_histogram(
        x=tabela.loc[tabela["usd"] <= limite, "usd"] / 1000,
        xbins={"size": 10, "start": 0},
        marker={"color": cor["principal"], "cornerradius": 2},
        hovertemplate="US$ %{x} mil<br>%{y} registros<extra></extra>",
    )
    marcas = [(mediana, "Mediana", cor["texto"], 1.0, "center")]
    if salario:
        # A linha mais alta passa ao lado do rótulo da mediana, nunca por cima.
        lado = "left" if salario < mediana else "right"
        marcas = [
            (mediana, "Mediana", cor["texto"], 1.0, lado),
            (salario, "Você", cor["destaque"], 1.1, "center"),
        ]
    for valor, nome, tom, altura, lado in marcas:
        figura.add_shape(
            type="line", x0=valor / 1000, x1=valor / 1000, y0=0, y1=altura, yref="paper",
            line={"color": tom, "width": 2},
        )
        figura.add_annotation(
            x=valor / 1000, y=altura, yref="paper", xanchor=lado, yanchor="bottom",
            showarrow=False,
            text=f"<b>{nome}: {dados.formatar(valor)}</b>",
            font={"size": 13, "color": cor["texto"]},
        )
    figura.update_layout(bargap=0.08)
    figura.update_xaxes(**_eixo_salario(cor, showgrid=False))
    figura.update_yaxes(gridcolor=cor["grade"], nticks=4, tickfont={"color": cor["apoio"]})
    return figura


def evolucao(tabela, cor):
    """Uma linha por nível, com o nome e o último valor na ponta."""
    figura = _base(cor, 412, r=112)
    for nivel, tom in zip(dados.ORDEM_SENIORIDADE, cor["niveis"], strict=True):
        linha = tabela[tabela["senioridade"] == nivel]
        if linha.empty:
            continue
        figura.add_scatter(
            x=linha["ano"],
            y=linha["mediana"] / 1000,
            mode="lines+markers",
            line={"color": tom, "width": 3},
            marker={"size": 8},
            customdata=[dados.inteiro(n) for n in linha["registros"]],
            hovertemplate=f"<b>{nivel}</b>, %{{x}}<br>US$ %{{y:.0f}} mil"
            "<br>%{customdata} registros<extra></extra>",
        )
        ultimo = linha.iloc[-1]
        figura.add_annotation(
            x=ultimo["ano"], y=ultimo["mediana"] / 1000, xanchor="left", xshift=12,
            showarrow=False, text=f"{nivel} <b>{ultimo['mediana'] / 1000:.0f}</b>",
            font={"size": 14, "color": cor["texto"]},
        )
    anos = tabela["ano"]
    figura.update_xaxes(
        dtick=1, range=[anos.min() - 0.2, anos.max() + 0.2], tickangle=0, showgrid=False,
        tickfont={"color": cor["apoio"], "size": 13},
    )
    figura.update_yaxes(**_eixo_salario(cor, rangemode="tozero"))
    return figura
