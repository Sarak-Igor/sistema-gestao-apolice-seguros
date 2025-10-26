#!/usr/bin/env python3
"""
Script para Visualizar Dados do MongoDB
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import json
from datetime import datetime

from pymongo import MongoClient


def conectar_mongodb():
    """Conectar ao MongoDB"""
    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["somposeguros_mongo"]
        return client, db
    except Exception as e:
        print(f"Erro ao conectar ao MongoDB: {e}")
        return None, None


def visualizar_estatisticas(db):
    """Visualizar estatísticas gerais"""
    print("=" * 70)
    print("ESTATÍSTICAS DO MONGODB")
    print("=" * 70)

    # Estatísticas gerais
    collections = db.list_collection_names()
    print(f"Coleções encontradas: {len(collections)}")
    for collection_name in collections:
        count = db[collection_name].count_documents({})
        print(f"  - {collection_name}: {count} documentos")

    print()


def visualizar_logs_completos(db, limite=10):
    """Visualizar logs completos"""
    print("=" * 70)
    print("LOGS COMPLETOS")
    print("=" * 70)

    logs = list(db.logs_completos.find().sort("data_evento", -1).limit(limite))

    for i, log in enumerate(logs, 1):
        print(f"\n--- LOG {i} ---")
        print(f"Data: {log.get('data_evento', 'N/A')}")
        print(f"Usuário: {log.get('usuario_id', 'N/A')}")
        print(f"Operação: {log.get('tipo_evento', 'N/A')}")
        print(f"Descrição: {log.get('descricao', 'N/A')}")

        if "detalhes" in log:
            print(f"IP: {log['detalhes'].get('ip_origem', 'N/A')}")
            print(f"User Agent: {log['detalhes'].get('user_agent', 'N/A')[:50]}...")
            print(f"Resultado: {log['detalhes'].get('resultado', 'N/A')}")


def visualizar_clientes_docs(db, limite=5):
    """Visualizar documentos de clientes"""
    print("\n" + "=" * 70)
    print("DOCUMENTOS DE CLIENTES")
    print("=" * 70)

    docs = list(db.clientes_docs.find().limit(limite))

    for i, doc in enumerate(docs, 1):
        print(f"\n--- DOCUMENTO CLIENTE {i} ---")
        print(f"Cliente ID: {doc.get('cliente_id', 'N/A')}")
        print(f"Tipo Documento: {doc.get('tipo_documento', 'N/A')}")
        print(f"Nome Arquivo: {doc.get('nome_arquivo', 'N/A')}")
        print(f"Tamanho: {doc.get('tamanho_bytes', 'N/A')} bytes")
        print(f"Status: {doc.get('status', 'N/A')}")
        print(f"Data Upload: {doc.get('data_upload', 'N/A')}")

        if "metadados" in doc:
            print(f"Formato: {doc['metadados'].get('formato', 'N/A')}")
            print(f"Qualidade: {doc['metadados'].get('qualidade', 'N/A')}")

        if "preferencias_contato" in doc:
            print(f"Canal Preferido: {doc['preferencias_contato'].get('canal_preferido', 'N/A')}")

        print(f"Score de Risco: {doc.get('score_risco', 'N/A')}")


def visualizar_sinistros_docs(db, limite=5):
    """Visualizar documentos de sinistros"""
    print("\n" + "=" * 70)
    print("DOCUMENTOS DE SINISTROS")
    print("=" * 70)

    docs = list(db.sinistros_docs.find().limit(limite))

    for i, doc in enumerate(docs, 1):
        print(f"\n--- DOCUMENTO SINISTRO {i} ---")
        print(f"Sinistro ID: {doc.get('sinistro_id', 'N/A')}")
        print(f"Tipo Anexo: {doc.get('tipo_anexo', 'N/A')}")
        print(f"Nome Arquivo: {doc.get('nome_arquivo', 'N/A')}")
        print(f"Tamanho: {doc.get('tamanho_bytes', 'N/A')} bytes")
        print(f"Status: {doc.get('status', 'N/A')}")
        print(f"Data Upload: {doc.get('data_upload', 'N/A')}")

        if "metadados" in doc:
            print(f"Formato: {doc['metadados'].get('formato', 'N/A')}")
            print(f"Resolução: {doc['metadados'].get('resolucao', 'N/A')}")
            print(f"Equipamento: {doc['metadados'].get('equipamento', 'N/A')}")

        if "relatorio_pericial" in doc:
            print(f"Perito: {doc['relatorio_pericial'].get('perito_responsavel', 'N/A')}")
            print(f"Data Vistoria: {doc['relatorio_pericial'].get('data_vistoria', 'N/A')}")

        if "tags" in doc:
            print(f"Tags: {', '.join(doc['tags'])}")


def visualizar_por_data(db):
    """Visualizar dados por data"""
    print("\n" + "=" * 70)
    print("DADOS POR DATA")
    print("=" * 70)

    hoje = datetime.now().date()

    # Logs de hoje
    logs_hoje = db.logs_completos.count_documents(
        {
            "data_evento": {
                "$gte": datetime.combine(hoje, datetime.min.time()),
                "$lt": datetime.combine(hoje, datetime.max.time()),
            }
        }
    )
    print(f"Logs de hoje ({hoje}): {logs_hoje}")

    # Logs da última semana
    semana_atras = datetime.now().replace(day=datetime.now().day - 7)
    logs_semana = db.logs_completos.count_documents({"data_evento": {"$gte": semana_atras}})
    print(f"Logs da última semana: {logs_semana}")


def exportar_dados(db, arquivo="dados_mongodb.json"):
    """Exportar dados para JSON"""
    print("\n" + "=" * 70)
    print("EXPORTANDO DADOS")
    print("=" * 70)

    dados_export = {}

    # Exportar logs
    logs = list(db.logs_completos.find().limit(50))
    dados_export["logs_completos"] = logs
    print(f"Exportados {len(logs)} logs")

    # Exportar documentos de clientes
    clientes_docs = list(db.clientes_docs.find())
    dados_export["clientes_docs"] = clientes_docs
    print(f"Exportados {len(clientes_docs)} documentos de clientes")

    # Exportar documentos de sinistros
    sinistros_docs = list(db.sinistros_docs.find())
    dados_export["sinistros_docs"] = sinistros_docs
    print(f"Exportados {len(sinistros_docs)} documentos de sinistros")

    # Salvar arquivo
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(dados_export, f, indent=2, default=str, ensure_ascii=False)

    print(f"Dados exportados para: {arquivo}")


def menu_interativo():
    """Menu interativo para visualização"""
    client, db = conectar_mongodb()
    if client is None or db is None:
        return

    while True:
        print("\n" + "=" * 70)
        print("VISUALIZADOR MONGODB - SISTEMA DE SEGUROS")
        print("=" * 70)
        print("1. Ver estatísticas gerais")
        print("2. Ver logs completos (últimos 10)")
        print("3. Ver documentos de clientes (5 primeiros)")
        print("4. Ver documentos de sinistros (5 primeiros)")
        print("5. Ver dados por data")
        print("6. Exportar dados para JSON")
        print("7. Ver logs de hoje")
        print("8. Ver todos os logs")
        print("0. Sair")
        print("=" * 70)

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            visualizar_estatisticas(db)
        elif opcao == "2":
            visualizar_logs_completos(db, 10)
        elif opcao == "3":
            visualizar_clientes_docs(db, 5)
        elif opcao == "4":
            visualizar_sinistros_docs(db, 5)
        elif opcao == "5":
            visualizar_por_data(db)
        elif opcao == "6":
            exportar_dados(db)
        elif opcao == "7":
            visualizar_logs_completos(db, 20)
        elif opcao == "8":
            visualizar_logs_completos(db, 50)
        elif opcao == "0":
            break
        else:
            print("Opção inválida!")

        input("\nPressione Enter para continuar...")

    client.close()


def main():
    """Função principal"""
    print("VISUALIZADOR MONGODB")
    print("Sistema de Gerenciamento de Apólices de Seguro - Sprint 3")

    # Verificar conexão
    client, db = conectar_mongodb()
    if client is None or db is None:
        print("Não foi possível conectar ao MongoDB!")
        return

    # Mostrar estatísticas iniciais
    visualizar_estatisticas(db)

    # Perguntar se quer menu interativo
    resposta = input("\nDeseja usar o menu interativo? (s/N): ").strip().lower()

    if resposta in ["s", "sim", "y", "yes"]:
        menu_interativo()
    else:
        # Mostrar dados básicos
        visualizar_logs_completos(db, 5)
        visualizar_clientes_docs(db, 3)
        visualizar_sinistros_docs(db, 3)

    client.close()
    print("\nConexão fechada!")


if __name__ == "__main__":
    main()
