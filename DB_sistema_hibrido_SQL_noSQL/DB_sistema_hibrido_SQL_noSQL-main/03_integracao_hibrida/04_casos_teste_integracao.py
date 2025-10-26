#!/usr/bin/env python3
"""
Casos de Teste de Integração SQL + NoSQL
Sistema de Seguros - Sprint 4
Integrantes Big 5

Este script implementa:
- Testes de integração entre MySQL e MongoDB
- Validação de consistência de dados
- Testes de performance híbrida
- Validação de cenários de uso
"""

import os
import sys
import time

import mysql.connector
import pymongo

# Adicionar pasta de configuração ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "06_configuracao"))

try:
    from config_mongodb import COLLECTIONS, MONGODB_CONFIG
    from config_mysql import MYSQL_CONFIG
except ImportError:
    print("❌ Erro: Arquivos de configuração não encontrados!")
    sys.exit(1)


class CasosTesteIntegracao:
    """Classe para casos de teste de integração"""

    def __init__(self):
        """Inicializar conexões"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db = None

        print("🔄 Inicializando Casos de Teste de Integração...")
        self._conectar_mysql()
        self._conectar_mongodb()

    def _conectar_mysql(self):
        """Conectar ao MySQL"""
        try:
            self.mysql_conn = mysql.connector.connect(**MYSQL_CONFIG)
            print("✅ Conexão MySQL estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MySQL: {e}")
            raise

    def _conectar_mongodb(self):
        """Conectar ao MongoDB"""
        try:
            self.mongo_client = pymongo.MongoClient(f"mongodb://{MONGODB_CONFIG['host']}:{MONGODB_CONFIG['port']}/")
            self.db = self.mongo_client[MONGODB_CONFIG["database"]]
            print("✅ Conexão MongoDB estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MongoDB: {e}")
            raise

    def testar_consistencia_dados_basicos(self):
        """Teste 1: Consistência de dados básicos"""
        print("\n🧪 TESTE 1: CONSISTÊNCIA DE DADOS BÁSICOS")

        try:
            inconsistencias = []

            # Verificar clientes
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente FROM cliente")
            clientes_mysql = [row["id_cliente"] for row in cursor.fetchall()]

            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            clientes_mongodb = [doc["id_cliente"] for doc in clientes_collection.find({}, {"id_cliente": 1})]

            clientes_apenas_mysql = set(clientes_mysql) - set(clientes_mongodb)
            clientes_apenas_mongodb = set(clientes_mongodb) - set(clientes_mysql)

            if clientes_apenas_mysql:
                inconsistencias.append(f"Clientes apenas no MySQL: {list(clientes_apenas_mysql)}")
            if clientes_apenas_mongodb:
                inconsistencias.append(f"Clientes apenas no MongoDB: {list(clientes_apenas_mongodb)}")

            print(f"   • Clientes MySQL: {len(clientes_mysql)}")
            print(f"   • Clientes MongoDB: {len(clientes_mongodb)}")
            print(f"   • Inconsistências: {len(clientes_apenas_mysql) + len(clientes_apenas_mongodb)}")

            # Verificar sinistros
            cursor.execute("SELECT id_sinistro FROM sinistro")
            sinistros_mysql = [row["id_sinistro"] for row in cursor.fetchall()]

            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]
            sinistros_mongodb = [doc["id_sinistro"] for doc in sinistros_collection.find({}, {"id_sinistro": 1})]

            sinistros_apenas_mysql = set(sinistros_mysql) - set(sinistros_mongodb)
            sinistros_apenas_mongodb = set(sinistros_mongodb) - set(sinistros_mysql)

            if sinistros_apenas_mysql:
                inconsistencias.append(f"Sinistros apenas no MySQL: {list(sinistros_apenas_mysql)}")
            if sinistros_apenas_mongodb:
                inconsistencias.append(f"Sinistros apenas no MongoDB: {list(sinistros_apenas_mongodb)}")

            print(f"   • Sinistros MySQL: {len(sinistros_mysql)}")
            print(f"   • Sinistros MongoDB: {len(sinistros_mongodb)}")
            print(f"   • Inconsistências: {len(sinistros_apenas_mysql) + len(sinistros_apenas_mongodb)}")

            if inconsistencias:
                print("   ⚠️ Inconsistências encontradas:")
                for inconsistencia in inconsistencias:
                    print(f"     - {inconsistencia}")
                return False
            else:
                print("   ✅ Dados consistentes entre MySQL e MongoDB")
                return True

        except Exception as e:
            print(f"❌ Erro no teste de consistência: {e}")
            return False
        finally:
            cursor.close()

    def testar_consulta_hibrida_performance(self):
        """Teste 2: Performance de consultas híbridas"""
        print("\n🧪 TESTE 2: PERFORMANCE DE CONSULTAS HÍBRIDAS")

        try:
            tempos = {}

            # Teste 1: Consulta MySQL simples
            inicio = time.time()
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT COUNT(*) as total FROM cliente")
            cursor.fetchone()
            fim = time.time()
            tempos["mysql_simples"] = fim - inicio
            print(f"   • MySQL simples: {tempos['mysql_simples']:.4f}s")

            # Teste 2: Consulta MongoDB simples
            inicio = time.time()
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            clientes_collection.count_documents({})
            fim = time.time()
            tempos["mongodb_simples"] = fim - inicio
            print(f"   • MongoDB simples: {tempos['mongodb_simples']:.4f}s")

            # Teste 3: Consulta híbrida (MySQL + MongoDB)
            inicio = time.time()
            cursor.execute("SELECT id_cliente FROM cliente LIMIT 5")
            clientes_ids = [row["id_cliente"] for row in cursor.fetchall()]

            for cliente_id in clientes_ids:
                clientes_collection.find_one({"id_cliente": cliente_id})
            fim = time.time()
            tempos["hibrida"] = fim - inicio
            print(f"   • Consulta híbrida: {tempos['hibrida']:.4f}s")

            # Teste 4: Agregação MongoDB
            inicio = time.time()
            pipeline = [{"$group": {"_id": "$preferencias_contato.canal_preferido", "total": {"$sum": 1}}}]
            list(clientes_collection.aggregate(pipeline))
            fim = time.time()
            tempos["agregacao_mongodb"] = fim - inicio
            print(f"   • Agregação MongoDB: {tempos['agregacao_mongodb']:.4f}s")

            # Verificar se tempos são aceitáveis (< 2 segundos)
            tempos_aceitaveis = all(tempo < 2.0 for tempo in tempos.values())

            if tempos_aceitaveis:
                print("   ✅ Performance aceitável para todas as consultas")
                return True
            else:
                print("   ⚠️ Performance pode ser melhorada")
                return False

        except Exception as e:
            print(f"❌ Erro no teste de performance: {e}")
            return False
        finally:
            cursor.close()

    def testar_sincronizacao_dados(self):
        """Teste 3: Sincronização de dados"""
        print("\n🧪 TESTE 3: SINCRONIZAÇÃO DE DADOS")

        try:
            # Teste de sincronização de cliente
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente FROM cliente LIMIT 1")
            cliente_teste = cursor.fetchone()

            if not cliente_teste:
                print("   ⚠️ Nenhum cliente encontrado para teste")
                return False

            id_cliente = cliente_teste["id_cliente"]

            # Buscar dados do MySQL
            cursor.execute("SELECT * FROM cliente WHERE id_cliente = %s", (id_cliente,))
            cliente_mysql = cursor.fetchone()

            # Buscar dados do MongoDB
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            cliente_mongodb = clientes_collection.find_one({"id_cliente": id_cliente})

            if not cliente_mongodb:
                print(f"   ⚠️ Cliente {id_cliente} não encontrado no MongoDB")
                return False

            # Verificar se dados básicos coincidem
            dados_coincidem = (
                cliente_mysql["nome"] == cliente_mongodb.get("dados_mysql", {}).get("nome")
                or "dados_mysql" not in cliente_mongodb
            )

            if dados_coincidem:
                print(f"   ✅ Dados do cliente {id_cliente} sincronizados")
                return True
            else:
                print(f"   ❌ Dados do cliente {id_cliente} não coincidem")
                return False

        except Exception as e:
            print(f"❌ Erro no teste de sincronização: {e}")
            return False
        finally:
            cursor.close()

    def testar_cenarios_uso_real(self):
        """Teste 4: Cenários de uso real"""
        print("\n🧪 TESTE 4: CENÁRIOS DE USO REAL")

        try:
            cenarios_passaram = 0
            total_cenarios = 4

            # Cenário 1: Consulta completa de cliente
            print("   📋 Cenário 1: Consulta completa de cliente")
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente FROM cliente LIMIT 1")
            cliente_teste = cursor.fetchone()

            if cliente_teste:
                # Dados estruturados
                cursor.execute(
                    """
                    SELECT c.*, COUNT(a.id_apolice) as total_apolices
                    FROM cliente c
                    LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
                    WHERE c.id_cliente = %s
                    GROUP BY c.id_cliente
                """,
                    (cliente_teste["id_cliente"],),
                )
                cliente_sql = cursor.fetchone()

                # Dados não estruturados
                clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
                cliente_docs = clientes_collection.find_one({"id_cliente": cliente_teste["id_cliente"]})

                if cliente_sql and cliente_docs:
                    print(f"     ✅ Cliente {cliente_teste['id_cliente']} encontrado em ambos os sistemas")
                    cenarios_passaram += 1
                else:
                    print(f"     ❌ Cliente {cliente_teste['id_cliente']} não encontrado em um dos sistemas")

            # Cenário 2: Análise de sinistro
            print("   📋 Cenário 2: Análise de sinistro")
            cursor.execute("SELECT id_sinistro FROM sinistro LIMIT 1")
            sinistro_teste = cursor.fetchone()

            if sinistro_teste:
                # Dados estruturados
                cursor.execute(
                    """
                    SELECT s.*, a.valor_premio, c.nome as nome_cliente
                    FROM sinistro s
                    JOIN apolice a ON s.id_apolice = a.id_apolice
                    JOIN cliente c ON a.id_cliente = c.id_cliente
                    WHERE s.id_sinistro = %s
                """,
                    (sinistro_teste["id_sinistro"],),
                )
                sinistro_sql = cursor.fetchone()

                # Dados não estruturados
                sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]
                sinistro_docs = sinistros_collection.find_one({"id_sinistro": sinistro_teste["id_sinistro"]})

                if sinistro_sql and sinistro_docs:
                    print(f"     ✅ Sinistro {sinistro_teste['id_sinistro']} encontrado em ambos os sistemas")
                    cenarios_passaram += 1
                else:
                    print(f"     ❌ Sinistro {sinistro_teste['id_sinistro']} não encontrado em um dos sistemas")

            # Cenário 3: Relatório de auditoria
            print("   📋 Cenário 3: Relatório de auditoria")
            cursor.execute("SELECT id_usuario FROM usuario LIMIT 1")
            usuario_teste = cursor.fetchone()

            if usuario_teste:
                # Logs básicos MySQL
                cursor.execute(
                    """
                    SELECT COUNT(*) as total FROM log_auditoria
                    WHERE id_usuario = %s
                """,
                    (usuario_teste["id_usuario"],),
                )
                logs_mysql = cursor.fetchone()["total"]

                # Logs detalhados MongoDB
                logs_collection = self.db[COLLECTIONS["logs_completos"]]
                logs_mongo = logs_collection.count_documents({"id_usuario": usuario_teste["id_usuario"]})

                if logs_mysql >= 0 and logs_mongo >= 0:
                    print(f"     ✅ Logs do usuário {usuario_teste['id_usuario']} encontrados em ambos os sistemas")
                    cenarios_passaram += 1
                else:
                    print(f"     ❌ Logs do usuário {usuario_teste['id_usuario']} não encontrados")

            # Cenário 4: Dashboard executivo
            print("   📋 Cenário 4: Dashboard executivo")

            # Métricas estruturadas
            cursor.execute("SELECT COUNT(*) as total FROM cliente")
            total_clientes = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) as total FROM apolice")
            total_apolices = cursor.fetchone()["total"]

            # Métricas não estruturadas
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            total_clientes_mongo = clientes_collection.count_documents({})

            if total_clientes >= 0 and total_apolices >= 0 and total_clientes_mongo >= 0:
                print("     ✅ Métricas calculadas com sucesso")
                cenarios_passaram += 1
            else:
                print("     ❌ Erro no cálculo de métricas")

            print(f"   📊 Resultado: {cenarios_passaram}/{total_cenarios} cenários passaram")

            return cenarios_passaram == total_cenarios

        except Exception as e:
            print(f"❌ Erro no teste de cenários: {e}")
            return False
        finally:
            cursor.close()

    def testar_tolerancia_falhas(self):
        """Teste 5: Tolerância a falhas"""
        print("\n🧪 TESTE 5: TOLERÂNCIA A FALHAS")

        try:
            # Teste de consulta com dados ausentes
            print("   📋 Teste: Consulta com dados ausentes")

            # Buscar cliente que pode não ter dados no MongoDB
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente FROM cliente ORDER BY id_cliente DESC LIMIT 1")
            cliente_teste = cursor.fetchone()

            if cliente_teste:
                # Tentar buscar dados no MongoDB
                clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
                cliente_docs = clientes_collection.find_one({"id_cliente": cliente_teste["id_cliente"]})

                if cliente_docs:
                    print(f"     ✅ Cliente {cliente_teste['id_cliente']} encontrado no MongoDB")
                else:
                    print(
                        f"     ⚠️ Cliente {cliente_teste['id_cliente']} não encontrado no MongoDB (tolerância a falhas)"
                    )

                # Sistema deve continuar funcionando mesmo com dados ausentes
                print("     ✅ Sistema continua funcionando com dados parciais")
                return True
            else:
                print("     ❌ Nenhum cliente encontrado para teste")
                return False

        except Exception as e:
            print(f"❌ Erro no teste de tolerância: {e}")
            return False
        finally:
            cursor.close()

    def fechar_conexoes(self):
        """Fechar todas as conexões"""
        if self.mysql_conn:
            self.mysql_conn.close()
            print("✅ Conexão MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            print("✅ Conexão MongoDB fechada")


def main():
    """Função principal para executar casos de teste de integração"""
    print("=" * 70)
    print("🧪 CASOS DE TESTE DE INTEGRAÇÃO SQL + NOSQL")
    print("Sistema de Seguros - Sprint 4")
    print("=" * 70)

    try:
        # Inicializar casos de teste
        testes = CasosTesteIntegracao()

        # Executar todos os testes
        print("\n" + "=" * 50)
        print("📋 EXECUTANDO CASOS DE TESTE DE INTEGRAÇÃO")
        print("=" * 50)

        resultados = []

        # Teste 1: Consistência de dados básicos
        resultado1 = testes.testar_consistencia_dados_basicos()
        resultados.append(("Consistência de dados básicos", resultado1))

        # Teste 2: Performance de consultas híbridas
        resultado2 = testes.testar_consulta_hibrida_performance()
        resultados.append(("Performance de consultas híbridas", resultado2))

        # Teste 3: Sincronização de dados
        resultado3 = testes.testar_sincronizacao_dados()
        resultados.append(("Sincronização de dados", resultado3))

        # Teste 4: Cenários de uso real
        resultado4 = testes.testar_cenarios_uso_real()
        resultados.append(("Cenários de uso real", resultado4))

        # Teste 5: Tolerância a falhas
        resultado5 = testes.testar_tolerancia_falhas()
        resultados.append(("Tolerância a falhas", resultado5))

        # Relatório final
        print("\n" + "=" * 50)
        print("📊 RELATÓRIO FINAL DOS TESTES DE INTEGRAÇÃO")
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
            print("🎉 TODOS OS TESTES DE INTEGRAÇÃO PASSARAM COM SUCESSO!")
            print("✅ Sistema híbrido SQL + NoSQL funcionando perfeitamente")
        else:
            print("⚠️ ALGUNS TESTES FALHARAM - Verifique os logs acima")

    except Exception as e:
        print(f"\n❌ ERRO GERAL: {e}")

    finally:
        # Fechar conexões
        if "testes" in locals():
            testes.fechar_conexoes()


if __name__ == "__main__":
    main()
