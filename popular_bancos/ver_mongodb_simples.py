#!/usr/bin/env python3
"""
Visualizador Simples do MongoDB
"""

from datetime import datetime

from pymongo import MongoClient


def main():
    """Visualizar dados do MongoDB"""
    print("VISUALIZADOR MONGODB - SISTEMA DE SEGUROS")
    print("=" * 70)

    try:
        # Conectar
        client = MongoClient("mongodb://localhost:27017/")
        db = client["somposeguros_mongo"]

        # Estatísticas gerais
        print("ESTATÍSTICAS GERAIS:")
        collections = db.list_collection_names()
        for collection_name in collections:
            count = db[collection_name].count_documents({})
            print(f"  - {collection_name}: {count} documentos")

        print("\n" + "=" * 70)
        print("LOGS COMPLETOS (últimos 5):")
        print("=" * 70)

        # Mostrar logs recentes
        logs = list(db.logs_completos.find().sort("data_evento", -1).limit(5))
        for i, log in enumerate(logs, 1):
            print(f"\n--- LOG {i} ---")
            print(f"Data: {log.get('data_evento', 'N/A')}")
            print(f"Usuário: {log.get('usuario_id', 'N/A')}")
            print(f"Operação: {log.get('tipo_evento', 'N/A')}")
            print(f"Descrição: {log.get('descricao', 'N/A')}")
            if "detalhes" in log:
                print(f"IP: {log['detalhes'].get('ip_origem', 'N/A')}")
                print(f"Resultado: {log['detalhes'].get('resultado', 'N/A')}")

        print("\n" + "=" * 70)
        print("DOCUMENTOS DE CLIENTES (3 primeiros):")
        print("=" * 70)

        # Mostrar documentos de clientes
        clientes_docs = list(db.clientes_docs.find().limit(3))
        for i, doc in enumerate(clientes_docs, 1):
            print(f"\n--- DOCUMENTO CLIENTE {i} ---")
            print(f"Cliente ID: {doc.get('cliente_id', 'N/A')}")
            print(f"Tipo: {doc.get('tipo_documento', 'N/A')}")
            print(f"Arquivo: {doc.get('nome_arquivo', 'N/A')}")
            print(f"Tamanho: {doc.get('tamanho_bytes', 'N/A')} bytes")
            print(f"Status: {doc.get('status', 'N/A')}")
            if "preferencias_contato" in doc:
                print(f"Canal Preferido: {doc['preferencias_contato'].get('canal_preferido', 'N/A')}")
            print(f"Score Risco: {doc.get('score_risco', 'N/A')}")

        print("\n" + "=" * 70)
        print("DOCUMENTOS DE SINISTROS (3 primeiros):")
        print("=" * 70)

        # Mostrar documentos de sinistros
        sinistros_docs = list(db.sinistros_docs.find().limit(3))
        for i, doc in enumerate(sinistros_docs, 1):
            print(f"\n--- DOCUMENTO SINISTRO {i} ---")
            print(f"Sinistro ID: {doc.get('sinistro_id', 'N/A')}")
            print(f"Tipo: {doc.get('tipo_anexo', 'N/A')}")
            print(f"Arquivo: {doc.get('nome_arquivo', 'N/A')}")
            print(f"Tamanho: {doc.get('tamanho_bytes', 'N/A')} bytes")
            print(f"Status: {doc.get('status', 'N/A')}")
            if "relatorio_pericial" in doc:
                print(f"Perito: {doc['relatorio_pericial'].get('perito_responsavel', 'N/A')}")
            if "tags" in doc:
                print(f"Tags: {', '.join(doc['tags'])}")

        print("\n" + "=" * 70)
        print("DADOS POR DATA:")
        print("=" * 70)

        # Dados de hoje
        hoje = datetime.now().date()
        logs_hoje = db.logs_completos.count_documents(
            {
                "data_evento": {
                    "$gte": datetime.combine(hoje, datetime.min.time()),
                    "$lt": datetime.combine(hoje, datetime.max.time()),
                }
            }
        )
        print(f"Logs de hoje ({hoje}): {logs_hoje}")

        # Dados da última semana
        semana_atras = datetime.now().replace(day=datetime.now().day - 7)
        logs_semana = db.logs_completos.count_documents({"data_evento": {"$gte": semana_atras}})
        print(f"Logs da última semana: {logs_semana}")

        print("\n" + "=" * 70)
        print("MONGODB VISUALIZADO COM SUCESSO!")
        print("=" * 70)

        client.close()

    except Exception as e:
        print(f"Erro: {e}")


if __name__ == "__main__":
    main()
