
from pathlib import Path
import sys
import uuid

import pandas as pd
import streamlit as st


# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="Olist | Produtos",
    page_icon="📦",
    layout="wide"
)
APP_DIR = Path(__file__).resolve().parents[1]

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

# OLIST_AUTH_START
from auth import exigir_login, usuario_admin
exigir_login(pagina_inicial=False)
# OLIST_AUTH_END

from data_loader import carregar_dados
from visual import aplicar_estilo_metricas
from database import executar

BASE_DIR = Path(__file__).resolve().parents[1]
LOGO_PATH = BASE_DIR.parent / "assets" / "olist_logo_branco_2024 1.png"

# Exibe a identidade Olist acima do menu de navegação em todas as páginas
if LOGO_PATH.exists():
    st.logo(str(LOGO_PATH), size="large")


# =========================================================
# IDENTIDADE VISUAL
# =========================================================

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
        font-size: 1.5rem !important;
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
    unsafe_allow_html=True
)

aplicar_estilo_metricas()


# =========================================================
# MENU LATERAL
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

@st.cache_data(ttl=600, show_spinner="Carregando produtos...")
def obter_dados(versao_cache="status_produto_v2"):
    return carregar_dados()


st.title("Gestão de Produtos")

mensagem_cadastro = st.session_state.pop("mensagem_cadastro_produto", None)
if mensagem_cadastro:
    st.success(mensagem_cadastro)

erro_cadastro = st.session_state.pop("erro_cadastro_produto", None)
if erro_cadastro:
    st.error("Não foi possível cadastrar o produto no PostgreSQL.")
    st.code(erro_cadastro)

st.markdown(
    '<p class="muted-text">'
    'Consulte, cadastre e gerencie os produtos do e-commerce Olist.'
    '</p>',
    unsafe_allow_html=True
)

try:
    dados = obter_dados()
    produtos_originais = dados["produtos"].copy()
    produtos_originais = produtos_originais[produtos_originais["product_ativo"] == True].copy()
    traducao = dados["traducao_categorias"].copy()

except FileNotFoundError as erro:
    st.error(
        "Não foi possível localizar os arquivos CSV. "
        "Confira a pasta data/raw/."
    )
    st.code(str(erro))
    st.stop()

except Exception as erro:
    st.error("Erro ao carregar os dados.")
    st.exception(erro)
    st.stop()


# =========================================================
# PREPARAÇÃO DOS DADOS
# =========================================================

colunas_numericas = [
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

for coluna in colunas_numericas:
    if coluna in produtos_originais.columns:
        produtos_originais[coluna] = pd.to_numeric(
            produtos_originais[coluna],
            errors="coerce"
        )

produtos_originais["product_category_name"] = (
    produtos_originais["product_category_name"].fillna("Sem categoria")
)

produtos_originais["categoria_exibicao"] = (
    produtos_originais["product_category_name"]
    .astype(str)
    .str.replace("_", " ")
    .str.capitalize()
)

# Acrescenta a tradução em inglês como informação complementar.
if {
    "product_category_name",
    "product_category_name_english"
}.issubset(traducao.columns):

    mapa_traducao = dict(
        zip(
            traducao["product_category_name"],
            traducao["product_category_name_english"]
        )
    )

    produtos_originais["categoria_ingles"] = (
        produtos_originais["product_category_name"]
        .map(mapa_traducao)
        .fillna("Não traduzida")
    )


# =========================================================
# SESSION STATE
# =========================================================

if "produtos_cadastrados" not in st.session_state:
    st.session_state.produtos_cadastrados = (
        produtos_originais.copy()
    )

if "produto_selecionado" not in st.session_state:
    st.session_state.produto_selecionado = None

if "produto_edicao" not in st.session_state:
    st.session_state.produto_edicao = None


produtos = st.session_state.produtos_cadastrados.copy()


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def formatar_numero(valor, casas=0):
    if pd.isna(valor):
        return "—"

    return (
        f"{valor:,.{casas}f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def obter_produto(produto_id):
    resultado = produtos[
        produtos["product_id"].astype(str) == str(produto_id)
    ]

    if resultado.empty:
        return None

    return resultado.iloc[0]


def formatar_categoria(categoria):
    if pd.isna(categoria) or categoria == "":
        return "Sem categoria"

    return str(categoria).replace("_", " ").capitalize()


# =========================================================
# INDICADORES
# =========================================================

total_produtos = len(produtos)

total_categorias = produtos[
    "product_category_name"
].nunique()

peso_medio = produtos["product_weight_g"].mean()

media_fotos = produtos["product_photos_qty"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total de produtos",
    formatar_numero(total_produtos)
)

col2.metric(
    "Categorias cadastradas",
    formatar_numero(total_categorias)
)

col3.metric(
    "Peso médio",
    f"{formatar_numero(peso_medio, 1)} g"
)

col4.metric(
    "Média de fotos",
    formatar_numero(media_fotos, 1)
)


# =========================================================
# CADASTRO DE PRODUTO
# =========================================================

st.divider()

st.subheader("Cadastro de produto")

with st.expander("＋ Cadastrar novo produto"):

    with st.form("form_novo_produto"):

        categorias_existentes = sorted(
            produtos["product_category_name"]
            .dropna()
            .unique()
            .tolist()
        )

        categorias_existentes = [
            c for c in categorias_existentes
            if c != "Sem categoria"
        ]

        categoria_nova = st.selectbox(
            "Categoria",
            options=categorias_existentes,
            index=None,
            placeholder="Selecione uma categoria"
        )

        st.markdown("**Características do produto**")

        c1, c2, c3 = st.columns(3)

        with c1:
            peso = st.number_input(
                "Peso (g)",
                min_value=0.0,
                value=0.0,
                step=10.0
            )

        with c2:
            comprimento = st.number_input(
                "Comprimento (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

        with c3:
            altura = st.number_input(
                "Altura (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

        c4, c5 = st.columns(2)

        with c4:
            largura = st.number_input(
                "Largura (cm)",
                min_value=0.0,
                value=0.0,
                step=1.0
            )

        with c5:
            fotos = st.number_input(
                "Quantidade de fotos",
                min_value=0,
                value=0,
                step=1
            )

        cadastrar = st.form_submit_button(
            "Cadastrar produto",
            type="primary",
            disabled=not usuario_admin(),
            use_container_width=True
        )



    # O processamento fica fora do formulário para que o feedback seja
    # exibido corretamente após o envio.
    if cadastrar:
        if categoria_nova is None:
            st.session_state["erro_cadastro_produto"] = (
                "Selecione uma categoria antes de cadastrar."
            )
            st.rerun()
        else:
            novo_id = uuid.uuid4().hex
            try:
                executar(
                    """
                    INSERT INTO olist.produtos (
                        product_id,
                        product_category_name,
                        product_name_lenght,
                        product_description_lenght,
                        product_photos_qty,
                        product_weight_g,
                        product_length_cm,
                        product_height_cm,
                        product_width_cm
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        novo_id,
                        categoria_nova,
                        None,
                        None,
                        int(fotos),
                        int(peso),
                        int(comprimento),
                        int(altura),
                        int(largura),
                    ),
                )
                st.cache_data.clear()
                st.session_state.pop("produtos_cadastrados", None)
                st.session_state["mensagem_cadastro_produto"] = (
                    f"Produto {novo_id} cadastrado no PostgreSQL com sucesso!"
                )
                st.rerun()
            except Exception as erro:
                st.session_state["erro_cadastro_produto"] = (
                    f"{type(erro).__name__}: {erro}"
                )
                st.rerun()


# =========================================================
# FILTROS
# =========================================================

st.divider()
st.subheader("Catálogo de produtos")

f1, f2, f3 = st.columns([2, 1.5, 1])

with f1:
    st.markdown("**Buscar produto pelo ID**")
    with st.form("form_busca_id_produto"):
        termo_id_produto = st.text_input(
            "ID do produto",
            placeholder="Digite ao menos 3 caracteres...",
            key="termo_id_produto",
            label_visibility="collapsed",
        )
        buscar_produto = st.form_submit_button("Buscar ID")

    if buscar_produto:
        st.session_state["termo_id_produto_aplicado"] = termo_id_produto.strip()

    termo_aplicado_produto = st.session_state.get("termo_id_produto_aplicado", "")
    produto_selecionado_filtro = "Todos"

    if len(termo_aplicado_produto) >= 3:
        ids_encontrados = produtos["product_id"].dropna().astype(str)
        opcoes_produto = (
            ids_encontrados[
                ids_encontrados.str.contains(
                    termo_aplicado_produto,
                    case=False,
                    regex=False,
                )
            ]
            .drop_duplicates()
            .head(50)
            .tolist()
        )

        if opcoes_produto:
            produto_selecionado_filtro = st.selectbox(
                "Selecione o produto encontrado",
                options=["Todos"] + opcoes_produto,
                key="selecao_produto_filtro",
            )
        else:
            st.caption("Nenhum produto encontrado com esse trecho do ID.")
    elif termo_aplicado_produto:
        st.caption("Digite pelo menos 3 caracteres para pesquisar.")

with f2:
    categorias = sorted(
        produtos["product_category_name"]
        .dropna()
        .unique()
        .tolist()
    )

    categoria_filtro = st.selectbox(
        "Categoria",
        ["Todas"] + categorias
    )

with f3:
    quantidade_por_pagina = st.selectbox(
        "Produtos por página",
        [10, 25, 50, 100],
        index=1
    )


# Filtro de peso
peso_minimo = produtos["product_weight_g"].min()
peso_maximo = produtos["product_weight_g"].max()

if pd.notna(peso_minimo) and pd.notna(peso_maximo):
    with st.expander("Mais filtros"):
        faixa_peso = st.slider(
            "Faixa de peso (g)",
            min_value=float(peso_minimo),
            max_value=float(peso_maximo),
            value=(float(peso_minimo), float(peso_maximo))
        )
else:
    faixa_peso = None


# =========================================================
# APLICAÇÃO DOS FILTROS
# =========================================================

produtos_filtrados = produtos.copy()

if produto_selecionado_filtro != "Todos":
    produtos_filtrados = produtos_filtrados[
        produtos_filtrados["product_id"].astype(str)
        == produto_selecionado_filtro
    ]

if categoria_filtro != "Todas":
    produtos_filtrados = produtos_filtrados[
        produtos_filtrados["product_category_name"]
        == categoria_filtro
    ]

if faixa_peso is not None:
    produtos_filtrados = produtos_filtrados[
        produtos_filtrados["product_weight_g"].between(
            faixa_peso[0],
            faixa_peso[1]
        )
    ]

total_filtrado = len(produtos_filtrados)


# =========================================================
# PAGINAÇÃO
# =========================================================

if "pagina_produtos" not in st.session_state:
    st.session_state.pagina_produtos = 1

total_paginas = max(
    1,
    (total_filtrado + quantidade_por_pagina - 1)
    // quantidade_por_pagina
)

if st.session_state.pagina_produtos > total_paginas:
    st.session_state.pagina_produtos = total_paginas

inicio = (
    st.session_state.pagina_produtos - 1
) * quantidade_por_pagina

fim = inicio + quantidade_por_pagina

produtos_pagina = produtos_filtrados.iloc[inicio:fim].copy()


# =========================================================
# TABELA DE PRODUTOS
# =========================================================

st.caption(
    f"{total_filtrado:,} produtos encontrados."
    .replace(",", ".")
)

if produtos_pagina.empty:

    st.info("Nenhum produto encontrado com os filtros selecionados.")

else:

    tabela = produtos_pagina[[
        "product_id",
        "categoria_exibicao",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
        "product_photos_qty"
    ]].copy()

    tabela = tabela.rename(columns={
        "product_id": "ID do produto",
        "categoria_exibicao": "Categoria",
        "product_weight_g": "Peso (g)",
        "product_length_cm": "Comprimento (cm)",
        "product_height_cm": "Altura (cm)",
        "product_width_cm": "Largura (cm)",
        "product_photos_qty": "Fotos"
    })

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        height=450,
        column_config={
            "ID do produto": st.column_config.TextColumn(
                "ID do produto",
                width="large"
            ),
            "Categoria": st.column_config.TextColumn(
                "Categoria",
                width="medium"
            ),
            "Peso (g)": st.column_config.NumberColumn(
                "Peso (g)",
                format="%.0f"
            ),
            "Comprimento (cm)": st.column_config.NumberColumn(
                "Comprimento (cm)",
                format="%.1f"
            ),
            "Altura (cm)": st.column_config.NumberColumn(
                "Altura (cm)",
                format="%.1f"
            ),
            "Largura (cm)": st.column_config.NumberColumn(
                "Largura (cm)",
                format="%.1f"
            )
        }
    )


# =========================================================
# CONTROLE DE PÁGINAS
# =========================================================

if total_filtrado > 0:

    st.write("")

    p1, p2, p3 = st.columns([2, 2, 2])

    with p1:
        st.caption(
            f"Página {st.session_state.pagina_produtos} "
            f"de {total_paginas}"
        )

    with p2:
        st.caption(
            f"Exibindo {len(produtos_pagina)} de "
            f"{total_filtrado} produtos"
        )

    with p3:
        anterior, proxima = st.columns(2)

        with anterior:
            if st.button(
                "← Anterior",
                disabled=st.session_state.pagina_produtos <= 1,
                use_container_width=True
            ):
                st.session_state.pagina_produtos -= 1
                st.rerun()

        with proxima:
            if st.button(
                "Próxima →",
                disabled=st.session_state.pagina_produtos >= total_paginas,
                use_container_width=True
            ):
                st.session_state.pagina_produtos += 1
                st.rerun()


# =========================================================
# VISUALIZAÇÃO E GERENCIAMENTO
# =========================================================

st.divider()
st.subheader("Detalhes e gerenciamento")

ids_produtos = produtos_pagina["product_id"].astype(str).tolist()

if not ids_produtos:

    st.info("Não há produtos disponíveis para selecionar.")

else:

    produto_id = st.selectbox(
        "Selecione um produto",
        options=ids_produtos,
        format_func=lambda x: f"Produto {x}",
        key="produto_detalhe"
    )

    produto = obter_produto(produto_id)

    if produto is not None:

        st.markdown(f"### Produto {produto_id}")

        d1, d2, d3 = st.columns(3)

        d1.metric(
            "Categoria",
            formatar_categoria(
                produto["product_category_name"]
            )
        )

        d2.metric(
            "Peso",
            f"{formatar_numero(produto['product_weight_g'])} g"
        )

        d3.metric(
            "Quantidade de fotos",
            formatar_numero(produto["product_photos_qty"])
        )

        st.markdown("**Dimensões do produto**")

        dim1, dim2, dim3 = st.columns(3)

        dim1.metric(
            "Comprimento",
            f"{formatar_numero(produto['product_length_cm'], 1)} cm"
        )

        dim2.metric(
            "Altura",
            f"{formatar_numero(produto['product_height_cm'], 1)} cm"
        )

        dim3.metric(
            "Largura",
            f"{formatar_numero(produto['product_width_cm'], 1)} cm"
        )

        # -------------------------------------------------
        # AÇÕES
        # -------------------------------------------------

        a1, a2, a3 = st.columns(3)

        with a1:
            editar = st.button(
                "✏️ Editar produto",
                disabled=not usuario_admin(),
                use_container_width=True
            )

        with a2:
            excluir = st.button(
                "🗑️ Excluir produto",
                disabled=not usuario_admin(),
                use_container_width=True
            )

        with a3:
            st.download_button(
                "↓ Exportar produto",
                data=produto.to_frame().T.to_csv(
                    index=False,
                    encoding="utf-8-sig"
                ),
                file_name=f"produto_{produto_id}.csv",
                mime="text/csv",
                use_container_width=True
            )

        if editar:
            st.session_state.produto_edicao = produto_id
            st.rerun()

        if excluir:
            st.session_state.produto_edicao = None
            st.session_state.produto_para_excluir = produto_id
            st.rerun()

        # -------------------------------------------------
        # FORMULÁRIO DE EDIÇÃO
        # -------------------------------------------------

        if st.session_state.produto_edicao == produto_id:

            st.divider()
            st.markdown("**Editar informações do produto**")

            categorias_edicao = sorted(
                produtos["product_category_name"]
                .dropna()
                .unique()
                .tolist()
            )

            categoria_atual = produto["product_category_name"]

            with st.form("form_editar_produto"):

                nova_categoria = st.selectbox(
                    "Categoria",
                    categorias_edicao,
                    index=categorias_edicao.index(categoria_atual)
                )

                e1, e2, e3 = st.columns(3)

                with e1:
                    novo_peso = st.number_input(
                        "Peso (g)",
                        min_value=0.0,
                        value=float(produto["product_weight_g"])
                        if pd.notna(produto["product_weight_g"]) else 0.0
                    )

                with e2:
                    novo_comprimento = st.number_input(
                        "Comprimento (cm)",
                        min_value=0.0,
                        value=float(produto["product_length_cm"])
                        if pd.notna(produto["product_length_cm"]) else 0.0
                    )

                with e3:
                    nova_altura = st.number_input(
                        "Altura (cm)",
                        min_value=0.0,
                        value=float(produto["product_height_cm"])
                        if pd.notna(produto["product_height_cm"]) else 0.0
                    )

                nova_largura = st.number_input(
                    "Largura (cm)",
                    min_value=0.0,
                    value=float(produto["product_width_cm"])
                    if pd.notna(produto["product_width_cm"]) else 0.0
                )

                salvar = st.form_submit_button(
                    "Salvar alterações",
                    type="primary",
                    use_container_width=True
                )

                if salvar:
                    try:
                        executar(
                            """
                            UPDATE olist.produtos
                            SET product_category_name = %s,
                                product_weight_g = %s,
                                product_length_cm = %s,
                                product_height_cm = %s,
                                product_width_cm = %s
                            WHERE product_id = %s
                            """,
                            (
                                nova_categoria,
                                int(novo_peso),
                                int(novo_comprimento),
                                int(nova_altura),
                                int(nova_largura),
                                produto_id,
                            ),
                        )
                        st.cache_data.clear()
                        st.session_state.pop("produtos_cadastrados", None)
                        st.session_state.produto_edicao = None
                        st.session_state["mensagem_cadastro_produto"] = "Produto atualizado no PostgreSQL com sucesso!"
                        st.rerun()
                    except Exception as erro:
                        st.session_state["erro_cadastro_produto"] = f"{type(erro).__name__}: {erro}"
                        st.rerun()

        # -------------------------------------------------
        # CONFIRMAÇÃO DE EXCLUSÃO
        # -------------------------------------------------

        if st.session_state.get("produto_para_excluir") == produto_id:

            st.warning(
                "Atenção: você está prestes a remover este produto do catálogo ativo."
            )
            st.caption(
                "Se houver itens de pedidos vinculados, o produto será inativado "
                "para preservar o histórico. Caso contrário, será excluído definitivamente."
            )

            confirmar = st.checkbox(
                "Confirmo que desejo excluir este produto.",
                key=f"confirmar_{produto_id}"
            )

            c1, c2 = st.columns(2)

            with c1:
                if st.button(
                    "Cancelar exclusão",
                    use_container_width=True
                ):
                    st.session_state.produto_para_excluir = None
                    st.rerun()

            with c2:
                if st.button(
                    "Confirmar exclusão",
                    type="primary",
                    disabled=not confirmar,
                    use_container_width=True
                ):

                    try:
                        from database import consultar_df
                        vinculos = consultar_df(
                            "SELECT EXISTS (SELECT 1 FROM olist.itens WHERE product_id = %s) AS possui_pedidos",
                            (produto_id,)
                        )
                        if bool(vinculos.iloc[0]["possui_pedidos"]):
                            executar(
                                "UPDATE olist.produtos SET product_ativo = FALSE WHERE product_id = %s",
                                (produto_id,),
                            )
                            mensagem = "Produto inativado. O histórico dos pedidos foi preservado."
                        else:
                            executar(
                                "DELETE FROM olist.produtos WHERE product_id = %s",
                                (produto_id,),
                            )
                            mensagem = "Produto excluído definitivamente."
                        st.cache_data.clear()
                        st.session_state.pop("produtos_cadastrados", None)
                        st.session_state.produto_para_excluir = None
                        st.session_state.produto_edicao = None
                        st.session_state["mensagem_cadastro_produto"] = mensagem
                        st.rerun()
                    except Exception as erro:
                        st.session_state["erro_cadastro_produto"] = f"{type(erro).__name__}: {erro}"
                        st.rerun()


# =========================================================
# OBSERVAÇÕES
# =========================================================

st.divider()

with st.expander("Critérios e observações"):

    st.markdown(
        """
        - Os produtos são carregados do arquivo original da Olist.
        - As categorias são apresentadas com uma formatação mais legível.
        - O peso e as dimensões são apresentados conforme os campos
          disponíveis na base de dados.
        - Produtos sem categoria ou sem informações dimensionais
          são preservados.
        - Novos produtos são cadastrados diretamente no PostgreSQL.
        - Cadastro, edição e exclusão são persistidos no PostgreSQL.\n        - A exclusão de produtos vinculados a itens de pedidos é bloqueada pelas chaves estrangeiras.
        """
    )