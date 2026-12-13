# Olist | Sistema de Gestão e Análise de E-commerce

<p align="center">
  <img src="assets/olist_logo_branco_2024%201.png" alt="Olist" width="180">
</p>

<p align="center">
  <strong>Do dado à decisão: modelagem relacional, qualidade de dados e análise de e-commerce.</strong>
  <br>
  Projeto acadêmico desenvolvido na Universidade Federal da Paraíba (UFPB)
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white" alt="Pandas">
  <img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly&logoColor=white" alt="Plotly">
  <img src="https://img.shields.io/badge/Status-Implementado-238636" alt="Status do projeto">
</p>

<p align="center">
  <a href="#sobre-o-projeto">Sobre</a> ·
  <a href="#funcionalidades">Funcionalidades</a> ·
  <a href="#arquitetura-e-tecnologias">Tecnologias</a> ·
  <a href="#banco-de-dados">Banco de dados</a> ·
  <a href="#como-executar">Como executar</a>
</p>

---

## Sobre o projeto

O **Olist | Sistema de Gestão e Análise de E-commerce** é uma aplicação acadêmica desenvolvida para organizar, consultar e analisar dados de uma operação de comércio eletrônico.

A solução utiliza o *Brazilian E-Commerce Public Dataset by Olist* como fonte de dados. O trabalho percorreu as etapas de exploração e preparação dos arquivos, modelagem entidade-relacionamento, normalização, implementação do banco relacional no PostgreSQL, validação de integridade e qualidade e desenvolvimento de uma aplicação web interativa com Streamlit.

A aplicação utiliza o PostgreSQL como fonte central de dados e reúne indicadores, consultas por módulo e recursos de gerenciamento do catálogo de produtos.

### Objetivos

- Explorar a estrutura e a qualidade dos dados de e-commerce.
- Identificar entidades, atributos, chaves e relacionamentos.
- Construir e normalizar um modelo relacional.
- Implementar o banco de dados com restrições de integridade.
- Preparar e carregar os dados nas tabelas do PostgreSQL.
- Criar consultas, indicadores e visualizações para análise da operação.
- Desenvolver uma interface para consulta e gerenciamento de informações.

## Visão geral da aplicação

O painel inicial reúne indicadores para acompanhamento da operação e oferece acesso rápido aos módulos do sistema.

**Indicadores apresentados:**
- Total de pedidos.
- Faturamento de produtos.
- Quantidade de clientes.
- Quantidade de produtos.
- Quantidade de vendedores.
- Itens vendidos.
- Ticket médio.
- Evolução mensal da quantidade de pedidos.

## Funcionalidades

### Painel e análise

- Visão geral dos principais indicadores do e-commerce.
- Gráfico de evolução mensal dos pedidos.
- Indicadores calculados a partir dos dados consultados no PostgreSQL.

### Módulos do sistema

| Módulo | Funcionalidade |
|---|---|
| **Dashboard** | Visão analítica e acompanhamento dos indicadores. |
| **Pedidos** | Consulta de pedidos, status, pagamentos e informações de entrega. |
| **Produtos** | Consulta e gerenciamento do catálogo de produtos. |
| **Clientes** | Consulta de cadastros e informações de localização dos clientes. |
| **Vendedores** | Consulta de vendedores e informações associadas. |
| **Categorias** | Exploração das categorias de produtos. |

### Gerenciamento de produtos — CRUD

A aplicação oferece operações de criação, leitura, atualização e exclusão/inativação de produtos.

| Operação | Comportamento |
|---|---|
| **Create** | Cadastra um novo produto no PostgreSQL. |
| **Read** | Consulta e apresenta os dados dos produtos. |
| **Update** | Atualiza os atributos de um produto existente. |
| **Delete** | Remove o produto do catálogo ativo; a ação respeita os vínculos com pedidos. |

**Como funciona a exclusão:** quando o produto possui itens de pedidos vinculados, ele é marcado como inativo por meio do campo `product_ativo`. O registro permanece no PostgreSQL, mas deixa de aparecer na listagem ativa da aplicação, preservando o histórico das transações e a integridade referencial. Quando não há itens vinculados, a aplicação permite a exclusão física do registro.



### Autenticação e controle de acesso

A aplicação possui uma tela de login e dois perfis de acesso:

| Perfil | Permissões |
|---|---|
| **Administrador** | Acesso às páginas do sistema e às operações de gerenciamento de produtos, conforme as permissões implementadas na interface. |
| **Visitante** | Acesso às funcionalidades de consulta, sem as operações administrativas de gerenciamento. |

A autenticação é implementada em `app/auth.py`. As credenciais são lidas pelo Streamlit Secrets nas seções `[auth.admin]` e `[auth.visitante]`. As senhas não são armazenadas em texto puro: o sistema compara hashes no formato PBKDF2-SHA256. A sessão autenticada mantém o nome de usuário e o perfil, exibidos na barra lateral.

O botão **Sair da conta** limpa os dados da sessão com `st.session_state.clear()` e reinicia a execução com `st.rerun()`. Essa implementação evita a navegação por caminho de página que provocava `StreamlitPageNotFoundError` no Streamlit Cloud. Quando não há sessão válida, a tela de login é apresentada na página acessada.

**Configuração:** além da seção `[postgresql]`, o arquivo `.streamlit/secrets.toml` deve conter as seções `[auth.admin]` e `[auth.visitante]`, cada uma com `usuario` e `senha_hash`. Consulte a etapa 7 para gerar os hashes. Nunca publique credenciais ou o arquivo de secrets no GitHub.

## Arquitetura e tecnologias

O projeto utiliza uma organização em camadas para separar a interface, as consultas, o acesso aos dados e as regras da aplicação.

| Tecnologia | Utilização |
|---|---|
| **Python** | Linguagem principal do projeto. |
| **Pandas** | Leitura, preparação e manipulação dos dados. |
| **PostgreSQL** | Armazenamento relacional e integridade dos dados. |
| **SQL** | Criação de tabelas, relacionamentos, restrições, views e consultas. |
| **Streamlit** | Construção da aplicação web interativa. |
| **Plotly** | Gráficos e visualizações. |
| **Psycopg2** | Comunicação entre Python e PostgreSQL. |
| **Jupyter Notebook** | Exploração e preparação dos dados. |
| **DBeaver** | Administração e validação do banco. |
| **Git e GitHub** | Versionamento e colaboração. |

### Fluxo da solução

```text
Dataset Olist (CSV)
       │
       ▼
Exploração e preparação
(Pandas / Jupyter Notebook)
       │
       ▼
Arquivos processados
       │
       ▼
Carga e validação
(Python / SQL)
       │
       ▼
PostgreSQL
Banco: gestao_ecommerce
Schema: olist
       │
       ▼
Camada de acesso aos dados
(app/database.py / app/data_loader.py)
       │
       ▼
Aplicação Streamlit
Painel · Pedidos · Produtos · Clientes · Vendedores · Categorias
```

## Base de dados

A fonte utilizada é o **[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)**, disponibilizado no Kaggle.

O conjunto original contém nove arquivos CSV:

| Arquivo | Conteúdo |
|---|---|
| `olist_customers_dataset.csv` | Cadastros e localização dos clientes. |
| `olist_orders_dataset.csv` | Pedidos, status e datas do processo de compra. |
| `olist_order_items_dataset.csv` | Itens, produtos e vendedores associados aos pedidos. |
| `olist_products_dataset.csv` | Produtos e seus atributos. |
| `olist_sellers_dataset.csv` | Cadastros e localização dos vendedores. |
| `olist_order_payments_dataset.csv` | Formas, parcelas e valores dos pagamentos. |
| `olist_order_reviews_dataset.csv` | Avaliações e comentários dos pedidos. |
| `olist_geolocation_dataset.csv` | Coordenadas geográficas associadas aos prefixos de CEP. |
| `product_category_name_translation.csv` | Tradução dos nomes das categorias. |

Os CSVs originais e os arquivos processados não são versionados no GitHub. Cada pessoa que clonar o repositório deverá baixar a base no Kaggle e preparar os arquivos localmente.

### Organização dos dados no computador

Depois de baixar e extrair os arquivos, organize-os da seguinte forma:

```text
data/
├── raw/          # Nove CSVs originais baixados do Kaggle
└── processed/    # Arquivos preparados para a carga no PostgreSQL
```

O notebook `notebooks/02_preparacao_dados.ipynb` contém a etapa de preparação. Consulte também o [guia da pasta de dados](data/README.md).

## Banco de dados

A implementação utiliza:

- **SGBD:** PostgreSQL.
- **Banco:** `gestao_ecommerce`.
- **Schema:** `olist`.
- **Tabelas relacionais:** 12.
- **Chaves estrangeiras:** 12.
- **Views:** 6 — duas analíticas e quatro de qualidade de dados.

### Tabelas do schema `olist`

| Tabela | Responsabilidade |
|---|---|
| `pessoas` | Identificação única das pessoas consumidoras. |
| `clientes` | Cadastro dos clientes e informações de localização. |
| `vendedores` | Cadastro e localização dos vendedores. |
| `pedidos` | Informações, datas e status dos pedidos. |
| `itens` | Itens que compõem cada pedido. |
| `produtos` | Catálogo e atributos dos produtos. |
| `pagamentos` | Informações de pagamento dos pedidos. |
| `avaliacoes` | Dados das avaliações. |
| `avaliacao_pedido` | Associação entre avaliações e pedidos. |
| `categorias` | Categorias de produtos e suas traduções. |
| `prefixos_cep` | Cadastro dos prefixos de CEP. |
| `pontos_geograficos` | Pontos geográficos associados aos prefixos de CEP. |

### Decisões de modelagem

Entre as principais decisões documentadas estão:

- Separação entre **Pessoas** e **Clientes**, distinguindo a pessoa consumidora dos cadastros associados aos pedidos.
- Separação entre **Prefixos de CEP** e **Pontos Geográficos**, evitando multiplicação de registros em junções com clientes e vendedores.
- Decomposição das avaliações em `avaliacoes` e `avaliacao_pedido`.
- Preservação de campos anuláveis quando a própria base apresenta ausência de informação.
- Monitoramento de regras de negócio por views de qualidade, sem impor regras que poderiam bloquear a carga ou apagar particularidades da base.

As justificativas completas estão em [Modelo ER, Modelo Relacional e Normalização](docs/modelo_er_relacional_normalizacao.md).

## Validação e qualidade dos dados

A validação da Etapa 3 foi documentada em [docs/validacao_banco_etapa3.md](docs/validacao_banco_etapa3.md) e executada no PostgreSQL.

### Resultado estrutural

| Verificação | Resultado |
|---|---:|
| Verificações estruturais | **15 de 15 aprovadas** |
| Tabelas conferidas | **12 de 12** |
| Contagens de registros compatíveis com a carga | **12 de 12** |
| Chaves estrangeiras validadas | **12 de 12** |
| Views de qualidade executadas | **4** |

### Ocorrências identificadas

As views de qualidade apontaram as seguintes ocorrências na carga validada:

| View / ocorrência | Quantidade |
|---|---:|
| Inconsistências entre status e datas dos pedidos | 14 |
| Pedidos sem itens em situações consideradas inesperadas | 8 |
| Pedidos entregues sem pagamento registrado | 1 |
| Avaliações sem associação a pedido | 0 |

As ocorrências foram documentadas para análise. Elas não foram corrigidas ou removidas automaticamente, preservando a rastreabilidade dos dados de origem. As quatro verificações somam 23 ocorrências retornadas pelas views; esse total não representa necessariamente 23 pedidos distintos, pois pode haver sobreposição entre as regras.

## Estrutura do repositório

```text
gestao-e-analise-ecommerce/
├── app/
│   ├── components/          # Componentes reutilizáveis da interface
│   ├── pages/               # Páginas do Streamlit
│   │   ├── 1_Dashboard.py
│   │   ├── 2_Pedidos.py
│   │   ├── 3_Produtos.py
│   │   ├── 4_Clientes.py
│   │   ├── 5_Vendedores.py
│   │   └── 6_Categorias.py
│   ├── queries/             # Consultas utilizadas pela aplicação
│   ├── repositories/        # Acesso aos dados
│   ├── services/            # Serviços e regras da aplicação
│   ├── utils/               # Funções auxiliares
│   ├── Home.py              # Página inicial e painel principal
│   ├── auth.py               # Autenticação, perfis e encerramento de sessão
│   ├── database.py          # Conexão com PostgreSQL
│   └── data_loader.py       # Leitura das tabelas para o Streamlit
├── assets/                  # Logotipos e identidade visual
├── data/
│   ├── raw/                 # CSVs originais (não versionados)
│   ├── processed/           # Dados preparados (não versionados)
│   └── README.md
├── docs/                    # Modelagem, documentação e validações
├── notebooks/               # Exploração e preparação dos dados
├── sql/                     # DDL, verificações e validações SQL
├── src/                     # Scripts de preparação e carga
├── .env.example             # Exemplo de variáveis de ambiente
├── requirements.txt         # Dependências Python
└── README.md
```

## Como executar

Siga as etapas abaixo para configurar o ambiente local.

### 1. Pré-requisitos

- Python 3.
- PostgreSQL instalado e em execução.
- Git.
- DBeaver (recomendado para executar e conferir os scripts SQL).
- Os nove arquivos CSV do dataset Olist.

### 2. Clonar o repositório

```bash
git clone https://github.com/CDN-Girls/gestao-e-analise-ecommerce.git
cd gestao-e-analise-ecommerce
```

### 3. Criar e ativar um ambiente virtual

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows — PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Baixar e preparar os dados

1. Baixe o [dataset Olist no Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
2. Extraia os nove arquivos CSV originais para `data/raw/`.
3. Abra e execute o notebook `notebooks/02_preparacao_dados.ipynb`.
4. Confira a geração dos arquivos processados em `data/processed/`.

> **Importante:** os nomes e cabeçalhos dos CSVs processados devem corresponder aos esperados pelo script de carga. Os arquivos de dados não devem ser enviados ao GitHub.

### 6. Criar o banco e a estrutura relacional

Crie o banco `gestao_ecommerce` no PostgreSQL. Depois, conecte-se pelo DBeaver e execute os scripts nesta ordem:

1. `sql/ddl_modelo_relacional.sql` — cria o schema `olist`, as tabelas, as restrições, os índices e as views.
2. `sql/verificacao_estrutura.sql` — verifica os objetos implementados.

O passo a passo detalhado está em [docs/passo_a_passo_banco_postgresql_dbeaver.md](docs/passo_a_passo_banco_postgresql_dbeaver.md).

### 7. Configurar a conexão com o PostgreSQL

A aplicação aceita configurações por secrets do Streamlit ou por variáveis de ambiente.

**Opção A — Streamlit secrets**

Crie a pasta e o arquivo:

```bash
mkdir -p .streamlit
```

Conteúdo de `.streamlit/secrets.toml`:

```toml
[postgresql]
host = "localhost"
port = 5432
dbname = "gestao_ecommerce"
user = "postgres"
password = "SUA_SENHA_LOCAL"
```

A autenticação da aplicação também utiliza esse mesmo arquivo. Acrescente as seções `[auth.admin]` e `[auth.visitante]` ao `secrets.toml`. Cada conta precisa ter um nome de usuário e um hash de senha PBKDF2-SHA256; não armazene senhas em texto puro.

Para gerar os hashes localmente, execute o script abaixo no terminal. Ele solicita os nomes de usuário e as senhas sem exibi-las e imprime os blocos TOML que devem ser copiados para o arquivo:

```bash
python - <<'PY'
import getpass
import hashlib
import secrets

for perfil in ("admin", "visitante"):
    usuario = input(f"Usuário para {perfil}: ").strip()
    senha = getpass.getpass(f"Senha para {perfil}: ")
    sal = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), bytes.fromhex(sal), 600000
    ).hex()
    print()
    print(f"[auth.{perfil}]")
    print(f'usuario = "{usuario}"')
    print(f'senha_hash = "pbkdf2_sha256$600000${sal}${digest}"')
PY
```

O arquivo completo deve conter as três seções: `[postgresql]`, `[auth.admin]` e `[auth.visitante]`. Os nomes de usuário são definidos por cada equipe; não reutilize as credenciais de exemplo deste projeto.

**Opção B — variáveis de ambiente**

Configure as variáveis no terminal antes de iniciar a aplicação.

macOS / Linux:

```bash
export PGHOST=localhost
export PGPORT=5432
export PGDATABASE=gestao_ecommerce
export PGUSER=postgres
export PGPASSWORD='SUA_SENHA_LOCAL'
```

Windows — PowerShell:

```powershell
$env:PGHOST="localhost"
$env:PGPORT="5432"
$env:PGDATABASE="gestao_ecommerce"
$env:PGUSER="postgres"
$env:PGPASSWORD="SUA_SENHA_LOCAL"
```

O arquivo `.env.example` serve como referência de configuração. O projeto lê as variáveis de ambiente; não carrega automaticamente um arquivo `.env`.

> **Segurança:** nunca faça commit de `.streamlit/secrets.toml`, arquivos `.env` ou senhas. Use apenas credenciais locais. Esses arquivos estão previstos no `.gitignore`.

### 8. Carregar os dados no PostgreSQL

Com os CSVs processados em `data/processed/` e a estrutura do banco criada, execute:

```bash
python src/carregar_postgresql.py
```

O script verifica a existência dos 12 arquivos processados, confere seus cabeçalhos e quantidades de registros e realiza a carga no schema `olist`. Também interrompe a operação se detectar tabelas já preenchidas, evitando uma segunda carga acidental. Caso `PGPASSWORD` não esteja definida, a senha será solicitada no terminal.

### 9. Iniciar a aplicação

Com o banco criado, os dados carregados e a conexão configurada:

```bash
streamlit run app/Home.py
```

O Streamlit exibirá no terminal o endereço local da aplicação, normalmente:

```text
http://localhost:8501
```

## Documentação complementar

- [Análise da estrutura das tabelas](docs/analise_estrutura_tabelas.md)
- [Análise dos relacionamentos](docs/analise_relacionamentos.md)
- [Modelo ER, modelo relacional e normalização](docs/modelo_er_relacional_normalizacao.md)
- [Validação do banco — Etapa 3](docs/validacao_banco_etapa3.md)
- [Diário de bordo do desenvolvimento](docs/diario_de_bordo.md)
- [Passo a passo PostgreSQL + DBeaver](docs/passo_a_passo_banco_postgresql_dbeaver.md)
- [Orientações para obter os dados](data/README.md)
- [Notebook de preparação](notebooks/02_preparacao_dados.ipynb)
- [Scripts SQL](sql/)
- [Código-fonte da carga](src/)

## Equipe

Projeto desenvolvido por:

- **Ana Beatriz**
- **Ayra**
- **Maria Clara**

**Universidade Federal da Paraíba (UFPB)**  
Curso de Ciência de Dados para Negócios  
Disciplina: Sistemas de Banco de Dados

## Fonte dos dados e créditos

OLIST. **Brazilian E-Commerce Public Dataset by Olist**. Kaggle. Disponível em: [kaggle.com/datasets/olistbr/brazilian-ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Este repositório tem finalidade acadêmica e educacional. Os dados utilizados são disponibilizados publicamente pela Olist por meio do Kaggle.
