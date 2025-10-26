#!/usr/bin/env python3
"""
Script para Verificar MongoDB
"""

from datetime import datetime

from pymongo import MongoClient


def verificar_mongodb():
    """Verificar dados no MongoDB"""
    print("VERIFICANDO MONGODB")
    print("=" * 50)

    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["somposeguros_mongo"]

        # Verificar coleções
        collections = db.list_collection_names()
        print(f"Coleções encontradas: {collections}")

        # Verificar logs_completos
        logs_count = db.logs_completos.count_documents({})
        print(f"Logs completos: {logs_count}")

        # Verificar clientes_docs
        clientes_docs_count = db.clientes_docs.count_documents({})
        print(f"Documentos de clientes: {clientes_docs_count}")

        # Verificar sinistros_docs
        sinistros_docs_count = db.sinistros_docs.count_documents({})
        print(f"Documentos de sinistros: {sinistros_docs_count}")

        # Mostrar alguns logs recentes
        print("\nLogs mais recentes:")
        logs_recentes = list(db.logs_completos.find().sort("data_evento", -1).limit(5))
        for i, log in enumerate(logs_recentes):
            data = log.get("data_evento", "N/A")
            usuario = log.get("usuario_id", "N/A")
            operacao = log.get("tipo_evento", "N/A")
            print(f"  {i+1}. Data: {data}, Usuário: {usuario}, Operação: {operacao}")

        # Mostrar alguns documentos de clientes
        print("\nDocumentos de clientes:")
        clientes_docs = list(db.clientes_docs.find().limit(3))
        for i, doc in enumerate(clientes_docs):
            cliente_id = doc.get("cliente_id", "N/A")
            tipo = doc.get("tipo_documento", "N/A")
            status = doc.get("status", "N/A")
            print(f"  {i+1}. Cliente ID: {cliente_id}, Tipo: {tipo}, Status: {status}")

        # Mostrar alguns documentos de sinistros
        print("\nDocumentos de sinistros:")
        sinistros_docs = list(db.sinistros_docs.find().limit(3))
        for i, doc in enumerate(sinistros_docs):
            sinistro_id = doc.get("sinistro_id", "N/A")
            tipo = doc.get("tipo_anexo", "N/A")
            status = doc.get("status", "N/A")
            print(f"  {i+1}. Sinistro ID: {sinistro_id}, Tipo: {tipo}, Status: {status}")

        # Verificar se há dados com data de hoje
        hoje = datetime.now().date()
        logs_hoje = db.logs_completos.count_documents(
            {
                "data_evento": {
                    "$gte": datetime.combine(hoje, datetime.min.time()),
                    "$lt": datetime.combine(hoje, datetime.max.time()),
                }
            }
        )
        print(f"\nLogs de hoje: {logs_hoje}")

        client.close()
        print("\nMongoDB verificado com sucesso!")
        return True

    except Exception as e:
        print(f"Erro ao verificar MongoDB: {e}")
        return False


if __name__ == "__main__":
    verificar_mongodb()
