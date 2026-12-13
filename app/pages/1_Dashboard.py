
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

# Permite importar data_loader.py, que fica na pasta app/
APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))


from data_loader import carregar_dados
from visual import aplicar_estilo_metricas




# =========================================================
# IDENTIDADE VISUAL OLIST
# =========================================================

st.set_page_config(
    page_title="Olist | Dashboard",
    page_icon="📊",
    layout="wide"
)

# OLIST_AUTH_START
from auth import exigir_login, usuario_admin
exigir_login(pagina_inicial=False)
# OLIST_AUTH_END
BASE_DIR = Path(__file__).resolve().parents[1]
LOGO_PATH = BASE_DIR.parent / "assets" / "olist_logo_branco_2024 1.png"

# Exibe a identidade Olist acima do menu de navegação em todas as páginas
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #F3F6FC;
        color: #101B3F;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 100%;
    }

    /* Valores dos cards: fonte menor para evitar cortes */
    div[data-testid="stMetric"] {
        min-width: 0;
        padding: 16px 18px;
    }

    div[data-testid="stMetricValue"] {
        color: #0647E8;
        font-size: 1.55rem !important;
        font-weight: 800;
        white-space: normal !important;
        overflow-wrap: anywhere;
        line-height: 1.2;
    }

    div[data-testid="stMetricValue"] > div {
        font-size: 1.55rem !important;
        white-space: normal !important;
        overflow-wrap: anywhere;
    }

    section[data-testid="stSidebar"] {
        background-color: #101B3F;
    }

    section[data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 8px;
        padding: 7px 10px;
        transition: background-color 0.2s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #263A70;
    }

    .topbar {
        background: linear-gradient(100deg, #0647E8, #1765F5);
        padding: 18px 25px;
        border-radius: 12px;
        margin-bottom: 28px;
        color: #FFFFFF;
        font-weight: 800;
        font-size: 20px;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 12px rgba(6, 71, 232, 0.12);
    }

    h1, h2, h3 {
        color: #101B3F;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border-radius: 12px;
        border: 1px solid #E5EAF3;
        box-shadow: 0 2px 8px rgba(16, 27, 63, 0.04);
        min-width: 0;
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 13px;
        font-weight: 500;
    }

    .dashboard-subtitle, .muted-text {
        color: #64748B;
        font-size: 13px;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    .stButton > button[kind="primary"] {
        background-color: #0647E8;
        color: #FFFFFF;
        border: 1px solid #0647E8;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: #0038C7;
        border-color: #0038C7;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-radius: 8px;
    }

    hr {
        border-color: #E5EAF3;
    }
    
/* SIDEBAR COMPACTA E PADRONIZADA */
section[data-testid="stSidebar"] {
    background: #101B3F !important;
    min-width: 218px !important;
    max-width: 218px !important;
}
section[data-testid="stSidebar"] > div:first-child {
    padding: 1.15rem 0.85rem 1.25rem 0.85rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding-top: 0.25rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] ul {
    gap: 0.2rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: 8px !important;
    padding: 0.48rem 0.65rem !important;
    min-height: 2.25rem !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] p {
    font-size: 0.86rem !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background: #263A70 !important;
    border-left: 3px solid #5B8CFF !important;
}
section[data-testid="stSidebar"] [data-testid="stImage"] {
    margin-top: 0.15rem !important;
    margin-bottom: 0.15rem !important;
}
section[data-testid="stSidebar"] [data-testid="stImage"] img {
    max-width: 112px !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    font-size: 0.72rem !important;
    color: #AAB8D6 !important;
}
section[data-testid="stSidebar"] hr {
    margin: 0.7rem 0 !important;
    border-color: rgba(255,255,255,0.18) !important;
}
@media (max-width: 800px) {
    section[data-testid="stSidebar"] {
        min-width: 200px !important;
        max-width: 200px !important;
    }
}

</style>
    """,
    unsafe_allow_html=True,
)

aplicar_estilo_metricas()


# =========================================================
# MENU LATERAL PADRONIZADO
# =========================================================

with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")
st.markdown(
    '<div class="topbar">ADMIN PAINEL | GESTÃO E ANÁLISE</div>',
    unsafe_allow_html=True
)


# =========================================================
# CARREGAMENTO DOS DADOS
# =========================================================

@st.cache_data(ttl=300, show_spinner="Carregando os dados do e-commerce...")
def obter_dados():
    return carregar_dados()


st.title("Dashboard")
st.markdown(
    '<p class="dashboard-subtitle">'
    'Visão geral dos indicadores e do desempenho do e-commerce Olist.'
    '</p>',
    unsafe_allow_html=True,
)

try:
    dados = obter_dados()
except FileNotFoundError as erro:
    st.error(
        "Não foi possível localizar os arquivos CSV necessários para o "
        "Dashboard. Verifique se os arquivos originais estão na pasta "
        "`data/raw/` do projeto."
    )
    st.code(str(erro))
    st.stop()
except Exception as erro:
    st.error("Ocorreu um erro ao carregar os dados.")
    st.exception(erro)
    st.stop()


pedidos = dados["pedidos"].copy()
itens = dados["itens_pedido"].copy()
clientes = dados["clientes"].copy()
produtos = dados["produtos"].copy()
vendedores = dados["vendedores"].copy()
pagamentos = dados["pagamentos"].copy()
avaliacoes = dados["avaliacoes"].copy()
traducao = dados["traducao_categorias"].copy()


# =========================================================
# PREPARAÇÃO DOS DADOS
# =========================================================

pedidos["order_purchase_timestamp"] = pd.to_datetime(
    pedidos["order_purchase_timestamp"], errors="coerce"
)
itens["price"] = pd.to_numeric(itens["price"], errors="coerce").fillna(0)
itens["freight_value"] = pd.to_numeric(
    itens["freight_value"], errors="coerce"
).fillna(0)

# Valor dos produtos (sem frete), seguindo a coluna price do dataset.
receita_por_pedido = (
    itens.groupby("order_id", as_index=False)
    .agg(
        receita=("price", "sum"),
        frete=("freight_value", "sum"),
        quantidade_itens=("order_item_id", "count"),
    )
)

pedidos_analise = pedidos.merge(
    receita_por_pedido, on="order_id", how="left"
)
pedidos_analise[["receita", "frete", "quantidade_itens"]] = (
    pedidos_analise[["receita", "frete", "quantidade_itens"]].fillna(0)
)

# Estado do cliente vem do cadastro de clientes, não da geolocalização.
pedidos_analise = pedidos_analise.merge(
    clientes[["customer_id", "customer_state", "customer_unique_id"]],
    on="customer_id",
    how="left",
)

# Nome em inglês para exibição, mantendo a categoria original como chave.
produtos_categoria = produtos.merge(
    traducao,
    on="product_category_name",
    how="left",
)
produtos_categoria["categoria_exibicao"] = (
    produtos_categoria["product_category_name_english"]
    .fillna(produtos_categoria["product_category_name"])
    .fillna("Sem categoria")
)

itens_analise = itens.merge(
    produtos_categoria[["product_id", "categoria_exibicao"]],
    on="product_id",
    how="left",
)
itens_analise["categoria_exibicao"] = (
    itens_analise["categoria_exibicao"].fillna("Sem categoria")
)

avaliacoes["review_score"] = pd.to_numeric(
    avaliacoes["review_score"], errors="coerce"
)


# =========================================================
# FILTROS
# =========================================================

st.subheader("Filtros")
st.caption("Use os filtros abaixo para atualizar os indicadores e gráficos.")

data_min = pedidos_analise["order_purchase_timestamp"].min()
data_max = pedidos_analise["order_purchase_timestamp"].max()

filtro1, filtro2, filtro3 = st.columns([1.5, 1, 1])
with filtro1:
    if pd.notna(data_min) and pd.notna(data_max):
        periodo = st.date_input(
            "Período de compra",
            value=(data_min.date(), data_max.date()),
            min_value=data_min.date(),
            max_value=data_max.date(),
            key="dashboard_periodo",
        )
    else:
        periodo = ()

status_disponiveis = sorted(
    pedidos_analise["order_status"].dropna().unique().tolist()
)
with filtro2:
    status_selecionado = st.selectbox(
        "Status dos pedidos",
        options=["Todos"] + status_disponiveis,
        index=0,
        key="dashboard_status",
    )

estados_disponiveis = sorted(
    pedidos_analise["customer_state"].dropna().unique().tolist()
)
with filtro3:
    estado_selecionado = st.selectbox(
        "Estado do cliente",
        options=["Todos"] + estados_disponiveis,
        index=0,
        key="dashboard_estado",
    )

categorias_disponiveis = sorted(
    itens_analise["categoria_exibicao"].dropna().unique().tolist()
)
categoria_selecionada = st.selectbox(
    "Categoria de produtos",
    options=["Todas"] + categorias_disponiveis,
    index=0,
    key="dashboard_categoria",
)

filtrado = pedidos_analise.copy()

if len(periodo) == 2:
    inicio = pd.Timestamp(periodo[0])
    fim = (
        pd.Timestamp(periodo[1])
        + pd.Timedelta(days=1)
        - pd.Timedelta(microseconds=1)
    )
    filtrado = filtrado[
        filtrado["order_purchase_timestamp"].between(inicio, fim)
    ]

if status_selecionado != "Todos":
    filtrado = filtrado[
        filtrado["order_status"] == status_selecionado
    ]

if estado_selecionado != "Todos":
    filtrado = filtrado[
        filtrado["customer_state"] == estado_selecionado
    ]

# Primeiro, respeitamos os filtros de pedido (período, status e estado).
# Em seguida, a categoria é aplicada diretamente aos itens, para que as
# métricas não incluam outras categorias do mesmo pedido.
ids_pedidos_base = filtrado["order_id"]
itens_filtrados = itens_analise[
    itens_analise["order_id"].isin(ids_pedidos_base)
].copy()

if categoria_selecionada != "Todas":
    itens_filtrados = itens_filtrados[
        itens_filtrados["categoria_exibicao"] == categoria_selecionada
    ].copy()
    ids_com_categoria = itens_filtrados["order_id"].unique()
    filtrado = filtrado[filtrado["order_id"].isin(ids_com_categoria)].copy()

# Recalcula valores e quantidades por pedido usando somente os itens filtrados.
resumo_itens_filtrados = (
    itens_filtrados.groupby("order_id", as_index=False)
    .agg(
        receita=("price", "sum"),
        frete=("freight_value", "sum"),
        quantidade_itens=("order_item_id", "count"),
    )
)
filtrado = filtrado.drop(
    columns=["receita", "frete", "quantidade_itens"], errors="ignore"
).merge(resumo_itens_filtrados, on="order_id", how="left")
filtrado[["receita", "frete", "quantidade_itens"]] = (
    filtrado[["receita", "frete", "quantidade_itens"]].fillna(0)
)


# =========================================================
# INDICADORES PRINCIPAIS
# =========================================================

total_pedidos = filtrado["order_id"].nunique()
pedidos_entregues = filtrado[filtrado["order_status"] == "delivered"].copy()
faturamento = pedidos_entregues["receita"].sum()
total_pedidos_entregues = pedidos_entregues["order_id"].nunique()
ticket_medio = (
    faturamento / total_pedidos_entregues
    if total_pedidos_entregues else 0
)
total_clientes = filtrado["customer_unique_id"].nunique()
total_itens = int(filtrado["quantidade_itens"].sum())

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Faturamento de pedidos entregues",
    f"R$ {faturamento:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)
col2.metric(
    "Pedidos",
    f"{total_pedidos:,}".replace(",", ".")
)
col3.metric(
    "Ticket médio",
    f"R$ {ticket_medio:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)
col4.metric(
    "Clientes",
    f"{total_clientes:,}".replace(",", ".")
)

col5, col6 = st.columns(2)

col5.metric(
    "Itens vendidos",
    f"{total_itens:,}".replace(",", ".")
)
col6.metric(
    "Vendedores ativos",
    f"{itens_filtrados['seller_id'].nunique():,}".replace(",", ".")
)
st.caption(
    "Faturamento e ticket médio consideram apenas pedidos com status "
    "'delivered'. Os demais indicadores respeitam todos os status selecionados."
)


# =========================================================
# CONFIGURAÇÃO DOS GRÁFICOS
# =========================================================

CORES_OLIST = ["#0647E8", "#2F75FF", "#6EA3FF", "#A9C8FF", "#D7E5FF"]

def estilizar_grafico(fig, altura=360):
    fig.update_layout(
        height=altura,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color="#101B3F", size=12),
        margin=dict(l=18, r=24, t=42, b=22),
        bargap=0.38,
        hoverlabel=dict(
            bgcolor="#101B3F",
            bordercolor="#101B3F",
            font=dict(color="#FFFFFF", family="Inter, sans-serif")
        ),
        showlegend=False,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#E5EAF3",
        tickfont=dict(color="#64748B"),
        ticks="outside",
        ticklen=4
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EEF2F8",
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(color="#64748B"),
        ticksuffix="",
        rangemode="tozero"
    )
    return fig


# =========================================================
# EVOLUÇÃO DAS VENDAS
# =========================================================

st.divider()
st.subheader("Evolução das vendas")

if not filtrado.empty:
    evolucao_pedidos = (
        filtrado.dropna(subset=["order_purchase_timestamp"])
        .assign(
            mes=lambda df: (
                df["order_purchase_timestamp"]
                .dt.to_period("M")
                .dt.to_timestamp()
            )
        )
        .groupby("mes", as_index=False)
        .agg(pedidos=("order_id", "nunique"))
    )
    evolucao_faturamento = (
        pedidos_entregues.dropna(subset=["order_purchase_timestamp"])
        .assign(
            mes=lambda df: (
                df["order_purchase_timestamp"]
                .dt.to_period("M")
                .dt.to_timestamp()
            )
        )
        .groupby("mes", as_index=False)
        .agg(faturamento=("receita", "sum"))
    )
    evolucao = (
        evolucao_pedidos.merge(evolucao_faturamento, on="mes", how="left")
        .fillna({"faturamento": 0})
        .sort_values("mes")
    )

    graf1, graf2 = st.columns(2)

    with graf1:
        st.caption("Faturamento mensal de pedidos entregues (sem frete)")
        fig_receita = px.area(
            evolucao,
            x="mes",
            y="faturamento",
            markers=True,
            color_discrete_sequence=["#0647E8"],
            labels={"mes": "Mês", "faturamento": "Faturamento (R$)"}
        )
        fig_receita.update_traces(
            line=dict(width=3, color="#0647E8"),
            fillcolor="rgba(6,71,232,0.12)",
            marker=dict(size=6, color="#0647E8"),
            hovertemplate="%{x|%b/%Y}<br>Faturamento: R$ %{y:,.2f}<extra></extra>"
        )
        fig_receita.update_yaxes(
            tickprefix="R$ ",
            tickformat="~s",
            title_text=None
        )
        fig_receita.update_xaxes(
            tickformat="%b/%y",
            nticks=7,
            title_text=None
        )
        fig_receita.update_layout(
            hovermode="x unified",
            showlegend=False
        )
        st.plotly_chart(
            estilizar_grafico(fig_receita, 370),
            use_container_width=True,
            config={"displayModeBar": False, "responsive": True}
        )

    with graf2:
        st.caption("Quantidade de pedidos por mês")
        fig_pedidos = px.bar(
            evolucao,
            x="mes",
            y="pedidos",
            text="pedidos",
            color_discrete_sequence=["#2F75FF"],
            labels={"mes": "Mês", "pedidos": "Pedidos"}
        )
        fig_pedidos.update_traces(
            texttemplate="%{y:,}",
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            hovertemplate="%{x|%b/%Y}<br>Pedidos: %{y:,}<extra></extra>"
        )
        fig_pedidos.update_xaxes(
            tickformat="%b/%y",
            nticks=7,
            title_text=None
        )
        fig_pedidos.update_yaxes(title_text=None)
        fig_pedidos.update_layout(showlegend=False)
        st.plotly_chart(
            estilizar_grafico(fig_pedidos, 370),
            use_container_width=True,
            config={"displayModeBar": False, "responsive": True}
        )
else:
    st.info("Não há pedidos para os filtros selecionados.")


# =========================================================
# ANÁLISES COMPLEMENTARES
# =========================================================

st.divider()
esq, dir = st.columns(2)

with esq:
    st.subheader("Pedidos por status")

    if not filtrado.empty:
        por_status = (
            filtrado.groupby("order_status", as_index=False)["order_id"]
            .nunique()
            .sort_values("order_id", ascending=True)
        )
        fig_status = px.pie(
            por_status,
            names="order_status",
            values="order_id",
            hole=0.62,
            color_discrete_sequence=CORES_OLIST,
            labels={"order_status": "Status", "order_id": "Pedidos"}
        )
        fig_status.update_traces(
            textposition="inside",
            textinfo="label+percent",
            marker=dict(line=dict(color="#FFFFFF", width=3)),
            hole=0.66,
            hovertemplate="<b>%{label}</b><br>Pedidos: %{value:,}<br>Participação: %{percent}<extra></extra>"
        )
        fig_status.update_layout(
            showlegend=False,
            annotations=[dict(
                text=f"<b>{int(por_status['order_id'].sum()):,}</b><br><span style='font-size:11px'>pedidos</span>",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=20, color="#101B3F")
            )]
        )
        st.plotly_chart(
            estilizar_grafico(fig_status, 390),
            use_container_width=True,
            config={"displayModeBar": False, "responsive": True}
        )
    else:
        st.info("Sem dados para exibir.")

with dir:
    st.subheader("Faturamento de pedidos entregues por estado")

    if not pedidos_entregues.empty:
        por_estado = (
            pedidos_entregues.groupby("customer_state", as_index=False)["receita"]
            .sum()
            .sort_values("receita", ascending=True)
            .tail(10)
        )
        fig_estado = px.bar(
            por_estado,
            x="receita",
            y="customer_state",
            orientation="h",
            text="receita",
            color="receita",
            color_continuous_scale=["#D7E5FF", "#0647E8"],
            labels={"customer_state": "Estado", "receita": "Faturamento (R$)"}
        )
        fig_estado.update_layout(
            coloraxis_showscale=False,
            showlegend=False
        )
        fig_estado.update_traces(
            texttemplate="R$ %{x:,.0f}",
            textposition="outside",
            cliponaxis=False,
            marker=dict(
                line=dict(color="#FFFFFF", width=1),
                cornerradius=6
            ),
            hovertemplate="<b>%{y}</b><br>Faturamento: R$ %{x:,.2f}<extra></extra>"
        )
        fig_estado.update_xaxes(
            tickprefix="R$ ",
            tickformat="~s",
            title_text=None
        )
        fig_estado.update_yaxes(title_text=None)
        st.plotly_chart(
            estilizar_grafico(fig_estado, 390),
            use_container_width=True,
            config={"displayModeBar": False, "responsive": True}
        )
    else:
        st.info("Sem dados para exibir.")


# =========================================================
# CATEGORIAS MAIS VENDIDAS
# =========================================================

st.divider()
st.subheader("Categorias com maior faturamento em pedidos entregues")

itens_entregues = itens_filtrados.merge(
    pedidos_entregues[["order_id"]], on="order_id", how="inner"
)

if not itens_entregues.empty:
    top_categorias = (
        itens_entregues.groupby("categoria_exibicao", as_index=False)
        .agg(
            faturamento=("price", "sum"),
            itens=("order_item_id", "count")
        )
        .sort_values("faturamento", ascending=True)
        .tail(10)
    )

    fig_categorias = px.bar(
        top_categorias,
        x="faturamento",
        y="categoria_exibicao",
        orientation="h",
        text="faturamento",
        color="faturamento",
        color_continuous_scale=["#D7E5FF", "#0647E8"],
        labels={
            "categoria_exibicao": "Categoria",
            "faturamento": "Faturamento (R$)"
        }
    )
    fig_categorias.update_layout(
        coloraxis_showscale=False,
        showlegend=False
    )
    fig_categorias.update_traces(
        texttemplate="R$ %{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        marker=dict(
            line=dict(color="#FFFFFF", width=1),
            cornerradius=6
        ),
        hovertemplate="<b>%{y}</b><br>Faturamento: R$ %{x:,.2f}<extra></extra>"
    )
    fig_categorias.update_xaxes(
        tickprefix="R$ ",
        tickformat="~s",
        title_text=None
    )
    fig_categorias.update_yaxes(
        title_text=None,
        tickfont=dict(size=10)
    )
    st.plotly_chart(
        estilizar_grafico(fig_categorias, max(390, 34 * len(top_categorias))),
        use_container_width=True,
        config={"displayModeBar": False, "responsive": True}
    )

    st.dataframe(
        top_categorias.sort_values("faturamento", ascending=False).rename(
            columns={
                "categoria_exibicao": "Categoria",
                "faturamento": "Faturamento (R$)",
                "itens": "Quantidade de itens",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("Não há itens associados aos pedidos selecionados.")


# =========================================================
# NOTAS METODOLÓGICAS
# =========================================================

with st.expander("Sobre os indicadores"):
    st.markdown(
        """
        - **Faturamento de produtos:** soma da coluna `price` dos itens dos pedidos filtrados; não inclui frete.
        - **Pedidos:** quantidade de identificadores únicos de pedidos no período e filtros selecionados.
        - **Ticket médio:** faturamento de produtos dividido pela quantidade de pedidos filtrados.
        - **Clientes:** quantidade de pessoas distintas (`customer_unique_id`) associadas aos pedidos filtrados.
        - **Itens vendidos:** quantidade de linhas de itens associadas aos pedidos filtrados.
        - **Vendedores ativos:** quantidade de vendedores distintos com itens nos pedidos filtrados.

        Os indicadores são calculados a partir dos CSVs originais da Olist.
        Nesta fase, os dados são carregados localmente; ainda não há conexão
        com PostgreSQL.
        """
    )