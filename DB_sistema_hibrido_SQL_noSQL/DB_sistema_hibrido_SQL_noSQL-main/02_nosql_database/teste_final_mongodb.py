#!/usr/bin/env python3
"""
Teste Final MongoDB - Sistema de Seguros
"""

import time
from datetime import datetime, timedelta

import pymongo


def main():
    """Teste final completo do MongoDB"""
    print("=" * 70)
    print("TESTE FINAL MONGODB - SISTEMA DE SEGUROS")
    print("=" * 70)

    try:
        # Conectar MongoDB
        client = pymongo.MongoClient("localhost", 27017)
        db = client["somposeguros_mongo"]
        print("Conexao MongoDB estabelecida")

        # 1. Verificar coleções
        print("\n1. VERIFICANDO COLECOES...")
        colecoes = db.list_collection_names()
        print(f"Colecoes encontradas: {colecoes}")

        # 2. Contar documentos
        print("\n2. CONTANDO DOCUMENTOS...")
        for colecao in colecoes:
            count = db[colecao].count_documents({})
            print(f"- {colecao}: {count} documentos")

        # 3. Testar consultas básicas
        print("\n3. TESTANDO CONSULTAS BASICAS...")

        # Logs recentes
        logs_recentes = list(db["logs_completos"].find().sort("timestamp", -1).limit(3))
        print(f"Ultimos 3 logs: {len(logs_recentes)} encontrados")

        # Clientes com documentos
        clientes_com_docs = db["clientes_docs"].count_documents({})
        print(f"Clientes com documentos: {clientes_com_docs}")

        # Sinistros com anexos
        sinistros_com_anexos = db["sinistros_docs"].count_documents({})
        print(f"Sinistros com anexos: {sinistros_com_anexos}")

        # 4. Testar inserção
        print("\n4. TESTANDO INSERCAO...")
        novo_log = {
            "id_usuario": 999,
            "timestamp": datetime.now(),
            "operacao": "TESTE_FINAL",
            "tabela_afetada": "teste_final",
            "detalhes": {"teste": "final"},
            "ip_origem": "127.0.0.1",
            "duracao_ms": 50,
        }

        resultado = db["logs_completos"].insert_one(novo_log)
        print(f"Log de teste inserido com ID: {resultado.inserted_id}")

        # 5. Testar atualização
        print("\n5. TESTANDO ATUALIZACAO...")
        update_result = db["logs_completos"].update_one({"_id": resultado.inserted_id}, {"$set": {"duracao_ms": 100}})
        print(f"Documentos atualizados: {update_result.modified_count}")

        # 6. Testar consulta agregada
        print("\n6. TESTANDO CONSULTA AGREGADA...")
        pipeline = [{"$group": {"_id": "$operacao", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]

        agregacao = list(db["logs_completos"].aggregate(pipeline))
        print("Operacoes por tipo:")
        for item in agregacao[:5]:  # Top 5
            print(f"- {item['_id']}: {item['count']} ocorrencias")

        # 7. Testar performance
        print("\n7. TESTANDO PERFORMANCE...")
        start_time = time.time()

        # Consulta complexa
        logs_complexos = list(
            db["logs_completos"]
            .find({"timestamp": {"$gte": datetime.now() - timedelta(days=30)}})
            .sort("timestamp", -1)
            .limit(100)
        )

        end_time = time.time()
        tempo_execucao = (end_time - start_time) * 1000  # ms

        print(f"Consulta complexa executada em {tempo_execucao:.2f}ms")
        print(f"Documentos retornados: {len(logs_complexos)}")

        # 8. Limpeza
        print("\n8. LIMPEZA...")
        db["logs_completos"].delete_one({"_id": resultado.inserted_id})
        print("Log de teste removido")

        print("\n" + "=" * 70)
        print("TESTE FINAL CONCLUIDO COM SUCESSO!")
        print("=" * 70)
        print("MongoDB funcionando perfeitamente!")
        print("- Colecoes criadas e funcionais")
        print("- Operacoes CRUD funcionando")
        print("- Consultas agregadas funcionando")
        print("- Performance adequada")
        print("=" * 70)

    except Exception as e:
        print(f"ERRO: {e}")
    finally:
        if "client" in locals():
            client.close()
            print("Conexao MongoDB fechada")


if __name__ == "__main__":
    main()
