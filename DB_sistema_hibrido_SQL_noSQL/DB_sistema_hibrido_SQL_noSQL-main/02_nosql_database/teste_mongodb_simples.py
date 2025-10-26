#!/usr/bin/env python3
"""
Teste simples MongoDB - Sistema de Seguros
"""

from datetime import datetime

import pymongo


def main():
    """Teste simples de conexão e inserção no MongoDB"""
    print("=" * 70)
    print("TESTE MONGODB - SISTEMA DE SEGUROS")
    print("=" * 70)

    try:
        # Conectar MongoDB
        client = pymongo.MongoClient("localhost", 27017)
        db = client["somposeguros_mongo"]
        print("Conexao MongoDB estabelecida")

        # Verificar coleções existentes
        colecoes = db.list_collection_names()
        print(f"Colecoes existentes: {colecoes}")

        # Inserir dados de teste simples
        logs_collection = db["logs_completos"]

        # Dados de teste
        log_teste = {
            "id_usuario": 1,
            "timestamp": datetime.now(),
            "operacao": "TESTE",
            "tabela_afetada": "teste",
            "detalhes": {"teste": "dados"},
            "ip_origem": "127.0.0.1",
            "duracao_ms": 100,
        }

        # Inserir log de teste
        resultado = logs_collection.insert_one(log_teste)
        print(f"Log de teste inserido com ID: {resultado.inserted_id}")

        # Contar documentos
        total_logs = logs_collection.count_documents({})
        print(f"Total de logs na colecao: {total_logs}")

        # Buscar logs recentes
        logs_recentes = list(logs_collection.find().sort("timestamp", -1).limit(5))
        print(f"Ultimos 5 logs: {len(logs_recentes)} encontrados")

        print("\nTESTE CONCLUIDO COM SUCESSO!")

    except Exception as e:
        print(f"ERRO: {e}")
    finally:
        if "client" in locals():
            client.close()
            print("Conexao MongoDB fechada")


if __name__ == "__main__":
    main()
