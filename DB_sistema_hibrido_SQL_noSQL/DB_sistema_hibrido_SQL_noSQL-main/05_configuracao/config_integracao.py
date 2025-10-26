#!/usr/bin/env python3
"""
Configuração de Integração
Sistema Híbrido de Seguros - Sprint 4
"""

# Configurações de integração entre MySQL e MongoDB
INTEGRATION_CONFIG = {
    "enabled": True,
    "sync_interval": 300,  # segundos
    "batch_size": 100,
    "retry_attempts": 3,
    "timeout": 30,
}

# Configurações de sincronização
SYNC_CONFIG = {"auto_sync": True, "sync_on_startup": True, "log_sync_operations": True, "validate_data": True}

# Configurações de backup
BACKUP_CONFIG = {"enabled": True, "interval_hours": 24, "retention_days": 30, "compress": True, "encrypt": False}

# Configurações de logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "logs/sistema_hibrido.log",
    "max_size_mb": 10,
    "backup_count": 5,
}

# Configurações de performance
PERFORMANCE_CONFIG = {
    "connection_pool_size": 10,
    "query_timeout": 30,
    "max_retries": 3,
    "cache_enabled": True,
    "cache_ttl": 3600,
}
