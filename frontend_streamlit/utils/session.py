"""
Gerenciador de Sessão para Streamlit
Controla autenticação e estado da sessão do usuário
"""

import contextlib
import hashlib
import logging
from datetime import datetime
from typing import Any, Dict, Optional

import streamlit as st

# Configurar logger
logger = logging.getLogger(__name__)


class SessionManager:
    """Gerenciador de sessão e autenticação"""

    def __init__(self):
        self._initialize_session_state()

    def _initialize_session_state(self):
        """Inicializa o estado da sessão"""
        try:
            if "authenticated" not in st.session_state:
                st.session_state.authenticated = False
            if "user_info" not in st.session_state:
                st.session_state.user_info = None
            if "login_attempts" not in st.session_state:
                st.session_state.login_attempts = 0
            if "last_activity" not in st.session_state:
                st.session_state.last_activity = datetime.now()
        except Exception:
            # Se não conseguir acessar session_state, inicializar valores padrão
            pass

    def hash_password(self, password: str) -> str:
        """Gera hash SHA-256 da senha"""
        return hashlib.sha256(password.encode()).hexdigest()

    def authenticate_user(self, username: str, password: str, db_connector) -> Dict[str, Any]:
        """
        Autentica usuário usando o banco de dados

        Args:
            username: Nome de usuário
            password: Senha
            db_connector: Conector do banco de dados

        Returns:
            Dict com resultado da autenticação
        """
        try:
            # Verificar tentativas de login
            if st.session_state.login_attempts >= 3:
                return {
                    "success": False,
                    "message": "Muitas tentativas de login. Tente novamente mais tarde.",
                    "blocked": True,
                }

            # Validar credenciais no banco
            user_data = db_connector.db_hibrido.validar_login(username, password)

            if user_data:
                # Login bem-sucedido
                st.session_state.authenticated = True
                st.session_state.user_info = user_data
                st.session_state.login_attempts = 0
                st.session_state.last_activity = datetime.now()

                logger.info(f"Login bem-sucedido para usuário: {username}")

                return {"success": True, "message": f'Bem-vindo, {user_data["nome_usuario"]}!', "user_info": user_data}
            else:
                # Login falhou
                st.session_state.login_attempts += 1
                logger.warning(f"Tentativa de login falhada para usuário: {username}")

                return {"success": False, "message": "Usuário ou senha incorretos.", "blocked": False}

        except Exception as e:
            logger.error(f"Erro na autenticação: {e}")
            return {"success": False, "message": f"Erro interno: {str(e)}", "blocked": False}

    def logout(self):
        """Realiza logout do usuário"""
        st.session_state.authenticated = False
        st.session_state.user_info = None
        st.session_state.login_attempts = 0
        st.session_state.last_activity = None

        # Limpar cache
        st.cache_data.clear()

        logger.info("Usuário deslogado")

    def is_authenticated(self) -> bool:
        """Verifica se o usuário está autenticado"""
        try:
            return st.session_state.get("authenticated", False)
        except Exception:
            return False

    def get_user_info(self) -> Optional[Dict[str, Any]]:
        """Obtém informações do usuário logado"""
        try:
            return st.session_state.get("user_info", None)
        except Exception:
            return None

    def get_user_id(self) -> Optional[int]:
        """Obtém ID do usuário logado"""
        try:
            user_info = st.session_state.get("user_info", None)
            if user_info:
                return user_info.get("id")
        except Exception:
            pass
        return None

    def get_user_name(self) -> Optional[str]:
        """Obtém nome do usuário logado"""
        try:
            user_info = st.session_state.get("user_info", None)
            if user_info:
                return user_info.get("nome_usuario")
        except Exception:
            pass
        return None

    def get_user_profile(self) -> Optional[str]:
        """Obtém perfil do usuário logado"""
        try:
            user_info = st.session_state.get("user_info", None)
            if user_info:
                return user_info.get("perfil")
        except Exception:
            pass
        return None

    def check_session_timeout(self, timeout_minutes: int = 60) -> bool:
        """
        Verifica se a sessão expirou

        Args:
            timeout_minutes: Tempo limite em minutos

        Returns:
            True se a sessão ainda é válida
        """
        try:
            last_activity = st.session_state.get("last_activity", None)
            if not last_activity:
                return False

            time_diff = datetime.now() - last_activity
            return time_diff.total_seconds() < (timeout_minutes * 60)
        except Exception:
            return False

    def update_activity(self):
        """Atualiza timestamp da última atividade"""
        with contextlib.suppress(Exception):
            st.session_state.last_activity = datetime.now()

    def has_permission(self, required_profile: str = None) -> bool:
        """
        Verifica se o usuário tem permissão para acessar uma funcionalidade

        Args:
            required_profile: Perfil necessário (opcional)

        Returns:
            True se tem permissão
        """
        if not self.is_authenticated():
            return False

        if not required_profile:
            return True

        user_profile = self.get_user_profile()
        if not user_profile:
            return False

        # Hierarquia de perfis: admin > gerente > operador
        profile_hierarchy = {"admin": 3, "gerente": 2, "operador": 1}

        user_level = profile_hierarchy.get(user_profile.lower(), 0)
        required_level = profile_hierarchy.get(required_profile.lower(), 0)

        return user_level >= required_level

    def get_session_info(self) -> Dict[str, Any]:
        """Obtém informações da sessão atual"""
        try:
            return {
                "authenticated": self.is_authenticated(),
                "user_info": self.get_user_info(),
                "login_attempts": st.session_state.get("login_attempts", 0),
                "last_activity": st.session_state.get("last_activity", None),
                "session_valid": self.check_session_timeout(),
            }
        except Exception:
            return {
                "authenticated": False,
                "user_info": None,
                "login_attempts": 0,
                "last_activity": None,
                "session_valid": False,
            }

    def reset_login_attempts(self):
        """Reseta contador de tentativas de login"""
        with contextlib.suppress(Exception):
            st.session_state.login_attempts = 0


# Instância global do gerenciador de sessão
session_manager = SessionManager()
