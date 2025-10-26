#!/usr/bin/env python3
"""
Script para Verificar e Criar Bancos de Dados
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import logging

import mysql.connector
import pymongo
from mysql.connector import Error as MySQLError
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def verificar_criar_mysql():
    """Verificar e criar banco MySQL se necessário"""
    try:
        # Conectar sem especificar banco
        connection = mysql.connector.connect(
            host="localhost", port=3306, user="root", password="123456", charset="utf8mb4"
        )

        cursor = connection.cursor()

        # Verificar se banco existe
        cursor.execute("SHOW DATABASES LIKE 'SOMPO_DB'")
        result = cursor.fetchone()

        if not result:
            logger.info("Criando banco de dados SOMPO_DB...")
            cursor.execute("CREATE DATABASE SOMPO_DB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            logger.info("Banco SOMPO_DB criado com sucesso!")
        else:
            logger.info("Banco SOMPO_DB já existe!")

        # Usar o banco
        cursor.execute("USE SOMPO_DB")

        # Verificar se tabelas existem
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()

        if not tables:
            logger.info("Banco vazio - será populado com dados fictícios")
        else:
            logger.info(f"Banco possui {len(tables)} tabelas")

        cursor.close()
        connection.close()

        return True

    except MySQLError as e:
        logger.error(f"Erro MySQL: {e}")
        return False


def verificar_mongodb():
    """Verificar conexão MongoDB"""
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        client.admin.command("ping")

        # Verificar se banco existe
        db = client["somposeguros_mongo"]
        collections = db.list_collection_names()

        if not collections:
            logger.info("MongoDB vazio - será populado com dados fictícios")
        else:
            logger.info(f"MongoDB possui {len(collections)} coleções")

        client.close()
        return True

    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"Erro MongoDB: {e}")
        return False


def main():
    """Função principal"""
    logger.info("=" * 70)
    logger.info("VERIFICANDO BANCOS DE DADOS")
    logger.info("=" * 70)

    # Verificar MySQL
    logger.info("Verificando MySQL...")
    mysql_ok = verificar_criar_mysql()

    # Verificar MongoDB
    logger.info("Verificando MongoDB...")
    mongodb_ok = verificar_mongodb()

    logger.info("=" * 70)
    if mysql_ok and mongodb_ok:
        logger.info("TODOS OS BANCOS ESTAO PRONTOS!")
        logger.info("Agora você pode executar: python popular_completo.py")
    else:
        logger.error("PROBLEMAS ENCONTRADOS!")
        if not mysql_ok:
            logger.error("- MySQL não está funcionando")
        if not mongodb_ok:
            logger.error("- MongoDB não está funcionando")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
