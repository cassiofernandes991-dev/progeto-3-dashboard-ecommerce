import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

# 1. Leitura do arquivo CSV em um DataFrame
df = pd.read_csv("ecommerce_estatistica.csv")

# Padroniza nomes de colunas (remove espaços extras nas pontas)
df.columns = df.columns.str.strip()

# Separa colunas numéricas e categóricas para montar visualizações flexíveis
colunas_numericas = df.select_dtypes(include="number").columns.tolist()
colunas_categoricas = [
    col
    for col in df.select_dtypes(include=["object", "category", "string"]).columns
    if df[col].nunique(dropna=True) <= 50
]

# Define padrões seguros caso o dataset tenha colunas específicas
col_cat_padrao = colunas_categoricas[0] if colunas_categoricas else None
col_num_padrao = colunas_numericas[0] if colunas_numericas else None
col_num_2 = colunas_numericas[1] if len(colunas_numericas) > 1 else col_num_padrao

app = Dash(__name__)
app.title = "Projeto 3 - Dashboard E-commerce"

app.layout = html.Div(
    style={
        "fontFamily": "Arial, sans-serif",
        "maxWidth": "1200px",
        "margin": "0 auto",
        "padding": "24px",
        "backgroundColor": "#f7f8fa",
    },
    children=[
        html.H1("Análise de E-commerce", style={"marginBottom": "8px"}),
        html.P(
            f"Total de registros carregados: {len(df)} | Colunas: {len(df.columns)}",
            style={"color": "#555", "marginTop": "0"},
        ),
        # Controles interativos (só aparecem se houver colunas compatíveis)
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(260px, 1fr))",
                "gap": "16px",
                "marginBottom": "24px",
            },
            children=[
                html.Div(
                    children=[
                        html.Label(
                            "Dimensão (Categoria):",
                            style={"fontWeight": "bold"},
                        ),
                        dcc.Dropdown(
                            id="filtro-categoria",
                            options=[
                                {"label": c, "value": c}
                                for c in colunas_categoricas
                            ],
                            value=col_cat_padrao,
                            clearable=True,
                        ),
                    ]
                ),
                html.Div(
                    children=[
                        html.Label(
                            "Métrica principal (Numérica):",
                            style={"fontWeight": "bold"},
                        ),
                        dcc.Dropdown(
                            id="filtro-metrica",
                            options=[
                                {"label": c, "value": c}
                                for c in colunas_numericas
                            ],
                            value=col_num_padrao,
                            clearable=False,
                        ),
                    ]
                ),
            ],
        ),
        # Gráfico 1: Barras / Distribuição por categoria
        html.Div(
            style={
                "backgroundColor": "#fff",
                "padding": "16px",
                "borderRadius": "8px",
                "marginBottom": "20px",
                "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
            },
            children=[dcc.Graph(id="grafico-barras")],
        ),
        # Gráfico 2: Histograma ou Dispersão
        html.Div(
            style={
                "backgroundColor": "#fff",
                "padding": "16px",
                "borderRadius": "8px",
                "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
            },
            children=[dcc.Graph(id="grafico-secundario")],
        ),
    ],
)


@app.callback(
    Output("grafico-barras", "figure"),
    Output("grafico-secundario", "figure"),
    Input("filtro-categoria", "value"),
    Input("filtro-metrica", "value"),
)
def atualizar_graficos(categoria, metrica):
    if not metrica:
        return px.bar(title="Nenhuma coluna numérica encontrada"), px.histogram(
            title="Sem dados numéricos"
        )

    # Gráfico 1: soma por categoria (ou histograma geral se não houver categoria)
    if categoria:
        agrupado = (
            df.groupby(categoria, dropna=False)[metrica]
            .sum()
            .reset_index()
        )
        fig1 = px.bar(agrupado, x=categoria, y=metrica, title=f"{metrica} por {categoria}")
        fig2 = px.histogram(df, x=metrica, color=categoria, title=f"Distribuição de {metrica}")
    else:
        fig1 = px.histogram(df, x=metrica, title=f"Distribuição de {metrica}")
        fig2 = px.box(df, y=metrica, title=f"Boxplot de {metrica}")

    return fig1, fig2


if __name__ == "__main__":
    app.run(debug=True)