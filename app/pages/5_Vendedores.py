from pathlib import Path
import sys
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
from auth import exigir_login
from data_loader import carregar_dados
from visual import aplicar_estilo_metricas

st.set_page_config(page_title="Olist | Gestão", page_icon="📊", layout="wide")
exigir_login(pagina_inicial=False)
BASE_DIR = Path(__file__).resolve().parents[1]
LOGO_PATH = BASE_DIR.parent / "assets" / "olist_logo_branco_2024 1.png"

# Exibe a identidade Olist acima do menu de navegação em todas as páginas
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Inter',sans-serif}
.stApp {background:#F3F6FC;color:#101B3F}
.block-container {padding-top:1.5rem;padding-bottom:3rem;max-width:100%}
section[data-testid="stSidebar"] {background:#101B3F}
section[data-testid="stSidebar"] * {color:white}
.topbar {background:linear-gradient(100deg,#0647E8,#1765F5);padding:18px 25px;border-radius:12px;margin-bottom:28px;color:white;font-weight:800;font-size:20px;letter-spacing:.5px}
h1,h2,h3 {color:#101B3F;font-weight:700}
div[data-testid="stMetric"] {background:white;border:1px solid #E5EAF3;border-radius:12px;padding:16px 18px;box-shadow:0 2px 8px rgba(16,27,63,.04);min-width:0}
div[data-testid="stMetricValue"] {color:#0647E8;font-size:1.5rem!important;font-weight:800}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div {border-radius:8px}
.muted-text {color:#64748B;font-size:13px}
hr {border-color:#E5EAF3}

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
""", unsafe_allow_html=True)

aplicar_estilo_metricas()

with st.sidebar:
    st.caption("Projeto acadêmico | UFPB")
st.markdown('<div class="topbar">ADMIN PAINEL | GESTÃO E ANÁLISE</div>', unsafe_allow_html=True)

@st.cache_data(show_spinner="Carregando os dados do e-commerce...")
def obter_dados():
    return carregar_dados()

def carregar_com_tratamento():
    try:
        return obter_dados()
    except FileNotFoundError as erro:
        st.error("Não foi possível localizar os CSVs. Confira a pasta data/raw/.")
        st.code(str(erro))
        st.stop()
    except Exception as erro:
        st.error("Ocorreu um erro ao carregar os dados.")
        st.exception(erro)
        st.stop()

def numero(v, casas=0):
    if pd.isna(v):
        return "—"
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def moeda(v):
    return "R$ " + numero(v, 2)

def busca_id(df, coluna, chave, rotulo):
    with st.form("form_busca_" + chave):
        termo = st.text_input(rotulo, placeholder="Digite ao menos 3 caracteres do ID...", key="termo_" + chave)
        enviar = st.form_submit_button("Buscar ID")
    if enviar:
        st.session_state["termo_aplicado_" + chave] = termo.strip()
    termo = st.session_state.get("termo_aplicado_" + chave, "")
    escolhido = "Todos"
    if len(termo) >= 3:
        serie = df[coluna].dropna().astype(str)
        opcoes = serie[serie.str.contains(termo, case=False, regex=False)].drop_duplicates().head(50).tolist()
        if opcoes:
            escolhido = st.selectbox("Selecione o registro encontrado", ["Todos"] + opcoes, key="selecao_" + chave)
        else:
            st.caption("Nenhum registro encontrado.")
    elif termo:
        st.caption("Digite pelo menos 3 caracteres.")
    return escolhido

st.title("Gestão de Vendedores")
st.markdown('<p class="muted-text">Consulte os vendedores, sua localização e os resultados associados aos pedidos.</p>',unsafe_allow_html=True)
dados=carregar_com_tratamento()
vendedores=dados["vendedores"].copy()
itens=dados["itens_pedido"].copy()
pedidos=dados["pedidos"].copy()
produtos=dados["produtos"].copy()
traducao=dados["traducao_categorias"].copy()
vendedores["seller_state"]=vendedores["seller_state"].fillna("Não informado")
vendedores["seller_city"]=vendedores["seller_city"].fillna("Não informado")
itens["price"]=pd.to_numeric(itens["price"],errors="coerce").fillna(0)
itens["freight_value"]=pd.to_numeric(itens["freight_value"],errors="coerce").fillna(0)
pedidos["order_purchase_timestamp"]=pd.to_datetime(pedidos["order_purchase_timestamp"],errors="coerce")
ip=itens.merge(pedidos[["order_id","order_purchase_timestamp"]],on="order_id",how="left")
res=ip.groupby("seller_id",as_index=False).agg(itens_vendidos=("order_item_id","count"),pedidos=("order_id","nunique"),valor_produtos=("price","sum"),frete=("freight_value","sum"),ultima_venda=("order_purchase_timestamp","max"))
base_completa=vendedores.merge(res,on="seller_id",how="left")
base_completa[["itens_vendidos","pedidos","valor_produtos","frete"]]=base_completa[["itens_vendidos","pedidos","valor_produtos","frete"]].fillna(0)
a,b,c,d=st.columns(4)
a.metric("Vendedores",numero(base_completa["seller_id"].nunique()))
b.metric("Estados",numero(base_completa["seller_state"].nunique()))
c.metric("Itens vendidos",numero(base_completa["itens_vendidos"].sum()))
d.metric("Valor dos produtos",moeda(base_completa["valor_produtos"].sum()))
st.divider(); st.subheader("Pesquisar e filtrar")
f1,f2,f3=st.columns([2,1,1])
with f1: selecionado=busca_id(base_completa,"seller_id","vendedor","Buscar por ID do vendedor")
with f2: estado=st.selectbox("Estado",["Todos"]+sorted(base_completa["seller_state"].unique()),key="vend_estado")
with f3: cidade=st.selectbox("Cidade",["Todas"]+sorted(base_completa["seller_city"].unique()),key="vend_cidade")
base=base_completa.copy()
if selecionado!="Todos": base=base[base["seller_id"].astype(str)==selecionado]
if estado!="Todos": base=base[base["seller_state"]==estado]
if cidade!="Todas": base=base[base["seller_city"]==cidade]
a,b,c=st.columns(3)
a.metric("Vendedores no filtro",numero(len(base))); b.metric("Pedidos associados",numero(base["pedidos"].sum())); c.metric("Média de itens por vendedor",numero(base["itens_vendidos"].mean() if len(base) else 0,1))
st.divider(); st.subheader("Vendedores cadastrados")
limite=st.selectbox("Registros por página",[10,25,50,100],index=1,key="vend_limite")
base=base.sort_values(["seller_state","seller_city","seller_id"])
total=len(base); paginas=max(1,(total+limite-1)//limite)
pagina=st.number_input("Página",min_value=1,max_value=paginas,value=1,step=1,key="vend_pagina")
inicio=(int(pagina)-1)*limite
vis=base.iloc[inicio:inicio+limite].copy()
t=vis[["seller_id","seller_city","seller_state","itens_vendidos","pedidos","valor_produtos","ultima_venda"]].rename(columns={"seller_id":"ID do vendedor","seller_city":"Cidade","seller_state":"Estado","itens_vendidos":"Itens vendidos","pedidos":"Pedidos","valor_produtos":"Produtos (R$)","ultima_venda":"Última venda"})
t["Produtos (R$)"]=t["Produtos (R$)"].map(lambda x:numero(x,2))
st.dataframe(t,use_container_width=True,hide_index=True)
st.caption(f"Exibindo {inicio+1 if total else 0} a {min(inicio+limite,total)} de {total} vendedores.")
if not vis.empty:
    st.divider(); st.subheader("Detalhes do vendedor")
    sid=st.selectbox("Selecione um vendedor desta página",vis["seller_id"].astype(str).tolist(),key="vend_detalhe")
    vendedor=base_completa[base_completa["seller_id"].astype(str)==sid].iloc[0]
    detalhe=ip[ip["seller_id"].astype(str)==sid].merge(produtos[["product_id","product_category_name"]],on="product_id",how="left").merge(traducao,on="product_category_name",how="left")
    detalhe["Categoria"]=detalhe["product_category_name_english"].fillna(detalhe["product_category_name"]).fillna("Sem categoria")
    x,y,z=st.columns(3)
    x.metric("Itens vendidos",numero(vendedor["itens_vendidos"])); y.metric("Pedidos",numero(vendedor["pedidos"])); z.metric("Valor dos produtos",moeda(vendedor["valor_produtos"]))
    st.write(f"**Localização:** {vendedor['seller_city']} · {vendedor['seller_state']}")
    if not detalhe.empty:
        st.dataframe(detalhe[["order_id","order_purchase_timestamp","product_id","Categoria","price","freight_value"]].rename(columns={"order_id":"Pedido","order_purchase_timestamp":"Data","product_id":"Produto","price":"Preço (R$)","freight_value":"Frete (R$)"}),use_container_width=True,hide_index=True)
    else: st.info("Não há itens associados a este vendedor.")
st.download_button("Exportar vendedores filtrados (CSV)",base.to_csv(index=False).encode("utf-8-sig"),"vendedores_olist.csv","text/csv")
with st.expander("Critérios e observações"):
    st.markdown("""
    - seller_id identifica cada vendedor; a base também informa prefixo de CEP, cidade e estado.
    - Itens, pedidos e valores são agregados a partir da tabela de itens dos pedidos.
    - O valor dos produtos não inclui frete.
    - Esta página é de consulta; os registros históricos não são alterados.
    """)
