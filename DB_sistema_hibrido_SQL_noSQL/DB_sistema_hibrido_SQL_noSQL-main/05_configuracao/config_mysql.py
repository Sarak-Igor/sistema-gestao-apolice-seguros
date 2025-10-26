#!/usr/bin/env python3
"""
Configuração MySQL
Sistema de Seguros - Sprint 4
"""

import os

from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

# Configurações do MySQL
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", 3306)),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "sistema_seguros"),
    "charset": os.getenv("MYSQL_CHARSET", "utf8mb4"),
    "autocommit": True,
    "raise_on_warnings": True,
}

# Configurações de conexão
CONNECTION_POOL = {
    "pool_name": "sistema_seguros_pool",
    "pool_size": int(os.getenv("MYSQL_POOL_SIZE", 10)),
    "pool_reset_session": True,
}

# Configurações de timeout
TIMEOUT_CONFIG = {
    "connection_timeout": int(os.getenv("MYSQL_CONNECTION_TIMEOUT", 10)),
    "read_timeout": int(os.getenv("MYSQL_READ_TIMEOUT", 30)),
    "write_timeout": int(os.getenv("MYSQL_WRITE_TIMEOUT", 30)),
}
