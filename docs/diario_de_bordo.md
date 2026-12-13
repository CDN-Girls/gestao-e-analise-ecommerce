# Diário de bordo — Sistema de Gestão e Análise de E-commerce

**Projeto:** Sistema de Gestão e Análise de E-commerce — Olist  
**Disciplina:** Sistemas de Banco de Dados — UFPB  
**Equipe:** Ana Beatriz, Maria Clara e Ayra

Este documento registra ocorrências técnicas relevantes identificadas durante o desenvolvimento. Os registros abaixo se limitam a atividades e resultados confirmados pela equipe ou pelo histórico de implementação do repositório.

---

## 13/12/2026 — Correção do encerramento de sessão no Streamlit Cloud

**Componente:** Autenticação — `app/auth.py`  
**Integrante responsável pelo acompanhamento:** Maria Clara  
**Tipo de atividade:** Depuração, correção e teste funcional.

### Problema identificado

Ao clicar no botão **Sair da conta**, a aplicação hospedada no Streamlit Cloud apresentava `streamlit.errors.StreamlitPageNotFoundError`. O traceback indicava que a função de logout tentava executar `st.switch_page("Home.py")`, e a navegação não localizava a página inicial pelo caminho informado.

### Investigação

Foi verificado o arquivo `app/auth.py` e identificado que o erro estava relacionado à navegação programática após o encerramento da sessão. Uma primeira tentativa de ajuste do caminho da página não resolveu o problema no ambiente publicado.

### Solução aplicada

A função `_sair()` foi simplificada para:

1. Limpar os dados de autenticação e os estados dos widgets com `st.session_state.clear()`;
2. Reiniciar a execução do Streamlit com `st.rerun()`;
3. Remover a dependência de `st.switch_page()` no fluxo de logout.

Também foi ajustado o fluxo de acesso sem sessão válida: em vez de tentar redirecionar para `Home.py`, o módulo de autenticação apresenta a tela de login na página atual.

### Versionamento

- **Branch:** `fix/logout-redirect`
- **Commit da correção:** `19aa5c861290ed810185d665a4b2e8f21769f25a`
- **Pull Request:** [#6 — Corrigir saída da conta no Streamlit](https://github.com/CDN-Girls/gestao-e-analise-ecommerce/pull/6)
- **Arquivo alterado:** `app/auth.py`
- **Integração:** alteração incorporada à branch `main`.

### Teste e resultado

Após a integração da correção, a equipe confirmou que o problema foi resolvido. O teste funcional consistiu em acessar a aplicação, utilizar a opção **Sair da conta** e verificar o retorno ao estado de autenticação sem a ocorrência do erro de navegação.

### Aprendizado

O caminho de navegação de páginas no Streamlit deve considerar a estrutura efetiva da aplicação e o contexto de execução no ambiente hospedado. Para este caso, limpar a sessão e solicitar uma nova execução mostrou-se mais simples e confiável do que realizar um redirecionamento explícito para a página inicial.

---

## Registro de autenticação e perfis

A aplicação passou a contar com autenticação local baseada em credenciais configuradas no Streamlit Secrets, com dois perfis: **Administrador** e **Visitante**. O sistema verifica as senhas por meio de hashes PBKDF2-SHA256, mantém o perfil na sessão e apresenta a identificação da conta na barra lateral.

O perfil de administrador habilita as operações administrativas previstas na interface; o perfil visitante utiliza as funcionalidades de consulta. As credenciais são mantidas fora do repositório e não devem ser registradas neste diário.

**Arquivo de referência:** `app/auth.py`  
**Configuração:** `.streamlit/secrets.toml` (arquivo privado, não versionado).

