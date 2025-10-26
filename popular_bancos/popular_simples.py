#!/usr/bin/env python3
"""
Script Simplificado para Popular Bancos
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import logging
import os
import sys

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.popular_mongodb import PopularMongoDB
from popular_bancos.popular_sql import PopularMySQL

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main():
    """Função principal simplificada"""
    logger.info("=" * 70)
    logger.info("POPULANDO BANCOS COM DADOS FICTÍCIOS")
    logger.info("=" * 70)

    try:
        # 1. Popular MySQL
        logger.info("1. Populando MySQL...")
        mysql = PopularMySQL()
        mysql.popular_todas_tabelas()
        mysql.fechar_conexao()
        logger.info("MySQL populado com sucesso!")

        # 2. Popular MongoDB
        logger.info("2. Populando MongoDB...")
        mongodb = PopularMongoDB()
        mongodb.popular_todas_colecoes()
        mongodb.fechar_conexao()
        logger.info("MongoDB populado com sucesso!")

        logger.info("=" * 70)
        logger.info("POPULAÇÃO CONCLUÍDA COM SUCESSO!")
        logger.info("Agora você pode ver os dados no sistema!")
        logger.info("=" * 70)

    except Exception as e:
        logger.error(f"Erro durante a população: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
