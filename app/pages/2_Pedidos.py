from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Permite importar o carregador de dados que fica na pasta app/
APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))


from data_loader import carregar_dados
from visual import aplicar_estilo_metricas


# =========================================================
# CONFIGURAÇÃO E IDENTIDADE VISUAL
# =========================================================

st.set_page_config(
    page_title="Olist | Pedidos",
    page_icon="🛒",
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

    section[data-testid="stSidebar"] {
        background-color: #101B3F;
    }

    section[data-testid="stSidebar"] * {
        color: #FFFFFF;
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
        background: #FFFFFF;
        border: 1px solid #E5EAF3;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 8px rgba(16, 27, 63, 0.04);
        min-width: 0;
    }

    div[data-testid="stMetricValue"] {
        color: #0647E8;
        font-size: 1.55rem !important;
        font-weight: 800;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-radius: 8px;
    }

    .muted-text {
        color: #64748B;
        font-size: 13px;
    }

    .section-card {
        background: #FFFFFF;
        border: 1px solid #E5EAF3;
        border-radius: 12px;
        padding: 16px 18px;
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

with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")
st.markdown(
    '<div class="topbar">ADMIN PAINEL | GESTÃO E ANÁLISE</div>',
    unsafe_allow_html=True
)


# =========================================================
# CARREGAMENTO DOS DADOS
# =========================================================

@st.cache_data(show_spinner="Carregando os dados dos pedidos...")
def obter_dados():
    return carregar_dados()

st.title("Gestão de Pedidos")
st.markdown(
    '<p class="muted-text">Consulte pedidos, acompanhe seus status e visualize os detalhes de cada compra.</p>',
    unsafe_allow_html=True,
)

try:
    dados = obter_dados()
except FileNotFoundError as erro:
    st.error("Não foi possível localizar os CSVs. Confira se os arquivos estão em data/raw/.")
    st.code(str(erro))
    st.stop()
except Exception as erro:
    st.error("Ocorreu um erro ao carregar os dados.")
    st.exception(erro)
    st.stop()


# =========================================================
# PREPARAÇÃO E RELACIONAMENTO DAS TABELAS
# =========================================================

pedidos = dados["pedidos"].copy()
clientes = dados["clientes"].copy()
itens = dados["itens_pedido"].copy()
produtos = dados["produtos"].copy()
vendedores = dados["vendedores"].copy()
pagamentos = dados["pagamentos"].copy()
avaliacoes = dados["avaliacoes"].copy()
traducao = dados["traducao_categorias"].copy()

colunas_data = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
for coluna in colunas_data:
    if coluna in pedidos.columns:
        pedidos[coluna] = pd.to_datetime(pedidos[coluna], errors="coerce")

for coluna in ["price", "freight_value"]:
    itens[coluna] = pd.to_numeric(itens[coluna], errors="coerce").fillna(0)

pagamentos["payment_value"] = pd.to_numeric(
    pagamentos["payment_value"], errors="coerce"
).fillna(0)

pedidos = pedidos.merge(
    clientes[["customer_id", "customer_unique_id", "customer_city", "customer_state"]],
    on="customer_id",
    how="left"
)

resumo_itens = (
    itens.groupby("order_id", as_index=False)
    .agg(
        valor_produtos=("price", "sum"),
        valor_frete=("freight_value", "sum"),
        quantidade_itens=("order_item_id", "count"),
    )
)

resumo_pagamentos = (
    pagamentos.groupby("order_id", as_index=False)
    .agg(
        valor_pago=("payment_value", "sum"),
        formas_pagamento=("payment_type", lambda serie: ", ".join(sorted(serie.dropna().unique()))),
    )
)

pedidos = pedidos.merge(resumo_itens, on="order_id", how="left")
pedidos = pedidos.merge(resumo_pagamentos, on="order_id", how="left")

colunas_numericas = ["valor_produtos", "valor_frete", "quantidade_itens", "valor_pago"]
pedidos[colunas_numericas] = pedidos[colunas_numericas].fillna(0)
pedidos["valor_total_itens_frete"] = pedidos["valor_produtos"] + pedidos["valor_frete"]

pedidos["status_pt"] = pedidos["order_status"].map({
    "delivered": "Entregue",
    "shipped": "Enviado",
    "canceled": "Cancelado",
    "unavailable": "Indisponível",
    "invoiced": "Faturado",
    "processing": "Em processamento",
    "created": "Criado",
    "approved": "Aprovado"
}).fillna(pedidos["order_status"].astype(str).str.capitalize())

# Prazo de entrega real, calculado apenas para pedidos com data de entrega.
pedidos["prazo_entrega_dias"] = (
    pedidos["order_delivered_customer_date"] - pedidos["order_purchase_timestamp"]
).dt.total_seconds() / 86400

# Tradução das categorias para apresentar os itens de cada pedido.
produtos_com_categoria = produtos.merge(
    traducao,
    on="product_category_name",
    how="left"
)
produtos_com_categoria["categoria_exibicao"] = (
    produtos_com_categoria["product_category_name_english"]
    .fillna(produtos_com_categoria["product_category_name"])
    .fillna("Sem categoria")
)


# =========================================================
# FILTROS
# =========================================================

st.subheader("Filtros de consulta")
f1, f2, f3 = st.columns([1.5, 1, 1])

data_min = pedidos["order_purchase_timestamp"].min()
data_max = pedidos["order_purchase_timestamp"].max()

with f1:
    if pd.notna(data_min) and pd.notna(data_max):
        periodo = st.date_input(
            "Data da compra",
            value=(data_min.date(), data_max.date()),
            min_value=data_min.date(),
            max_value=data_max.date(),
            key="pedidos_periodo",
        )
    else:
        periodo = ()

status_opcoes = sorted(pedidos["status_pt"].dropna().unique().tolist())
with f2:
    status_selecionado = st.selectbox(
        "Status",
        ["Todos"] + status_opcoes,
        key="pedidos_status",
    )

estados_opcoes = sorted(pedidos["customer_state"].dropna().unique().tolist())
with f3:
    estado_selecionado = st.selectbox(
        "Estado do cliente",
        ["Todos"] + estados_opcoes,
        key="pedidos_estado",
    )

f4, f5 = st.columns([2, 1])
with f4:
    busca = st.text_input(
        "Buscar cliente",
        placeholder="Digite o ID do cliente...",
        key="pedidos_busca",
    )
with f5:
    limite = st.selectbox(
        "Registros exibidos",
        [10, 25, 50, 100],
        index=1,
        key="pedidos_limite",
    )

# A busca por ID só roda quando você confirma, evitando uma execução
# completa da página a cada caractere digitado.
with st.form("form_busca_id_pedido"):
    termo_id_pedido = st.text_input(
        "Localizar pedido pelo ID",
        placeholder="Digite ao menos 3 caracteres do ID...",
        key="termo_id_pedido",
    )
    buscar_pedido = st.form_submit_button("Buscar ID")

if buscar_pedido:
    st.session_state["termo_id_pedido_aplicado"] = termo_id_pedido.strip()

termo_aplicado_pedido = st.session_state.get("termo_id_pedido_aplicado", "")
pedido_selecionado_filtro = "Todos"

if len(termo_aplicado_pedido) >= 3:
    ids_encontrados = pedidos["order_id"].dropna().astype(str)
    opcoes_pedido = (
        ids_encontrados[
            ids_encontrados.str.contains(
                termo_aplicado_pedido,
                case=False,
                regex=False,
            )
        ]
        .drop_duplicates()
        .head(50)
        .tolist()
    )
    if opcoes_pedido:
        pedido_selecionado_filtro = st.selectbox(
            "Selecione o pedido encontrado",
            options=["Todos"] + opcoes_pedido,
            key="selecao_pedido_filtro",
        )
    else:
        st.caption("Nenhum pedido encontrado com esse trecho do ID.")
elif termo_aplicado_pedido:
    st.caption("Digite pelo menos 3 caracteres para pesquisar.")

pedidos_filtrados = pedidos.copy()

if len(periodo) == 2:
    inicio = pd.Timestamp(periodo[0])
    fim = pd.Timestamp(periodo[1]) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    pedidos_filtrados = pedidos_filtrados[
        pedidos_filtrados["order_purchase_timestamp"].between(inicio, fim)
    ]

if status_selecionado != "Todos":
    pedidos_filtrados = pedidos_filtrados[
        pedidos_filtrados["status_pt"] == status_selecionado
    ]

if pedido_selecionado_filtro != "Todos":
    pedidos_filtrados = pedidos_filtrados[
        pedidos_filtrados["order_id"].astype(str) == pedido_selecionado_filtro
    ]

if estado_selecionado != "Todos":
    pedidos_filtrados = pedidos_filtrados[
        pedidos_filtrados["customer_state"] == estado_selecionado
    ]

pedidos_filtrados = pedidos_filtrados.sort_values(
    "order_purchase_timestamp",
    ascending=False
)


# =========================================================
# INDICADORES
# =========================================================

total_pedidos = pedidos_filtrados["order_id"].nunique()
total_entregues = pedidos_filtrados.loc[
    pedidos_filtrados["order_status"] == "delivered", "order_id"
].nunique()
total_cancelados = pedidos_filtrados.loc[
    pedidos_filtrados["order_status"] == "canceled", "order_id"
].nunique()
valor_total = pedidos_filtrados["valor_total_itens_frete"].sum()
prazo_medio = pedidos_filtrados.loc[
    pedidos_filtrados["prazo_entrega_dias"].notna()
    & (pedidos_filtrados["prazo_entrega_dias"] >= 0),
    "prazo_entrega_dias"
].mean()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Pedidos encontrados", f"{total_pedidos:,}".replace(",", "."))
m2.metric("Entregues", f"{total_entregues:,}".replace(",", "."))
m3.metric("Cancelados", f"{total_cancelados:,}".replace(",", "."))
m4.metric(
    "Valor de produtos + frete",
    f"R$ {valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)

m5, m6 = st.columns(2)
m5.metric(
    "Prazo médio de entrega",
    f"{prazo_medio:.1f} dias".replace(".", ",") if pd.notna(prazo_medio) else "—"
)
m6.metric(
    "Itens nos pedidos",
    f"{int(pedidos_filtrados['quantidade_itens'].sum()):,}".replace(",", ".")
)


# =========================================================
# LISTAGEM DE PEDIDOS
# =========================================================

st.divider()
st.subheader("Pedidos registrados")
st.caption(
    f"Exibindo {min(len(pedidos_filtrados), limite)} de "
    f"{len(pedidos_filtrados):,} pedidos encontrados.".replace(",", ".")
)

if pedidos_filtrados.empty:
    st.info("Nenhum pedido encontrado para os filtros selecionados.")
    st.stop()

tabela = pedidos_filtrados.head(limite)[[
    "order_id",
    "order_purchase_timestamp",
    "status_pt",
    "customer_city",
    "customer_state",
    "quantidade_itens",
    "valor_total_itens_frete",
]].copy()

tabela = tabela.rename(columns={
    "order_id": "ID do pedido",
    "order_purchase_timestamp": "Data da compra",
    "status_pt": "Status",
    "customer_city": "Cidade",
    "customer_state": "UF",
    "quantidade_itens": "Itens",
    "valor_total_itens_frete": "Total (R$)",
})
tabela["Data da compra"] = tabela["Data da compra"].dt.strftime("%d/%m/%Y %H:%M")
tabela["Total (R$)"] = tabela["Total (R$)"].map(
    lambda valor: f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)

st.dataframe(
    tabela,
    use_container_width=True,
    hide_index=True,
    height=min(440, 42 + 36 * len(tabela)),
)


# =========================================================
# DETALHES DO PEDIDO
# =========================================================

st.divider()
st.subheader("Detalhes do pedido")

ids_disponiveis = pedidos_filtrados.head(limite)["order_id"].astype(str).tolist()
pedido_id = st.selectbox(
    "Selecione um pedido para visualizar os detalhes",
    options=ids_disponiveis,
    format_func=lambda valor: f"Pedido {valor[:8]}...",
    key="pedido_detalhe_id",
)

pedido = pedidos_filtrados.loc[
    pedidos_filtrados["order_id"].astype(str) == pedido_id
].iloc[0]

d1, d2, d3, d4 = st.columns(4)
d1.metric("Status", pedido["status_pt"])
d2.metric(
    "Total da compra",
    f"R$ {pedido['valor_total_itens_frete']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
)
d3.metric("Quantidade de itens", int(pedido["quantidade_itens"]))
d4.metric(
    "Data da compra",
    pedido["order_purchase_timestamp"].strftime("%d/%m/%Y")
    if pd.notna(pedido["order_purchase_timestamp"]) else "—"
)

info1, info2 = st.columns(2)
with info1:
    st.markdown("**Dados do cliente**")
    st.write(f"ID do cliente: {pedido['customer_id']}")
    st.write(f"Cidade: {pedido['customer_city'] or 'Não informado'}")
    st.write(f"Estado: {pedido['customer_state'] or 'Não informado'}")
with info2:
    st.markdown("**Informações de pagamento e entrega**")
    st.write(f"Forma(s) de pagamento: {pedido['formas_pagamento'] or 'Não informado'}")
    st.write(
        "Valor pago registrado: "
        + f"R$ {pedido['valor_pago']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )
    st.write(
        "Data estimada: "
        + (pedido["order_estimated_delivery_date"].strftime("%d/%m/%Y")
           if pd.notna(pedido["order_estimated_delivery_date"]) else "Não informada")
    )
    st.write(
        "Data de entrega: "
        + (pedido["order_delivered_customer_date"].strftime("%d/%m/%Y")
           if pd.notna(pedido["order_delivered_customer_date"]) else "Ainda não entregue")
    )

st.markdown("**Itens do pedido**")
itens_pedido = itens[itens["order_id"].astype(str) == pedido_id].copy()

if not itens_pedido.empty:
    itens_pedido = itens_pedido.merge(
        produtos_com_categoria[["product_id", "product_category_name", "categoria_exibicao"]],
        on="product_id",
        how="left"
    )
    itens_pedido = itens_pedido.merge(
        vendedores[["seller_id", "seller_city", "seller_state"]],
        on="seller_id",
        how="left"
    )
    itens_pedido["total_item"] = itens_pedido["price"] + itens_pedido["freight_value"]

    tabela_itens = itens_pedido[[
        "product_id",
        "categoria_exibicao",
        "seller_city",
        "seller_state",
        "price",
        "freight_value",
        "total_item",
    ]].rename(columns={
        "product_id": "ID do produto",
        "categoria_exibicao": "Categoria",
        "seller_city": "Cidade do vendedor",
        "seller_state": "UF vendedor",
        "price": "Preço (R$)",
        "freight_value": "Frete (R$)",
        "total_item": "Total do item (R$)",
    })
    st.dataframe(tabela_itens, use_container_width=True, hide_index=True)
else:
    st.info("Não foram encontrados itens associados a este pedido.")

st.markdown("**Avaliação do pedido**")
avaliacoes_pedido = avaliacoes[
    avaliacoes["order_id"].astype(str) == pedido_id
].copy()

if not avaliacoes_pedido.empty:
    for coluna in ["review_creation_date", "review_answer_timestamp"]:
        if coluna in avaliacoes_pedido.columns:
            avaliacoes_pedido[coluna] = pd.to_datetime(
                avaliacoes_pedido[coluna], errors="coerce"
            )
    colunas_avaliacao = [
        coluna for coluna in [
            "review_score",
            "review_comment_title",
            "review_comment_message",
            "review_creation_date",
        ] if coluna in avaliacoes_pedido.columns
    ]
    st.dataframe(
        avaliacoes_pedido[colunas_avaliacao].rename(columns={
            "review_score": "Nota",
            "review_comment_title": "Título",
            "review_comment_message": "Comentário",
            "review_creation_date": "Data da avaliação",
        }),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.caption("Este pedido não possui avaliação registrada.")

with st.expander("Critérios e observações"):
    st.markdown(
        """
        - Os dados são carregados dos arquivos CSV originais da Olist.
        - O valor total apresentado na listagem corresponde à soma dos preços dos itens e do frete.
        - O valor pago é apresentado separadamente, conforme os registros da tabela de pagamentos.
        - O prazo médio considera somente pedidos com data de entrega registrada e intervalo não negativo.
        - Esta tela é de consulta: os registros históricos do conjunto de dados não são alterados.
        """
    )
