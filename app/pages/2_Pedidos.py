from pathlib import Path
import sys
from datetime import timedelta

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from database import consultar_df
from visual import aplicar_estilo_metricas
from auth import exigir_login

st.set_page_config(page_title="Olist | Pedidos", page_icon="🛒", layout="wide")
exigir_login(pagina_inicial=False)

BASE_DIR = Path(__file__).resolve().parents[1]
LOGO_PATH = BASE_DIR.parent / "assets" / "olist_logo_branco_2024 1.png"
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: #F3F6FC; color: #101B3F; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 100%; }
section[data-testid="stSidebar"] { background: #101B3F !important; min-width: 218px !important; max-width: 218px !important; }
section[data-testid="stSidebar"] * { color: #FFFFFF; }
section[data-testid="stSidebar"] > div:first-child { padding: 1.15rem 0.85rem 1.25rem !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] { border-radius: 8px !important; padding: .48rem .65rem !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] { background: #263A70 !important; border-left: 3px solid #5B8CFF !important; }
.topbar { background: linear-gradient(100deg,#0647E8,#1765F5); padding:18px 25px; border-radius:12px; margin-bottom:28px; color:white; font-weight:800; font-size:20px; }
h1,h2,h3 { color:#101B3F; font-weight:700; }
div[data-testid="stMetric"] { background:white; border:1px solid #E5EAF3; border-radius:12px; padding:16px 18px; box-shadow:0 2px 8px rgba(16,27,63,.04); }
div[data-testid="stMetricValue"] { color:#0647E8; font-size:1.55rem !important; font-weight:800; }
.muted-text { color:#64748B; font-size:13px; }
</style>
""", unsafe_allow_html=True)

aplicar_estilo_metricas()
with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")
st.markdown('<div class="topbar">ADMIN PAINEL | GESTÃO E ANÁLISE</div>', unsafe_allow_html=True)

STATUS_PT = {
    "delivered": "Entregue", "shipped": "Enviado", "canceled": "Cancelado",
    "unavailable": "Indisponível", "invoiced": "Faturado",
    "processing": "Em processamento", "created": "Criado", "approved": "Aprovado",
}

def formatar_moeda(valor):
    valor = float(valor or 0)
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def montar_filtros(data_inicio, data_fim, status, estado, termo_id=None):
    condicoes = ["o.order_purchase_timestamp >= %s", "o.order_purchase_timestamp < %s"]
    parametros = [data_inicio, data_fim + timedelta(days=1)]
    if status and status != "Todos":
        condicoes.append("o.order_status = %s")
        parametros.append(status)
    if estado and estado != "Todos":
        condicoes.append("c.customer_state = %s")
        parametros.append(estado)
    if termo_id:
        condicoes.append("o.order_id ILIKE %s")
        parametros.append(f"%{termo_id}%")
    return " AND ".join(condicoes), parametros

@st.cache_data(ttl=600, show_spinner="Consultando informações básicas...")
def carregar_opcoes():
    datas = consultar_df("""
        SELECT MIN(order_purchase_timestamp) AS data_min, MAX(order_purchase_timestamp) AS data_max
        FROM olist.pedidos
    """)
    status = consultar_df("""
        SELECT DISTINCT order_status FROM olist.pedidos
        WHERE order_status IS NOT NULL ORDER BY order_status
    """)
    estados = consultar_df("""
        SELECT DISTINCT customer_state FROM olist.clientes
        WHERE customer_state IS NOT NULL ORDER BY customer_state
    """)
    return datas.iloc[0].to_dict(), status["order_status"].tolist(), estados["customer_state"].tolist()

@st.cache_data(ttl=300, show_spinner=False)
def contar_pedidos(data_inicio, data_fim, status, estado, termo_id):
    where, params = montar_filtros(data_inicio, data_fim, status, estado, termo_id)
    resultado = consultar_df(f"""
        SELECT COUNT(*) AS total
        FROM olist.pedidos o
        LEFT JOIN olist.clientes c ON c.customer_id = o.customer_id
        WHERE {where}
    """, params)
    return int(resultado.iloc[0]["total"])

@st.cache_data(ttl=300, show_spinner="Calculando indicadores...")
def carregar_indicadores(data_inicio, data_fim, status, estado, termo_id):
    where, params = montar_filtros(data_inicio, data_fim, status, estado, termo_id)
    resultado = consultar_df(f"""
        WITH filtrados AS (
            SELECT o.order_id, o.order_status, o.order_purchase_timestamp, o.order_delivered_customer_date
            FROM olist.pedidos o
            LEFT JOIN olist.clientes c ON c.customer_id = o.customer_id
            WHERE {where}
        ),
        itens AS (
            SELECT i.order_id, SUM(i.price) AS valor_produtos,
                   SUM(i.freight_value) AS valor_frete, COUNT(i.order_item_id) AS quantidade_itens
            FROM olist.itens i INNER JOIN filtrados f ON f.order_id = i.order_id
            GROUP BY i.order_id
        )
        SELECT COUNT(*) AS total_pedidos,
               COUNT(*) FILTER (WHERE f.order_status = 'delivered') AS entregues,
               COUNT(*) FILTER (WHERE f.order_status = 'canceled') AS cancelados,
               COALESCE(SUM(COALESCE(i.valor_produtos,0) + COALESCE(i.valor_frete,0)),0) AS valor_total,
               COALESCE(SUM(COALESCE(i.quantidade_itens,0)),0) AS total_itens,
               AVG(EXTRACT(EPOCH FROM (f.order_delivered_customer_date - f.order_purchase_timestamp))/86400)
                   FILTER (WHERE f.order_delivered_customer_date IS NOT NULL
                       AND f.order_delivered_customer_date >= f.order_purchase_timestamp) AS prazo_medio
        FROM filtrados f LEFT JOIN itens i ON i.order_id = f.order_id
    """, params)
    return resultado.iloc[0].to_dict()

@st.cache_data(ttl=300, show_spinner="Carregando pedidos...")
def buscar_pedidos_pagina(data_inicio, data_fim, status, estado, termo_id, limite, offset):
    where, params = montar_filtros(data_inicio, data_fim, status, estado, termo_id)
    params.extend([limite, offset])
    return consultar_df(f"""
        WITH filtrados AS (
            SELECT o.order_id, o.customer_id, o.order_status, o.order_purchase_timestamp,
                   c.customer_city, c.customer_state
            FROM olist.pedidos o LEFT JOIN olist.clientes c ON c.customer_id = o.customer_id
            WHERE {where}
        ),
        resumo_itens AS (
            SELECT i.order_id, SUM(i.price) AS valor_produtos,
                   SUM(i.freight_value) AS valor_frete, COUNT(i.order_item_id) AS quantidade_itens
            FROM olist.itens i INNER JOIN filtrados f ON f.order_id = i.order_id
            GROUP BY i.order_id
        )
        SELECT f.order_id, f.customer_id, f.order_purchase_timestamp, f.order_status,
               f.customer_city, f.customer_state,
               COALESCE(ri.quantidade_itens,0) AS quantidade_itens,
               COALESCE(ri.valor_produtos,0) + COALESCE(ri.valor_frete,0) AS valor_total
        FROM filtrados f LEFT JOIN resumo_itens ri ON ri.order_id = f.order_id
        ORDER BY f.order_purchase_timestamp DESC NULLS LAST, f.order_id
        LIMIT %s OFFSET %s
    """, params)

@st.cache_data(ttl=300, show_spinner=False)
def buscar_ids_pedido(termo):
    resultado = consultar_df("""
        SELECT order_id FROM olist.pedidos
        WHERE order_id ILIKE %s ORDER BY order_id LIMIT 50
    """, [f"%{termo}%"])
    return resultado["order_id"].tolist()

@st.cache_data(ttl=300, show_spinner="Carregando detalhes do pedido...")
def carregar_detalhes_pedido(pedido_id):
    pedido = consultar_df("""
        WITH itens AS (
            SELECT order_id, SUM(price) AS valor_produtos, SUM(freight_value) AS valor_frete,
                   COUNT(order_item_id) AS quantidade_itens
            FROM olist.itens WHERE order_id = %s GROUP BY order_id
        ),
        pagamentos AS (
            SELECT order_id, SUM(payment_value) AS valor_pago,
                   STRING_AGG(DISTINCT payment_type, ', ' ORDER BY payment_type) AS formas_pagamento
            FROM olist.pagamentos WHERE order_id = %s GROUP BY order_id
        )
        SELECT o.order_id, o.customer_id, o.order_status, o.order_purchase_timestamp,
               o.order_estimated_delivery_date, o.order_delivered_customer_date,
               c.customer_city, c.customer_state, COALESCE(i.quantidade_itens,0) AS quantidade_itens,
               COALESCE(i.valor_produtos,0) + COALESCE(i.valor_frete,0) AS valor_total,
               COALESCE(p.valor_pago,0) AS valor_pago, p.formas_pagamento
        FROM olist.pedidos o
        LEFT JOIN olist.clientes c ON c.customer_id = o.customer_id
        LEFT JOIN itens i ON i.order_id = o.order_id
        LEFT JOIN pagamentos p ON p.order_id = o.order_id
        WHERE o.order_id = %s
    """, [pedido_id, pedido_id, pedido_id])
    itens = consultar_df("""
        SELECT i.product_id,
               COALESCE(cat.product_category_name_english, pr.product_category_name, 'Sem categoria') AS categoria,
               v.seller_city, v.seller_state, i.price, i.freight_value,
               i.price + i.freight_value AS total_item
        FROM olist.itens i
        LEFT JOIN olist.produtos pr ON pr.product_id = i.product_id
        LEFT JOIN olist.categorias cat ON cat.product_category_name = pr.product_category_name
        LEFT JOIN olist.vendedores v ON v.seller_id = i.seller_id
        WHERE i.order_id = %s ORDER BY i.order_item_id
    """, [pedido_id])
    avaliacoes = consultar_df("""
        SELECT a.review_score, a.review_comment_title, a.review_comment_message, a.review_creation_date
        FROM olist.avaliacoes a
        INNER JOIN olist.avaliacao_pedido ap ON ap.review_id = a.review_id
        WHERE ap.order_id = %s ORDER BY a.review_creation_date DESC
    """, [pedido_id])
    return pedido, itens, avaliacoes

st.title("Gestão de Pedidos")
st.markdown('<p class="muted-text">Consulte pedidos, acompanhe seus status e visualize os detalhes de cada compra.</p>', unsafe_allow_html=True)

try:
    dados_opcoes, status_opcoes, estados_opcoes = carregar_opcoes()
except Exception as erro:
    st.error("Não foi possível consultar o banco de dados.")
    st.exception(erro)
    st.stop()

data_min = pd.to_datetime(dados_opcoes["data_min"]).date()
data_max = pd.to_datetime(dados_opcoes["data_max"]).date()
st.subheader("Filtros de consulta")
f1, f2, f3 = st.columns([1.5, 1, 1])
with f1:
    periodo = st.date_input("Data da compra", value=(data_min, data_max),
                            min_value=data_min, max_value=data_max, key="pedidos_periodo")
with f2:
    status_labels = ["Todos"] + [STATUS_PT.get(s, str(s).capitalize()) for s in status_opcoes]
    status_label = st.selectbox("Status", status_labels, key="pedidos_status")
    status_selecionado = "Todos" if status_label == "Todos" else next(
        s for s in status_opcoes if STATUS_PT.get(s, str(s).capitalize()) == status_label)
with f3:
    estado_selecionado = st.selectbox("Estado do cliente", ["Todos"] + estados_opcoes, key="pedidos_estado")

f4, f5 = st.columns([1, 1])
with f4:
    limite = st.selectbox("Registros por página", [10, 25, 50, 100], index=1, key="pedidos_limite")
with f5:
    st.caption("Filtros e paginação processados diretamente no PostgreSQL.")

with st.form("form_busca_id_pedido"):
    termo_id_pedido = st.text_input("Localizar pedido pelo ID", placeholder="Digite ao menos 3 caracteres do ID...")
    buscar_pedido = st.form_submit_button("Buscar ID")
if buscar_pedido:
    st.session_state["termo_id_pedido_aplicado"] = termo_id_pedido.strip()
    st.session_state["pagina_pedidos"] = 1

termo_aplicado = st.session_state.get("termo_id_pedido_aplicado", "")
if termo_aplicado and len(termo_aplicado) < 3:
    st.caption("Digite pelo menos 3 caracteres para pesquisar.")
    termo_aplicado = ""
if termo_aplicado:
    ids_encontrados = buscar_ids_pedido(termo_aplicado)
    if ids_encontrados:
        pedido_escolhido = st.selectbox("Selecione o pedido encontrado", ["Todos"] + ids_encontrados)
        if pedido_escolhido != "Todos":
            termo_aplicado = pedido_escolhido
    else:
        st.info("Nenhum pedido encontrado com esse trecho do ID.")
        termo_aplicado = "__sem_resultados__"

if len(periodo) != 2:
    st.info("Selecione uma data inicial e uma data final.")
    st.stop()
data_inicio, data_fim = periodo
filtros = (data_inicio, data_fim, status_selecionado, estado_selecionado, termo_aplicado)

try:
    indicadores = carregar_indicadores(*filtros)
    total = contar_pedidos(*filtros)
except Exception as erro:
    st.error("Ocorreu um erro ao consultar os pedidos.")
    st.exception(erro)
    st.stop()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Pedidos encontrados", f"{int(indicadores['total_pedidos']):,}".replace(",", "."))
m2.metric("Entregues", f"{int(indicadores['entregues']):,}".replace(",", "."))
m3.metric("Cancelados", f"{int(indicadores['cancelados']):,}".replace(",", "."))
m4.metric("Valor de produtos + frete", formatar_moeda(indicadores["valor_total"]))
m5, m6 = st.columns(2)
prazo = indicadores["prazo_medio"]
m5.metric("Prazo médio de entrega", f"{float(prazo):.1f} dias".replace(".", ",") if prazo is not None and pd.notna(prazo) else "—")
m6.metric("Itens nos pedidos", f"{int(indicadores['total_itens']):,}".replace(",", "."))

st.divider()
st.subheader("Pedidos registrados")
if total == 0:
    st.info("Nenhum pedido encontrado para os filtros selecionados.")
    st.stop()

total_paginas = max(1, (total + limite - 1) // limite)
pagina = min(max(1, st.session_state.get("pagina_pedidos", 1)), total_paginas)
st.session_state["pagina_pedidos"] = pagina
col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])
with col_pag1:
    if st.button("← Anterior", disabled=pagina <= 1, use_container_width=True):
        st.session_state["pagina_pedidos"] = pagina - 1
        st.rerun()
with col_pag2:
    st.markdown(f"<div style='text-align:center;padding-top:8px'>Página <b>{pagina}</b> de <b>{total_paginas}</b> · {total:,} pedidos encontrados</div>".replace(",", "."), unsafe_allow_html=True)
with col_pag3:
    if st.button("Próxima →", disabled=pagina >= total_paginas, use_container_width=True):
        st.session_state["pagina_pedidos"] = pagina + 1
        st.rerun()

try:
    pedidos_pagina = buscar_pedidos_pagina(*filtros, limite, (pagina - 1) * limite)
except Exception as erro:
    st.error("Não foi possível carregar esta página de pedidos.")
    st.exception(erro)
    st.stop()

tabela = pedidos_pagina.copy()
tabela["status_pt"] = tabela["order_status"].map(STATUS_PT).fillna(tabela["order_status"].astype(str).str.capitalize())
tabela = tabela.rename(columns={
    "order_id": "ID do pedido", "order_purchase_timestamp": "Data da compra",
    "status_pt": "Status", "customer_city": "Cidade", "customer_state": "UF",
    "quantidade_itens": "Itens", "valor_total": "Total (R$)"
})
tabela = tabela[["ID do pedido", "Data da compra", "Status", "Cidade", "UF", "Itens", "Total (R$)"]]
tabela["Data da compra"] = pd.to_datetime(tabela["Data da compra"], errors="coerce").dt.strftime("%d/%m/%Y %H:%M")
tabela["Total (R$)"] = tabela["Total (R$)"].map(formatar_moeda)
st.dataframe(tabela, use_container_width=True, hide_index=True, height=min(440, 42 + 36 * len(tabela)))

st.divider()
st.subheader("Detalhes do pedido")
ids_disponiveis = pedidos_pagina["order_id"].astype(str).tolist()
pedido_id = st.selectbox("Selecione um pedido para visualizar os detalhes", ids_disponiveis,
                         format_func=lambda valor: f"Pedido {valor[:8]}...", key="pedido_detalhe_id")
try:
    pedido_df, itens_pedido, avaliacoes_pedido = carregar_detalhes_pedido(pedido_id)
except Exception as erro:
    st.error("Não foi possível carregar os detalhes deste pedido.")
    st.exception(erro)
    st.stop()
if pedido_df.empty:
    st.warning("Pedido não encontrado.")
    st.stop()

pedido = pedido_df.iloc[0]
status_pt = STATUS_PT.get(pedido["order_status"], str(pedido["order_status"]).capitalize())
d1, d2, d3, d4 = st.columns(4)
d1.metric("Status", status_pt)
d2.metric("Total da compra", formatar_moeda(pedido["valor_total"]))
d3.metric("Quantidade de itens", int(pedido["quantidade_itens"]))
data_compra = pd.to_datetime(pedido["order_purchase_timestamp"], errors="coerce")
d4.metric("Data da compra", data_compra.strftime("%d/%m/%Y") if pd.notna(data_compra) else "—")

info1, info2 = st.columns(2)
with info1:
    st.markdown("**Dados do cliente**")
    st.write(f"ID do cliente: {pedido['customer_id']}")
    st.write(f"Cidade: {pedido['customer_city'] or 'Não informado'}")
    st.write(f"Estado: {pedido['customer_state'] or 'Não informado'}")
with info2:
    st.markdown("**Informações de pagamento e entrega**")
    st.write(f"Forma(s) de pagamento: {pedido['formas_pagamento'] or 'Não informado'}")
    st.write(f"Valor pago registrado: {formatar_moeda(pedido['valor_pago'])}")
    estimada = pd.to_datetime(pedido["order_estimated_delivery_date"], errors="coerce")
    entregue = pd.to_datetime(pedido["order_delivered_customer_date"], errors="coerce")
    st.write(f"Data estimada: {estimada.strftime('%d/%m/%Y') if pd.notna(estimada) else 'Não informada'}")
    st.write(f"Data de entrega: {entregue.strftime('%d/%m/%Y') if pd.notna(entregue) else 'Ainda não entregue'}")

st.markdown("**Itens do pedido**")
if not itens_pedido.empty:
    itens_exibicao = itens_pedido.rename(columns={
        "product_id": "ID do produto", "categoria": "Categoria",
        "seller_city": "Cidade do vendedor", "seller_state": "UF vendedor",
        "price": "Preço (R$)", "freight_value": "Frete (R$)",
        "total_item": "Total do item (R$)"
    })
    st.dataframe(itens_exibicao, use_container_width=True, hide_index=True)
else:
    st.info("Não foram encontrados itens associados a este pedido.")

st.markdown("**Avaliação do pedido**")
if not avaliacoes_pedido.empty:
    st.dataframe(avaliacoes_pedido.rename(columns={
        "review_score": "Nota", "review_comment_title": "Título",
        "review_comment_message": "Comentário", "review_creation_date": "Data da avaliação"
    }), use_container_width=True, hide_index=True)
else:
    st.caption("Este pedido não possui avaliação registrada.")

with st.expander("Critérios e observações"):
    st.markdown("""
    - Os dados históricos são consultados diretamente no PostgreSQL, sem carregar todas as tabelas na memória do Streamlit.
    - Os filtros e indicadores são processados no banco de dados.
    - A listagem utiliza paginação SQL com LIMIT e OFFSET.
    - Itens, pagamentos e avaliações são consultados somente para o pedido selecionado.
    - O valor total corresponde à soma dos preços dos itens e do frete; o valor pago é apresentado separadamente.
    - Esta tela é de consulta: os registros históricos do conjunto de dados não são alterados.
    """)
