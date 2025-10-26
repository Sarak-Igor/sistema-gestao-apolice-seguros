"""
Configurações do Sistema Streamlit
Configurações centralizadas para o frontend
"""

import os
from typing import Any, Dict


class AppConfig:
    """Configurações da aplicação"""

    # Informações da aplicação
    APP_NAME = "Sistema de Gerenciamento de Apólices"
    APP_VERSION = "2.0.0"
    APP_DESCRIPTION = "Sistema híbrido MySQL + MongoDB para gestão de apólices de seguro"

    # Configurações da página
    PAGE_TITLE = "Sistema de Seguros"
    PAGE_ICON = "🛡️"
    LAYOUT = "wide"
    INITIAL_SIDEBAR_STATE = "expanded"

    # Configurações de autenticação
    SESSION_TIMEOUT_MINUTES = 60
    MAX_LOGIN_ATTEMPTS = 3

    # Configurações de paginação
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    # Configurações de cache
    CACHE_TTL = 300  # 5 minutos

    # Configurações de exportação
    MAX_EXPORT_ROWS = 10000

    # Configurações de gráficos
    CHART_HEIGHT = 400
    CHART_THEME = "plotly_white"

    # Configurações de cores
    COLORS = {
        "primary": "#1f77b4",
        "secondary": "#ff7f0e",
        "success": "#2ca02c",
        "danger": "#d62728",
        "warning": "#ff7f0e",
        "info": "#17a2b8",
        "light": "#f8f9fa",
        "dark": "#343a40",
    }

    # Configurações de banco de dados
    DATABASE_CONFIG = {
        "mysql": {
            "host": os.getenv("MYSQL_HOST", "localhost"),
            "port": int(os.getenv("MYSQL_PORT", 3306)),
            "user": os.getenv("MYSQL_USER", "root"),
            "password": os.getenv("MYSQL_PASSWORD", "123456"),
            "database": os.getenv("MYSQL_DATABASE", "SOMPO_DB"),
        },
        "mongodb": {
            "host": os.getenv("MONGODB_HOST", "localhost"),
            "port": int(os.getenv("MONGODB_PORT", 27017)),
            "database": os.getenv("MONGODB_DATABASE", "somposeguros_mongo"),
            "username": os.getenv("MONGODB_USERNAME", ""),
            "password": os.getenv("MONGODB_PASSWORD", ""),
        },
    }

    # Configurações de permissões
    PERMISSIONS = {
        "admin": ["all"],
        "gerente": ["dashboard", "clientes", "apolices", "sinistros", "relatorios", "auditoria"],
        "operador": ["dashboard", "clientes", "apolices", "sinistros"],
    }

    # Configurações de relatórios
    REPORT_CONFIG = {
        "formats": ["csv", "excel", "json", "pdf"],
        "max_rows": 10000,
        "date_format": "%d/%m/%Y",
        "currency_format": "R$ {:.2f}",
    }

    # Configurações de notificações
    NOTIFICATION_CONFIG = {"success_duration": 3, "error_duration": 5, "warning_duration": 4, "info_duration": 3}

    # Configurações de validação
    VALIDATION_CONFIG = {
        "cpf_required": True,
        "email_required": True,
        "phone_required": False,
        "min_password_length": 6,
    }

    # Configurações de upload
    UPLOAD_CONFIG = {
        "max_file_size": 10 * 1024 * 1024,  # 10MB
        "allowed_types": ["pdf", "jpg", "jpeg", "png", "doc", "docx"],
        "upload_path": "uploads/",
    }

    # Configurações de dashboard
    DASHBOARD_CONFIG = {
        "refresh_interval": 300,  # 5 minutos
        "kpi_cards": True,
        "charts": True,
        "tables": True,
        "alerts": True,
    }

    # Configurações de logs
    LOGGING_CONFIG = {
        "level": "INFO",
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        "file": "logs/app.log",
    }

    @classmethod
    def get_config(cls, section: str = None) -> Dict[str, Any]:
        """
        Obtém configurações

        Args:
            section: Seção específica das configurações

        Returns:
            Dicionário com configurações
        """
        if section:
            return getattr(cls, section.upper(), {})
        return {
            "app": {"name": cls.APP_NAME, "version": cls.APP_VERSION, "description": cls.APP_DESCRIPTION},
            "page": {
                "title": cls.PAGE_TITLE,
                "icon": cls.PAGE_ICON,
                "layout": cls.LAYOUT,
                "sidebar_state": cls.INITIAL_SIDEBAR_STATE,
            },
            "auth": {"timeout_minutes": cls.SESSION_TIMEOUT_MINUTES, "max_attempts": cls.MAX_LOGIN_ATTEMPTS},
            "pagination": {"default_size": cls.DEFAULT_PAGE_SIZE, "max_size": cls.MAX_PAGE_SIZE},
            "cache": {"ttl": cls.CACHE_TTL},
            "export": {"max_rows": cls.MAX_EXPORT_ROWS},
            "charts": {"height": cls.CHART_HEIGHT, "theme": cls.CHART_THEME},
            "colors": cls.COLORS,
            "database": cls.DATABASE_CONFIG,
            "permissions": cls.PERMISSIONS,
            "reports": cls.REPORT_CONFIG,
            "notifications": cls.NOTIFICATION_CONFIG,
            "validation": cls.VALIDATION_CONFIG,
            "upload": cls.UPLOAD_CONFIG,
            "dashboard": cls.DASHBOARD_CONFIG,
            "logging": cls.LOGGING_CONFIG,
        }

    @classmethod
    def get_color(cls, color_name: str) -> str:
        """
        Obtém cor por nome

        Args:
            color_name: Nome da cor

        Returns:
            Código hexadecimal da cor
        """
        return cls.COLORS.get(color_name, cls.COLORS["primary"])

    @classmethod
    def get_permissions(cls, user_profile: str) -> list:
        """
        Obtém permissões do usuário

        Args:
            user_profile: Perfil do usuário

        Returns:
            Lista de permissões
        """
        return cls.PERMISSIONS.get(user_profile.lower(), [])

    @classmethod
    def has_permission(cls, user_profile: str, permission: str) -> bool:
        """
        Verifica se usuário tem permissão

        Args:
            user_profile: Perfil do usuário
            permission: Permissão a verificar

        Returns:
            True se tem permissão
        """
        permissions = cls.get_permissions(user_profile)
        return "all" in permissions or permission in permissions
