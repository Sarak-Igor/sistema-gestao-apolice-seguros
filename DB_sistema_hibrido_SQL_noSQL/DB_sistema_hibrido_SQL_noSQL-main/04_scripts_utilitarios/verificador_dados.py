#!/usr/bin/env python3
"""
Verificador de Dados MongoDB
Script consolidado para verificar dados
"""


import pymongo


def verificar_dados_mongodb():
    """Verificar dados no MongoDB"""
    try:
        client = pymongo.MongoClient("localhost", 27017)
        db = client["somposeguros_mongo"]

        print("=" * 60)
        print("VERIFICADOR DE DADOS MONGODB")
        print("=" * 60)

        # Verificar coleções
        colecoes = db.list_collection_names()
        print(f"\nColecoes encontradas: {len(colecoes)}")
        for colecao in colecoes:
            count = db[colecao].count_documents({})
            print(f"- {colecao}: {count} documentos")

        # Verificar logs
        print("\n=== LOGS COMPLETOS ===")
        logs = list(db.logs_completos.find().limit(3))
        print(f"Total de logs: {db.logs_completos.count_documents({})}")
        for log in logs:
            print(f"- {log['tipo_evento']}: {log['descricao']}")

        # Verificar clientes
        print("\n=== DOCUMENTOS DE CLIENTES ===")
        clientes = list(db.clientes_docs.find().limit(3))
        print(f"Total de documentos: {db.clientes_docs.count_documents({})}")
        for doc in clientes:
            print(f"- Cliente {doc['cliente_id']}: {doc['tipo_documento']}")

        # Verificar sinistros
        print("\n=== DOCUMENTOS DE SINISTROS ===")
        sinistros = list(db.sinistros_docs.find().limit(3))
        print(f"Total de documentos: {db.sinistros_docs.count_documents({})}")
        for doc in sinistros:
            print(f"- Sinistro {doc['sinistro_id']}: {doc['tipo_anexo']}")

        print("\n=== SISTEMA FUNCIONANDO CORRETAMENTE ===")
        client.close()

    except Exception as e:
        print(f"Erro: {e}")


if __name__ == "__main__":
    verificar_dados_mongodb()
