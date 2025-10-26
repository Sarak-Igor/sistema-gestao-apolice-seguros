#!/usr/bin/env python3
"""
Configuração MongoDB
Sistema de Seguros - Sprint 4
"""

import os

from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

# Configurações do MongoDB
MONGODB_CONFIG = {
    "host": os.getenv("MONGODB_HOST", "localhost"),
    "port": int(os.getenv("MONGODB_PORT", 27017)),
    "database": os.getenv("MONGODB_DATABASE", "somposeguros_mongo"),
    "username": os.getenv("MONGODB_USERNAME", ""),
    "password": os.getenv("MONGODB_PASSWORD", ""),
    "auth_source": os.getenv("MONGODB_AUTH_SOURCE", "admin"),
}

# Configurações de conexão
CONNECTION_OPTIONS = {
    "serverSelectionTimeoutMS": int(os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT", 5000)),
    "connectTimeoutMS": int(os.getenv("MONGODB_CONNECT_TIMEOUT", 10000)),
    "socketTimeoutMS": int(os.getenv("MONGODB_SOCKET_TIMEOUT", 20000)),
    "maxPoolSize": int(os.getenv("MONGODB_MAX_POOL_SIZE", 50)),
    "minPoolSize": int(os.getenv("MONGODB_MIN_POOL_SIZE", 5)),
}

# Configurações das coleções
COLLECTIONS = {"logs_completos": "logs_completos", "clientes_docs": "clientes_docs", "sinistros_docs": "sinistros_docs"}

# Configurações de índice
INDEX_CONFIG = {
    "logs_completos": [("id_usuario", 1), ("timestamp", -1), ("operacao", 1)],
    "clientes_docs": [("id_cliente", 1), ("preferencias_contato.canal_preferido", 1)],
    "sinistros_docs": [("id_sinistro", 1), ("processamento.status", 1)],
}
