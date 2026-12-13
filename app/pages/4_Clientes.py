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

st.title("Gestão de Clientes")
st.markdown('<p class="muted-text">Consulte os cadastros, a localização e o histórico de compras dos clientes.</p>',unsafe_allow_html=True)
dados=carregar_com_tratamento()
clientes=dados["clientes"].copy()
pedidos=dados["pedidos"].copy()
itens=dados["itens_pedido"].copy()
clientes["customer_state"]=clientes["customer_state"].fillna("Não informado")
clientes["customer_city"]=clientes["customer_city"].fillna("Não informado")
pedidos["order_purchase_timestamp"]=pd.to_datetime(pedidos["order_purchase_timestamp"],errors="coerce")
itens["price"]=pd.to_numeric(itens["price"],errors="coerce").fillna(0)
itens["freight_value"]=pd.to_numeric(itens["freight_value"],errors="coerce").fillna(0)
ri=itens.groupby("order_id",as_index=False).agg(valor_produtos=("price","sum"),frete=("freight_value","sum"),itens=("order_item_id","count"))
pc=pedidos.merge(ri,on="order_id",how="left").merge(clientes[["customer_id","customer_unique_id","customer_city","customer_state"]],on="customer_id",how="left")
pc[["valor_produtos","frete","itens"]]=pc[["valor_produtos","frete","itens"]].fillna(0)
a,b,c,d=st.columns(4)
a.metric("Clientes únicos",numero(clientes["customer_unique_id"].nunique()))
b.metric("Cadastros",numero(clientes["customer_id"].nunique()))
c.metric("Pedidos",numero(pc["order_id"].nunique()))
d.metric("Estados atendidos",numero(clientes["customer_state"].nunique()))
st.divider()
st.subheader("Pesquisar e filtrar")
f1,f2,f3=st.columns([2,1,1])
with f1: selecionado=busca_id(clientes,"customer_id","cliente","Buscar por ID do cadastro")
with f2: estado=st.selectbox("Estado",["Todos"]+sorted(clientes["customer_state"].unique()),key="cli_estado")
with f3: cidade=st.selectbox("Cidade",["Todas"]+sorted(clientes["customer_city"].unique()),key="cli_cidade")
base=clientes.copy()
if selecionado!="Todos": base=base[base["customer_id"].astype(str)==selecionado]
if estado!="Todos": base=base[base["customer_state"]==estado]
if cidade!="Todas": base=base[base["customer_city"]==cidade]
res=pc.groupby("customer_id",as_index=False).agg(pedidos=("order_id","nunique"),ultima_compra=("order_purchase_timestamp","max"),valor_produtos=("valor_produtos","sum"),frete=("frete","sum"))
base=base.merge(res,on="customer_id",how="left")
base[["pedidos","valor_produtos","frete"]]=base[["pedidos","valor_produtos","frete"]].fillna(0)
a,b,c=st.columns(3)
a.metric("Cadastros no filtro",numero(len(base)))
b.metric("Pedidos associados",numero(base["pedidos"].sum()))
c.metric("Valor de produtos",moeda(base["valor_produtos"].sum()))
st.divider()
st.subheader("Clientes cadastrados")
por_pagina=st.selectbox("Registros por página",[10,25,50,100],index=1,key="cli_limite")
base=base.sort_values(["customer_state","customer_city","customer_id"])
total=len(base); paginas=max(1,(total+por_pagina-1)//por_pagina)
pagina=st.number_input("Página",min_value=1,max_value=paginas,value=1,step=1,key="cli_pagina")
inicio=(int(pagina)-1)*por_pagina
vis=base.iloc[inicio:inicio+por_pagina].copy()
t=vis[["customer_id","customer_unique_id","customer_city","customer_state","pedidos","valor_produtos","ultima_compra"]].rename(columns={"customer_id":"ID do cadastro","customer_unique_id":"ID único do cliente","customer_city":"Cidade","customer_state":"Estado","pedidos":"Pedidos","valor_produtos":"Produtos (R$)","ultima_compra":"Última compra"})
t["Produtos (R$)"]=t["Produtos (R$)"].map(lambda x:numero(x,2))
st.dataframe(t,use_container_width=True,hide_index=True)
st.caption(f"Exibindo {inicio+1 if total else 0} a {min(inicio+por_pagina,total)} de {total} cadastros.")
if not vis.empty:
    st.divider(); st.subheader("Detalhes e histórico")
    cid=st.selectbox("Selecione um cadastro desta página",vis["customer_id"].astype(str).tolist(),key="cli_detalhe")
    hist=pc[pc["customer_id"].astype(str)==cid].sort_values("order_purchase_timestamp",ascending=False)
    x,y,z=st.columns(3)
    x.metric("Pedidos",numero(hist["order_id"].nunique())); y.metric("Produtos",moeda(hist["valor_produtos"].sum())); z.metric("Frete",moeda(hist["frete"].sum()))
    if not hist.empty:
        st.dataframe(hist[["order_id","order_purchase_timestamp","order_status","valor_produtos","frete"]].rename(columns={"order_id":"Pedido","order_purchase_timestamp":"Data","order_status":"Status","valor_produtos":"Produtos (R$)","frete":"Frete (R$)"}),use_container_width=True,hide_index=True)
    else: st.info("Não há pedidos associados a este cadastro.")
st.download_button("Exportar clientes filtrados (CSV)",base.to_csv(index=False).encode("utf-8-sig"),"clientes_olist.csv","text/csv")
with st.expander("Critérios e observações"):
    st.markdown("""
    - customer_id identifica o cadastro associado ao pedido; customer_unique_id identifica o cliente de forma única.
    - Um mesmo customer_unique_id pode aparecer em mais de um cadastro.
    - Os indicadores de compras são agregados a partir dos pedidos e itens relacionados.
    - Esta página é de consulta; os dados históricos não são alterados. A persistência de operações será implementada na integração com PostgreSQL.
    """)
