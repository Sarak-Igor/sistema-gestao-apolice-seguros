"""
Aplicação Principal - Sistema de Gerenciamento de Apólices
Frontend Streamlit para sistema híbrido MySQL + MongoDB
"""

import os
import sys

import streamlit as st

# Adicionar diretório atual ao path
sys.path.append(os.path.dirname(__file__))

# Importar componentes
from assets.config import AppConfig
from utils.database_connector import StreamlitDatabaseConnector
from utils.session import session_manager

# Configurar página
st.set_page_config(
    page_title=AppConfig.PAGE_TITLE,
    page_icon=AppConfig.PAGE_ICON,
    layout=AppConfig.LAYOUT,
    initial_sidebar_state=AppConfig.INITIAL_SIDEBAR_STATE,
)


# Carregar estilos customizados
def load_custom_css():
    """Carrega estilos customizados"""
    css_file = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    if os.path.exists(css_file):
        with open(css_file, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# Inicializar aplicação
def initialize_app():
    """Inicializa a aplicação"""
    load_custom_css()

    # Inicializar session_state se necessário
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "user_info" not in st.session_state:
        st.session_state.user_info = None
    if "login_attempts" not in st.session_state:
        st.session_state.login_attempts = 0
    if "last_activity" not in st.session_state:
        st.session_state.last_activity = None

    # Inicializar conexão com banco de dados
    if "db_connector" not in st.session_state:
        try:
            st.session_state.db_connector = StreamlitDatabaseConnector()
        except Exception as e:
            st.error(f"Erro ao conectar com banco de dados: {e}")
            st.stop()


# Página de login
def login_page():
    """Exibe página de login"""
    st.title("🛡️ Sistema de Gerenciamento de Apólices")
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown("### 🔐 Acesso ao Sistema")

        with st.form("login_form"):
            username = st.text_input(
                "👤 Usuário", placeholder="Digite seu nome de usuário", help="Nome de usuário para acesso ao sistema"
            )

            password = st.text_input(
                "🔒 Senha", type="password", placeholder="Digite sua senha", help="Senha de acesso ao sistema"
            )

            col_btn1, col_btn2 = st.columns(2)

            with col_btn1:
                login_button = st.form_submit_button("🚀 Entrar", type="primary", use_container_width=True)

            with col_btn2:
                if st.form_submit_button("❌ Cancelar", use_container_width=True):
                    st.rerun()

            if login_button:
                if username and password:
                    # Tentar autenticar
                    auth_result = session_manager.authenticate_user(username, password, st.session_state.db_connector)

                    if auth_result["success"]:
                        st.success(auth_result["message"])
                        st.info("Redirecionando para o dashboard...")
                        st.switch_page("pages/01_dashboard.py")
                    else:
                        st.error(auth_result["message"])
                        if auth_result.get("blocked"):
                            st.warning("Conta temporariamente bloqueada. Tente novamente mais tarde.")
                else:
                    st.error("Preencha todos os campos obrigatórios.")

    # Informações do sistema
    st.markdown("---")
    st.markdown(
        f"""
    <div style="text-align: center; color: #666; font-size: 0.9rem;">
        <p><strong>{AppConfig.APP_NAME}</strong> v{AppConfig.APP_VERSION}</p>
        <p>{AppConfig.APP_DESCRIPTION}</p>
        <p>Desenvolvido com ❤️ usando Streamlit</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


# Sidebar de informações do usuário
def create_user_sidebar():
    """Cria sidebar com informações do usuário"""
    with st.sidebar:
        # Informações do usuário
        user_info = session_manager.get_user_info()
        if user_info:
            st.markdown(
                f"""
            <div style="text-align: center; padding: 1rem; background: #f0f2f6; border-radius: 8px; margin-bottom: 1rem;">
                <h4>👋 Olá, {user_info['nome_usuario']}</h4>
                <p style="color: #666; font-size: 0.9rem;">Perfil: {user_info['perfil'].title()}</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # Botão de logout
        if st.button("🚪 Sair", use_container_width=True):
            session_manager.logout()
            st.rerun()

        # Informações da sessão
        session_info = session_manager.get_session_info()
        if session_info["last_activity"]:
            last_activity = session_info["last_activity"].strftime("%H:%M")
            st.markdown(
                f"""
            <div style="text-align: center; color: #666; font-size: 0.8rem; margin-top: 1rem;">
                <p>Última atividade: {last_activity}</p>
                <p>Sessão válida: {'✅' if session_info['session_valid'] else '❌'}</p>
            </div>
            """,
                unsafe_allow_html=True,
            )


# Página principal
def main_page():
    """Página principal da aplicação"""
    # Verificar autenticação
    if not session_manager.is_authenticated():
        login_page()
        return

    # Verificar timeout da sessão
    if not session_manager.check_session_timeout():
        st.error("Sessão expirada. Faça login novamente.")
        session_manager.logout()
        st.rerun()

    # Atualizar atividade
    session_manager.update_activity()

    # Criar sidebar com informações do usuário
    create_user_sidebar()

    # Se chegou até aqui, usuário está autenticado
    # Redirecionar para o dashboard
    st.success("✅ Login realizado com sucesso!")
    st.info("Redirecionando para o dashboard...")

    # Redirecionar para o dashboard
    st.switch_page("pages/01_dashboard.py")


# Função principal
def main():
    """Função principal da aplicação"""
    try:
        # Inicializar aplicação
        initialize_app()

        # Exibir página principal
        main_page()

    except Exception as e:
        st.error(f"Erro na aplicação: {e}")
        st.exception(e)


# Executar aplicação
if __name__ == "__main__":
    main()
