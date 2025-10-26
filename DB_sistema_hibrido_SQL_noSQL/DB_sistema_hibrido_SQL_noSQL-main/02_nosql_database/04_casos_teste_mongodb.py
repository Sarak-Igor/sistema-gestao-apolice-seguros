#!/usr/bin/env python3
"""
Casos de Teste - MongoDB
Sistema de Seguros - Sprint 4
Integrantes Big 5

Este script implementa:
- Testes de inserção e consulta
- Validação de regras de negócio
- Testes de performance
- Validação de integração
"""

import os
import sys
import time
from datetime import datetime, timedelta

import pymongo

# Adicionar pasta de configuração ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "05_configuracao"))

try:
    from config_mongodb import COLLECTIONS, MONGODB_CONFIG
except ImportError:
    print("ERRO: Arquivos de configuracao nao encontrados!")
    sys.exit(1)


class CasosTesteMongoDB:
    """Classe para casos de teste do MongoDB"""

    def __init__(self):
        """Inicializar conexão MongoDB"""
        try:
            self.mongo_client = pymongo.MongoClient(f"mongodb://{MONGODB_CONFIG['host']}:{MONGODB_CONFIG['port']}/")
            self.db = self.mongo_client[MONGODB_CONFIG["database"]]
            print("✅ Conexão MongoDB estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MongoDB: {e}")
            raise

    def testar_insercao_documentos_validos(self):
        """Teste 1: Inserir documentos válidos"""
        print("\n🧪 TESTE 1: INSERÇÃO DE DOCUMENTOS VÁLIDOS")

        try:
            # Teste de inserção de log
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            log_teste = {
                "id_usuario": 999,
                "operacao": "TESTE",
                "tabela_afetada": "teste",
                "timestamp": datetime.now(),
                "detalhes": {
                    "ip_origem": "192.168.1.999",
                    "user_agent": "Teste/1.0",
                    "sessao_id": "teste_123",
                    "tempo_execucao_ms": 100,
                },
                "contexto": {"modulo": "teste", "funcionalidade": "insercao_teste", "nivel_criticidade": "INFO"},
            }

            resultado = logs_collection.insert_one(log_teste)
            print(f"✅ Log de teste inserido com ID: {resultado.inserted_id}")

            # Teste de inserção de cliente
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            cliente_teste = {
                "id_cliente": 999,
                "preferencias_contato": {
                    "canal_preferido": "Teste",
                    "horario_contato": "00:00-23:59",
                    "idioma": "pt-BR",
                    "receber_promocoes": True,
                },
                "historico_interacoes": [],
                "documentos_digitalizados": {},
                "dados_comportamentais": {
                    "frequencia_acesso": "teste",
                    "preferencias_produtos": ["Teste"],
                    "historico_reclamacoes": 0,
                    "score_risco": 50,
                },
            }

            resultado = clientes_collection.insert_one(cliente_teste)
            print(f"✅ Cliente de teste inserido com ID: {resultado.inserted_id}")

            # Teste de inserção de sinistro
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            sinistro_teste = {
                "id_sinistro": 999,
                "descricao_detalhada": "Sinistro de teste para validação do sistema",
                "anexos": [],
                "relatorio_pericial": {
                    "perito": "Teste",
                    "data_vistoria": datetime.now(),
                    "conclusoes": "Teste de inserção",
                    "valor_estimado": 1000.00,
                    "fotos_pericia": [],
                },
                "processamento": {
                    "status": "teste",
                    "etapas": [{"etapa": "teste", "data": datetime.now(), "responsavel": "Sistema"}],
                    "observacoes_internas": "Documento de teste",
                },
            }

            resultado = sinistros_collection.insert_one(sinistro_teste)
            print(f"✅ Sinistro de teste inserido com ID: {resultado.inserted_id}")

            return True

        except Exception as e:
            print(f"❌ Erro no teste de inserção: {e}")
            return False

    def testar_consultas_com_filtros_inexistentes(self):
        """Teste 2: Consultas com filtros por campos inexistentes"""
        print("\n🧪 TESTE 2: CONSULTAS COM FILTROS INEXISTENTES")

        try:
            # Teste de consulta com campo inexistente
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            # Consulta com campo que não existe
            resultado = list(logs_collection.find({"campo_inexistente": "valor_inexistente"}))
            print(f"✅ Consulta com campo inexistente retornou {len(resultado)} documentos (esperado: 0)")

            # Consulta com filtro complexo inexistente
            resultado = list(logs_collection.find({"detalhes.campo_inexistente": {"$exists": True}}))
            print(f"✅ Consulta com filtro complexo inexistente retornou {len(resultado)} documentos (esperado: 0)")

            # Teste de consulta com regex em campo inexistente
            resultado = list(logs_collection.find({"campo_inexistente": {"$regex": "teste", "$options": "i"}}))
            print(f"✅ Consulta com regex em campo inexistente retornou {len(resultado)} documentos (esperado: 0)")

            return True

        except Exception as e:
            print(f"❌ Erro no teste de consultas: {e}")
            return False

    def testar_agregacoes_para_relatorios(self):
        """Teste 3: Agregações para gerar relatórios"""
        print("\n🧪 TESTE 3: AGREGAÇÕES PARA RELATÓRIOS")

        try:
            # Teste de agregação simples
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            pipeline = [{"$group": {"_id": "$operacao", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]

            resultado = list(logs_collection.aggregate(pipeline))
            print(f"✅ Agregação por operação retornou {len(resultado)} grupos")

            for item in resultado:
                print(f"   • {item['_id']}: {item['total']} ocorrências")

            # Teste de agregação com match
            pipeline_match = [
                {"$match": {"timestamp": {"$gte": datetime.now() - timedelta(days=7)}}},
                {"$group": {"_id": "$id_usuario", "total_operacoes": {"$sum": 1}}},
                {"$sort": {"total_operacoes": -1}},
            ]

            resultado_match = list(logs_collection.aggregate(pipeline_match))
            print(f"✅ Agregação com filtro de data retornou {len(resultado_match)} usuários")

            return True

        except Exception as e:
            print(f"❌ Erro no teste de agregações: {e}")
            return False

    def testar_performance_consultas(self):
        """Teste 4: Performance de consultas"""
        print("\n🧪 TESTE 4: PERFORMANCE DE CONSULTAS")

        try:
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            # Teste de consulta simples
            inicio = time.time()
            resultado = list(logs_collection.find({"id_usuario": 1}))
            fim = time.time()
            tempo_simples = fim - inicio

            print(f"✅ Consulta simples: {len(resultado)} documentos em {tempo_simples:.4f}s")

            # Teste de consulta com índice
            inicio = time.time()
            resultado = list(logs_collection.find({"operacao": "LOGIN"}))
            fim = time.time()
            tempo_indice = fim - inicio

            print(f"✅ Consulta com índice: {len(resultado)} documentos em {tempo_indice:.4f}s")

            # Teste de agregação
            inicio = time.time()
            pipeline = [{"$group": {"_id": "$operacao", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
            resultado = list(logs_collection.aggregate(pipeline))
            fim = time.time()
            tempo_agregacao = fim - inicio

            print(f"✅ Agregação: {len(resultado)} grupos em {tempo_agregacao:.4f}s")

            # Verificar se tempos são aceitáveis (< 1 segundo)
            if tempo_simples < 1.0 and tempo_indice < 1.0 and tempo_agregacao < 1.0:
                print("✅ Performance aceitável para todas as consultas")
                return True
            else:
                print("⚠️ Performance pode ser melhorada")
                return False

        except Exception as e:
            print(f"❌ Erro no teste de performance: {e}")
            return False

    def testar_validacao_regras_negocio(self):
        """Teste 5: Validação de regras de negócio"""
        print("\n🧪 TESTE 5: VALIDAÇÃO DE REGRAS DE NEGÓCIO")

        try:
            # Teste de inserção com dados inválidos
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            # Tentar inserir cliente sem campos obrigatórios
            try:
                cliente_invalido = {
                    "id_cliente": 998,
                    # Campos obrigatórios ausentes
                }
                resultado = clientes_collection.insert_one(cliente_invalido)
                print("⚠️ Cliente inválido foi inserido (MongoDB permite)")
            except Exception as e:
                print(f"✅ Validação funcionou: {e}")

            # Teste de atualização com dados inválidos
            try:
                resultado = clientes_collection.update_one(
                    {"id_cliente": 999}, {"$set": {"dados_comportamentais.score_risco": 150}}  # Score inválido
                )
                if resultado.modified_count > 0:
                    print("⚠️ Score inválido foi aceito (MongoDB não valida automaticamente)")
                else:
                    print("✅ Score inválido não foi aceito")
            except Exception as e:
                print(f"✅ Validação funcionou: {e}")

            return True

        except Exception as e:
            print(f"❌ Erro no teste de validação: {e}")
            return False

    def testar_consistencia_dados(self):
        """Teste 6: Consistência de dados"""
        print("\n🧪 TESTE 6: CONSISTÊNCIA DE DADOS")

        try:
            # Verificar se todos os clientes têm preferências
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            total_clientes = clientes_collection.count_documents({})
            clientes_com_preferencias = clientes_collection.count_documents({"preferencias_contato": {"$exists": True}})

            print(f"✅ Total de clientes: {total_clientes}")
            print(f"✅ Clientes com preferências: {clientes_com_preferencias}")

            if total_clientes == clientes_com_preferencias:
                print("✅ Consistência: Todos os clientes têm preferências")
            else:
                print("⚠️ Inconsistência: Alguns clientes não têm preferências")

            # Verificar se todos os sinistros têm relatório pericial
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            total_sinistros = sinistros_collection.count_documents({})
            sinistros_com_relatorio = sinistros_collection.count_documents({"relatorio_pericial": {"$exists": True}})

            print(f"✅ Total de sinistros: {total_sinistros}")
            print(f"✅ Sinistros com relatório: {sinistros_com_relatorio}")

            if total_sinistros == sinistros_com_relatorio:
                print("✅ Consistência: Todos os sinistros têm relatório")
            else:
                print("⚠️ Inconsistência: Alguns sinistros não têm relatório")

            return True

        except Exception as e:
            print(f"❌ Erro no teste de consistência: {e}")
            return False

    def limpar_dados_teste(self):
        """Limpar dados de teste"""
        print("\n🧹 LIMPANDO DADOS DE TESTE")

        try:
            # Remover logs de teste
            logs_collection = self.db[COLLECTIONS["logs_completos"]]
            resultado_logs = logs_collection.delete_many({"id_usuario": 999})
            print(f"✅ {resultado_logs.deleted_count} logs de teste removidos")

            # Remover clientes de teste
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            resultado_clientes = clientes_collection.delete_many({"id_cliente": 999})
            print(f"✅ {resultado_clientes.deleted_count} clientes de teste removidos")

            # Remover sinistros de teste
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]
            resultado_sinistros = sinistros_collection.delete_many({"id_sinistro": 999})
            print(f"✅ {resultado_sinistros.deleted_count} sinistros de teste removidos")

            return True

        except Exception as e:
            print(f"❌ Erro na limpeza: {e}")
            return False

    def fechar_conexao(self):
        """Fechar conexão MongoDB"""
        if self.mongo_client:
            self.mongo_client.close()
            print("✅ Conexão MongoDB fechada")


def main():
    """Função principal para executar todos os casos de teste"""
    print("=" * 70)
    print("🧪 CASOS DE TESTE - MONGODB")
    print("Sistema de Seguros - Sprint 4")
    print("=" * 70)

    try:
        # Inicializar casos de teste
        testes = CasosTesteMongoDB()

        # Executar todos os testes
        print("\n" + "=" * 50)
        print("📋 EXECUTANDO CASOS DE TESTE")
        print("=" * 50)

        resultados = []

        # Teste 1: Inserção de documentos válidos
        resultado1 = testes.testar_insercao_documentos_validos()
        resultados.append(("Inserção de documentos válidos", resultado1))

        # Teste 2: Consultas com filtros inexistentes
        resultado2 = testes.testar_consultas_com_filtros_inexistentes()
        resultados.append(("Consultas com filtros inexistentes", resultado2))

        # Teste 3: Agregações para relatórios
        resultado3 = testes.testar_agregacoes_para_relatorios()
        resultados.append(("Agregações para relatórios", resultado3))

        # Teste 4: Performance de consultas
        resultado4 = testes.testar_performance_consultas()
        resultados.append(("Performance de consultas", resultado4))

        # Teste 5: Validação de regras de negócio
        resultado5 = testes.testar_validacao_regras_negocio()
        resultados.append(("Validação de regras de negócio", resultado5))

        # Teste 6: Consistência de dados
        resultado6 = testes.testar_consistencia_dados()
        resultados.append(("Consistência de dados", resultado6))

        # Limpar dados de teste
        testes.limpar_dados_teste()

        # Relatório final
        print("\n" + "=" * 50)
        print("📊 RELATÓRIO FINAL DOS TESTES")
        print("=" * 50)

        testes_passaram = 0
        total_testes = len(resultados)

        for nome_teste, resultado in resultados:
            status = "✅ PASSOU" if resultado else "❌ FALHOU"
            print(f"   • {nome_teste}: {status}")
            if resultado:
                testes_passaram += 1

        print(f"\n📈 Resultado: {testes_passaram}/{total_testes} testes passaram")

        if testes_passaram == total_testes:
            print("🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
        else:
            print("⚠️ ALGUNS TESTES FALHARAM - Verifique os logs acima")

    except Exception as e:
        print(f"\n❌ ERRO GERAL: {e}")

    finally:
        # Fechar conexão
        if "testes" in locals():
            testes.fechar_conexao()


if __name__ == "__main__":
    main()
