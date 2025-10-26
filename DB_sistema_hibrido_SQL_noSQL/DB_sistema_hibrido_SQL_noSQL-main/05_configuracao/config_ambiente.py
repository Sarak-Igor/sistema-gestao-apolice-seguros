#!/usr/bin/env python3
"""
Configuração de Ambiente
Sistema Híbrido de Seguros - Sprint 4
Configurações específicas por sistema operacional
"""

import os
import platform

# Detectar sistema operacional
SISTEMA = platform.system().lower()
VERSAO = platform.release()

# Configurações específicas por sistema
CONFIGURACOES_SISTEMA = {
    "windows": {
        "mysql_service": "MySQL",
        "mongodb_service": "MongoDB",
        "python_executable": "python.exe",
        "pip_executable": "pip.exe",
        "path_separator": "\\",
        "start_service_cmd": "net start",
        "stop_service_cmd": "net stop",
    },
    "linux": {
        "mysql_service": "mysql",
        "mongodb_service": "mongod",
        "python_executable": "python3",
        "pip_executable": "pip3",
        "path_separator": "/",
        "start_service_cmd": "sudo systemctl start",
        "stop_service_cmd": "sudo systemctl stop",
    },
    "darwin": {  # macOS
        "mysql_service": "mysql",
        "mongodb_service": "mongodb-community",
        "python_executable": "python3",
        "pip_executable": "pip3",
        "path_separator": "/",
        "start_service_cmd": "brew services start",
        "stop_service_cmd": "brew services stop",
    },
}

# Configuração atual baseada no sistema
CONFIG_ATUAL = CONFIGURACOES_SISTEMA.get(SISTEMA, CONFIGURACOES_SISTEMA["linux"])

# Caminhos do projeto
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "04_scripts_utilitarios")
SQL_DIR = os.path.join(PROJECT_ROOT, "01_sql_database")
MONGODB_DIR = os.path.join(PROJECT_ROOT, "02_nosql_database")
INTEGRACAO_DIR = os.path.join(PROJECT_ROOT, "03_integracao_hibrida")

# Configurações de ambiente
ENVIRONMENT_CONFIG = {
    "development": {"debug": True, "log_level": "DEBUG", "auto_reload": True, "test_data": True},
    "production": {"debug": False, "log_level": "INFO", "auto_reload": False, "test_data": False},
    "testing": {"debug": True, "log_level": "DEBUG", "auto_reload": False, "test_data": True},
}

# Ambiente atual (pode ser alterado)
AMBIENTE_ATUAL = os.getenv("SISTEMA_AMBIENTE", "development")
CONFIG_AMBIENTE = ENVIRONMENT_CONFIG.get(AMBIENTE_ATUAL, ENVIRONMENT_CONFIG["development"])

# Configurações de banco de dados por ambiente
DATABASE_CONFIG = {
    "development": {
        "mysql": {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "sistema_seguros_dev"},
        "mongodb": {"host": "localhost", "port": 27017, "database": "somposeguros_mongo_dev"},
    },
    "production": {
        "mysql": {
            "host": "localhost",
            "port": 3306,
            "user": "seguros_user",
            "password": "seguros123",
            "database": "sistema_seguros",
        },
        "mongodb": {"host": "localhost", "port": 27017, "database": "somposeguros_mongo"},
    },
}

# Configuração de banco atual
DB_CONFIG = DATABASE_CONFIG.get(AMBIENTE_ATUAL, DATABASE_CONFIG["development"])

# Informações do sistema
SISTEMA_INFO = {
    "sistema": SISTEMA,
    "versao": VERSAO,
    "python_version": platform.python_version(),
    "arquitetura": platform.architecture()[0],
    "processador": platform.processor(),
    "ambiente": AMBIENTE_ATUAL,
}


def get_config_sistema():
    """Retornar configuração do sistema atual"""
    return CONFIG_ATUAL


def get_config_ambiente():
    """Retornar configuração do ambiente atual"""
    return CONFIG_AMBIENTE


def get_config_database():
    """Retornar configuração do banco atual"""
    return DB_CONFIG


def get_sistema_info():
    """Retornar informações do sistema"""
    return SISTEMA_INFO


def is_windows():
    """Verificar se é Windows"""
    return SISTEMA == "windows"


def is_linux():
    """Verificar se é Linux"""
    return SISTEMA == "linux"


def is_macos():
    """Verificar se é macOS"""
    return SISTEMA == "darwin"
