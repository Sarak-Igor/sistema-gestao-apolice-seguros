#!/usr/bin/env python3
"""
Configurações para Popular Bancos de Dados
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import os

from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

# ===================================================================
# CONFIGURAÇÕES DE CONEXÃO
# ===================================================================

# Configurações MySQL
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", 3306)),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "123456"),
    "database": os.getenv("MYSQL_DATABASE", "SOMPO_DB"),
    "charset": "utf8mb4",
    "autocommit": True,
    "raise_on_warnings": True,
}

# Configurações MongoDB
MONGODB_CONFIG = {
    "host": os.getenv("MONGODB_HOST", "localhost"),
    "port": int(os.getenv("MONGODB_PORT", 27017)),
    "database": os.getenv("MONGODB_DATABASE", "somposeguros_mongo"),
    "username": os.getenv("MONGODB_USERNAME", ""),
    "password": os.getenv("MONGODB_PASSWORD", ""),
    "auth_source": os.getenv("MONGODB_AUTH_SOURCE", "admin"),
}

# ===================================================================
# CONFIGURAÇÕES DE QUANTIDADE DE DADOS
# ===================================================================

# Quantidades de registros a gerar
QUANTIDADES = {
    "clientes": 50,
    "seguros": 20,
    "usuarios": 15,
    "apolices": 80,
    "beneficiarios": 60,
    "sinistros": 40,
    "pagamentos": 150,
    "logs_auditoria": 100,
    "historico_apolice": 80,
    "logs_mongodb": 100,
    "clientes_docs": 50,
    "sinistros_docs": 40,
}

# ===================================================================
# CONFIGURAÇÕES DE DISTRIBUIÇÃO
# ===================================================================

# Distribuição de status das apólices
DISTRIBUICAO_APOLICES = {
    "Ativa": 0.50,  # 50%
    "Cancelada": 0.20,  # 20%
    "Suspensa": 0.15,  # 15%
    "Vencida": 0.15,  # 15%
}

# Distribuição de status dos pagamentos
DISTRIBUICAO_PAGAMENTOS = {
    "Pago": 0.70,  # 70%
    "Atrasado": 0.15,  # 15%
    "Pendente": 0.10,  # 10%
    "Cancelado": 0.05,  # 5%
}

# Distribuição de status dos sinistros
DISTRIBUICAO_SINISTROS = {
    "Aberto": 0.25,  # 25%
    "Em análise": 0.30,  # 30%
    "Aprovado": 0.25,  # 25%
    "Negado": 0.15,  # 15%
    "Pago": 0.05,  # 5%
}

# ===================================================================
# CONFIGURAÇÕES DE DADOS FICTÍCIOS
# ===================================================================

# Seed para reprodutibilidade
RANDOM_SEED = 42

# Faixa etária dos clientes
IDADE_MINIMA = 18
IDADE_MAXIMA = 80

# Tipos de seguro disponíveis
TIPOS_SEGURO = ["Vida", "Auto", "Residencial", "Saúde", "Viagem", "Empresarial"]

# Perfis de usuário
PERFIS_USUARIO = ["Administrador", "Analista Sinistro", "Agente Vendas", "Consulta"]

# Graus de parentesco para beneficiários
GRAUS_PARENTESCO = ["Cônjuge", "Filho(a)", "Pai/Mãe", "Irmão/Irmã", "Outro"]

# ===================================================================
# CONFIGURAÇÕES DE VALORES MONETÁRIOS
# ===================================================================

# Faixas de valor segurado por tipo de seguro (em reais)
FAIXAS_VALOR_SEGURADO = {
    "Vida": (50000, 500000),
    "Auto": (30000, 150000),
    "Residencial": (100000, 300000),
    "Saúde": (50000, 200000),
    "Viagem": (10000, 100000),
    "Empresarial": (200000, 1000000),
}

# Percentual do prêmio em relação ao valor segurado (por tipo)
PERCENTUAL_PREMIO = {
    "Vida": 0.006,  # 0.6% ao ano
    "Auto": 0.04,  # 4% ao ano
    "Residencial": 0.02,  # 2% ao ano
    "Saúde": 0.045,  # 4.5% ao ano
    "Viagem": 0.05,  # 5% ao ano
    "Empresarial": 0.015,  # 1.5% ao ano
}

# ===================================================================
# CONFIGURAÇÕES DE VALIDAÇÃO
# ===================================================================

# Configurações para validação de consistência
VALIDACAO_CONFIG = {
    "verificar_fk": True,
    "verificar_cpfs": True,
    "verificar_percentuais_beneficiarios": True,
    "verificar_regras_negocio": True,
    "verificar_sincronizacao_ids": True,
}

# ===================================================================
# CONFIGURAÇÕES DE LOGGING
# ===================================================================

# Configurações de logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "popular_bancos.log",
}

# ===================================================================
# CONFIGURAÇÕES DE BACKUP
# ===================================================================

# Configurações para backup dos dados gerados
BACKUP_CONFIG = {
    "criar_backup": True,
    "diretorio_backup": "backup_popular_bancos",
    "formato_backup": "json",
    "incluir_timestamp": True,
}

# ===================================================================
# FUNÇÕES AUXILIARES
# ===================================================================


def obter_config_mysql():
    """Retorna configuração MySQL"""
    return MYSQL_CONFIG.copy()


def obter_config_mongodb():
    """Retorna configuração MongoDB"""
    return MONGODB_CONFIG.copy()


def obter_quantidade(tabela):
    """Retorna quantidade de registros para uma tabela"""
    return QUANTIDADES.get(tabela, 0)


def obter_distribuicao_apolices():
    """Retorna distribuição de status das apólices"""
    return DISTRIBUICAO_APOLICES.copy()


def obter_distribuicao_pagamentos():
    """Retorna distribuição de status dos pagamentos"""
    return DISTRIBUICAO_PAGAMENTOS.copy()


def obter_distribuicao_sinistros():
    """Retorna distribuição de status dos sinistros"""
    return DISTRIBUICAO_SINISTROS.copy()


def obter_faixa_valor_segurado(tipo_seguro):
    """Retorna faixa de valor segurado para um tipo de seguro"""
    return FAIXAS_VALOR_SEGURADO.get(tipo_seguro, (10000, 100000))


def obter_percentual_premio(tipo_seguro):
    """Retorna percentual do prêmio para um tipo de seguro"""
    return PERCENTUAL_PREMIO.get(tipo_seguro, 0.03)


def obter_tipos_seguro():
    """Retorna lista de tipos de seguro"""
    return TIPOS_SEGURO.copy()


def obter_perfis_usuario():
    """Retorna lista de perfis de usuário"""
    return PERFIS_USUARIO.copy()


def obter_graus_parentesco():
    """Retorna lista de graus de parentesco"""
    return GRAUS_PARENTESCO.copy()


def obter_config_validacao():
    """Retorna configurações de validação"""
    return VALIDACAO_CONFIG.copy()


def obter_config_logging():
    """Retorna configurações de logging"""
    return LOGGING_CONFIG.copy()


def obter_config_backup():
    """Retorna configurações de backup"""
    return BACKUP_CONFIG.copy()
