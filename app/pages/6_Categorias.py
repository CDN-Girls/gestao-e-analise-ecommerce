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

st.title("Gestão de Categorias")
st.markdown('<p class="muted-text">Explore as categorias do catálogo e acompanhe sua participação nas vendas.</p>',unsafe_allow_html=True)
dados=carregar_com_tratamento()
produtos=dados["produtos"].copy()
traducao=dados["traducao_categorias"].drop_duplicates("product_category_name").copy()
itens=dados["itens_pedido"].copy()
produtos["product_category_name"]=produtos["product_category_name"].fillna("sem_categoria")
produtos=produtos.merge(traducao,on="product_category_name",how="left")
produtos["categoria_exibicao"]=produtos["product_category_name_english"].fillna(produtos["product_category_name"]).replace({"sem_categoria":"Sem categoria"}).astype(str)
itens["price"]=pd.to_numeric(itens["price"],errors="coerce").fillna(0)
itens["freight_value"]=pd.to_numeric(itens["freight_value"],errors="coerce").fillna(0)
itens_cat=itens.merge(produtos[["product_id","categoria_exibicao","product_category_name"]],on="product_id",how="left")
itens_cat["categoria_exibicao"]=itens_cat["categoria_exibicao"].fillna("Sem categoria")
rp=produtos.groupby("categoria_exibicao",as_index=False).agg(produtos=("product_id","nunique"))
rv=itens_cat.groupby("categoria_exibicao",as_index=False).agg(itens_vendidos=("order_item_id","count"),pedidos=("order_id","nunique"),valor_produtos=("price","sum"),frete=("freight_value","sum"))
base=rp.merge(rv,on="categoria_exibicao",how="left")
base[["itens_vendidos","pedidos","valor_produtos","frete"]]=base[["itens_vendidos","pedidos","valor_produtos","frete"]].fillna(0)
a,b,c,d=st.columns(4)
a.metric("Categorias",numero(base["categoria_exibicao"].nunique()))
b.metric("Produtos",numero(produtos["product_id"].nunique()))
c.metric("Itens vendidos",numero(base["itens_vendidos"].sum()))
d.metric("Valor dos produtos",moeda(base["valor_produtos"].sum()))
st.divider(); st.subheader("Pesquisar e ordenar")
f1,f2=st.columns([2,1])
with f1: termo=st.text_input("Buscar categoria",placeholder="Digite o nome da categoria...",key="cat_busca").strip().lower()
with f2: ordem=st.selectbox("Ordenar por",["Maior número de produtos","Mais itens vendidos","Maior valor vendido","Nome (A–Z)"],key="cat_ordem")
filtrado=base.copy()
if termo: filtrado=filtrado[filtrado["categoria_exibicao"].str.lower().str.contains(termo,regex=False)]
if ordem=="Maior número de produtos": filtrado=filtrado.sort_values("produtos",ascending=False)
elif ordem=="Mais itens vendidos": filtrado=filtrado.sort_values("itens_vendidos",ascending=False)
elif ordem=="Maior valor vendido": filtrado=filtrado.sort_values("valor_produtos",ascending=False)
else: filtrado=filtrado.sort_values("categoria_exibicao")
st.divider(); st.subheader("Categorias do catálogo")
t=filtrado.rename(columns={"categoria_exibicao":"Categoria","produtos":"Produtos cadastrados","itens_vendidos":"Itens vendidos","pedidos":"Pedidos","valor_produtos":"Produtos (R$)","frete":"Frete associado (R$)"})
for col in ["Produtos (R$)","Frete associado (R$)"]: t[col]=t[col].map(lambda x:numero(x,2))
st.dataframe(t,use_container_width=True,hide_index=True)
st.caption(f"{len(filtrado)} categorias encontradas.")
if not filtrado.empty:
    st.divider(); st.subheader("Detalhes da categoria")
    cat=st.selectbox("Selecione uma categoria",filtrado["categoria_exibicao"].tolist(),key="cat_detalhe")
    pcat=produtos[produtos["categoria_exibicao"]==cat]
    icat=itens_cat[itens_cat["categoria_exibicao"]==cat]
    x,y,z=st.columns(3)
    x.metric("Produtos",numero(pcat["product_id"].nunique())); y.metric("Itens vendidos",numero(icat["order_item_id"].count())); z.metric("Valor dos produtos",moeda(icat["price"].sum()))
    colunas=[c for c in ["product_id","product_name_lenght","product_description_lenght","product_photos_qty","product_weight_g"] if c in pcat.columns]
    st.dataframe(pcat[colunas].rename(columns={"product_id":"ID do produto","product_name_lenght":"Tamanho do nome","product_description_lenght":"Tamanho da descrição","product_photos_qty":"Quantidade de fotos","product_weight_g":"Peso (g)"}),use_container_width=True,hide_index=True)
st.download_button("Exportar categorias (CSV)",filtrado.to_csv(index=False).encode("utf-8-sig"),"categorias_olist.csv","text/csv")
with st.expander("Critérios e observações"):
    st.markdown("""
    - O conjunto Olist não possui uma tabela independente de categorias; elas são derivadas do cadastro de produtos.
    - A tradução em inglês é utilizada quando disponível; sem tradução, o nome original é mantido.
    - O desempenho comercial é calculado pelos itens dos pedidos; o frete é apresentado separadamente.
    - A quantidade de produtos considera product_id distintos por categoria.
    - Esta página é de consulta e não altera os registros históricos.
    """)
