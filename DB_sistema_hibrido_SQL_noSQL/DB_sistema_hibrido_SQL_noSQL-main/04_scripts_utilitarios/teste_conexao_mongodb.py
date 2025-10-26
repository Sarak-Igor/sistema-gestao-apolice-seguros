#!/usr/bin/env python3
"""
Teste de Conexão MongoDB
Sistema de Seguros - Sprint 4
Integrantes Big 5
"""

import sys
from datetime import datetime

import pymongo


def testar_conexao_mongodb():
    """Testa a conexão com o MongoDB"""

    try:
        # Conectar ao MongoDB
        print("🔄 Conectando ao MongoDB...")
        client = pymongo.MongoClient("mongodb://localhost:27017/")

        # Testar conexão
        client.admin.command("ping")
        print("✅ Conexão com MongoDB estabelecida com sucesso!")

        # Listar bancos de dados
        print("\n📊 Bancos de dados disponíveis:")
        for db_name in client.list_database_names():
            print(f"   - {db_name}")

        # Criar banco de dados do projeto
        db = client.somposeguros_mongo
        print("\n🎯 Banco 'somposeguros_mongo' criado/acessado com sucesso!")

        # Teste de inserção
        colecao_teste = db.teste_conexao
        documento_teste = {
            "teste": True,
            "data": datetime.now(),
            "mensagem": "Conexão MongoDB funcionando!",
            "projeto": "Sistema de Seguros - Sprint 4",
            "integrantes": [
                "Lucca Phelipe Masini RM 564121",
                "Luis Fernando de Oliveira Salgado RM 561401",
                "Igor Paixão Sarak RM 563726",
                "Bernardo Braga Perobeli RM 562468",
            ],
        }

        resultado = colecao_teste.insert_one(documento_teste)
        print(f"✅ Documento inserido com ID: {resultado.inserted_id}")

        # Teste de consulta
        documento_encontrado = colecao_teste.find_one({"_id": resultado.inserted_id})
        print(f"✅ Documento encontrado: {documento_encontrado['mensagem']}")

        # Teste de contagem
        total_documentos = colecao_teste.count_documents({})
        print(f"📊 Total de documentos na coleção: {total_documentos}")

        # Limpar dados de teste
        colecao_teste.drop()
        print("🧹 Dados de teste removidos")

        client.close()
        print("✅ Teste de conexão concluído com sucesso!")
        return True

    except pymongo.errors.ConnectionFailure as e:
        print(f"❌ Erro de conexão: {e}")
        print("💡 Verifique se o MongoDB está rodando: net start MongoDB")
        return False

    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False


def verificar_instalacao_pymongo():
    """Verifica se o PyMongo está instalado corretamente"""

    try:
        import pymongo

        print(f"✅ PyMongo instalado - Versão: {pymongo.version}")
        return True
    except ImportError:
        print("❌ PyMongo não encontrado!")
        print("💡 Execute: pip install pymongo")
        return False


def main():
    """Função principal do teste"""

    print("=" * 70)
    print("🧪 TESTE DE CONEXÃO MONGODB")
    print("Sistema de Seguros - Sprint 4")
    print("Integrantes Big 5")
    print("=" * 70)

    # Verificar PyMongo
    if not verificar_instalacao_pymongo():
        sys.exit(1)

    print("\n" + "=" * 50)
    print("🔍 INICIANDO TESTES...")
    print("=" * 50)

    # Testar conexão
    sucesso = testar_conexao_mongodb()

    print("\n" + "=" * 50)
    if sucesso:
        print("🎉 MONGODB CONFIGURADO E FUNCIONANDO!")
        print("✅ Pronto para implementar o sistema híbrido SQL + NoSQL")
        print("📋 Próximos passos:")
        print("   1. Criar script principal de integração")
        print("   2. Implementar coleções MongoDB")
        print("   3. Desenvolver consultas híbridas")
        print("   4. Criar casos de teste")
    else:
        print("❌ PROBLEMAS ENCONTRADOS!")
        print("💡 Soluções:")
        print("   1. Verifique se o MongoDB está rodando: net start MongoDB")
        print("   2. Verifique se a porta 27017 está livre")
        print("   3. Execute como administrador se necessário")
        print("   4. Consulte o guia de instalação: 07_guia_instalacao_mongodb.md")

    print("=" * 50)


if __name__ == "__main__":
    main()
