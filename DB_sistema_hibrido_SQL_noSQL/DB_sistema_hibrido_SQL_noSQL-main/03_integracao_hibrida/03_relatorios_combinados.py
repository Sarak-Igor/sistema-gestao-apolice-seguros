#!/usr/bin/env python3
"""
Relatórios Combinados SQL + NoSQL
Sistema de Seguros - Sprint 4
Integrantes Big 5

Este script gera:
- Relatórios que combinam dados SQL e NoSQL
- Análises de negócio integradas
- Dashboards executivos
- Métricas de performance
"""

import json
import os
import sys
from datetime import datetime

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


class RelatoriosCombinados:
    """Classe para relatórios que combinam SQL + NoSQL"""

    def __init__(self):
        """Inicializar conexões"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db = None

        print("🔄 Inicializando Relatórios Combinados...")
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

    def relatorio_clientes_comportamento(self):
        """Relatório de clientes com análise de comportamento"""
        print("\n📊 RELATÓRIO DE CLIENTES COM ANÁLISE DE COMPORTAMENTO")
        print("=" * 70)

        try:
            # 1. DADOS ESTRUTURADOS (MySQL)
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT c.id_cliente, c.nome, c.email, c.telefone,
                       COUNT(a.id_apolice) as total_apolices,
                       SUM(a.valor_premio) as valor_total_premios,
                       COUNT(s.id_sinistro) as total_sinistros
                FROM cliente c
                LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
                LEFT JOIN sinistro s ON a.id_apolice = s.id_apolice
                GROUP BY c.id_cliente
                ORDER BY valor_total_premios DESC
            """
            )

            clientes_sql = cursor.fetchall()

            # 2. DADOS NÃO ESTRUTURADOS (MongoDB)
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            print(f"📈 ANÁLISE DE {len(clientes_sql)} CLIENTES:")
            print("-" * 70)

            for cliente_sql in clientes_sql:
                # Buscar dados comportamentais
                cliente_docs = clientes_collection.find_one({"id_cliente": cliente_sql["id_cliente"]})

                print(f"\n👤 CLIENTE: {cliente_sql['nome']}")
                print(f"   📧 Email: {cliente_sql['email']}")
                print(f"   📞 Telefone: {cliente_sql['telefone']}")
                print(f"   💰 Valor Total Prêmios: R$ {cliente_sql['valor_total_premios'] or 0:,.2f}")
                print(f"   📋 Total Apólices: {cliente_sql['total_apolices']}")
                print(f"   🚨 Total Sinistros: {cliente_sql['total_sinistros']}")

                if cliente_docs:
                    print(f"   🎯 Score de Risco: {cliente_docs['dados_comportamentais']['score_risco']}")
                    print(f"   📱 Canal Preferido: {cliente_docs['preferencias_contato']['canal_preferido']}")
                    print(f"   ⏰ Horário Contato: {cliente_docs['preferencias_contato']['horario_contato']}")
                    print(f"   📊 Frequência Acesso: {cliente_docs['dados_comportamentais']['frequencia_acesso']}")
                    print(f"   💬 Total Interações: {len(cliente_docs['historico_interacoes'])}")

                    # Calcular satisfação média
                    if cliente_docs["historico_interacoes"]:
                        satisfacoes = [i["satisfacao"] for i in cliente_docs["historico_interacoes"]]
                        satisfacao_media = sum(satisfacoes) / len(satisfacoes)
                        print(f"   😊 Satisfação Média: {satisfacao_media:.1f}/5")
                else:
                    print("   ⚠️ Dados comportamentais não encontrados")

            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro no relatório: {e}")
            return False

    def relatorio_sinistros_detalhado(self):
        """Relatório detalhado de sinistros"""
        print("\n📊 RELATÓRIO DETALHADO DE SINISTROS")
        print("=" * 70)

        try:
            # 1. DADOS ESTRUTURADOS (MySQL)
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT s.*, a.valor_premio, a.status as status_apolice,
                       c.nome as nome_cliente, c.email, c.telefone,
                       seg.tipo_seguro, seg.valor_segurado
                FROM sinistro s
                JOIN apolice a ON s.id_apolice = a.id_apolice
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro seg ON a.id_seguro = seg.id_seguro
                ORDER BY s.data_ocorrencia DESC
            """
            )

            sinistros_sql = cursor.fetchall()

            # 2. DADOS NÃO ESTRUTURADOS (MongoDB)
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            print(f"📈 ANÁLISE DE {len(sinistros_sql)} SINISTROS:")
            print("-" * 70)

            for sinistro_sql in sinistros_sql:
                # Buscar dados detalhados
                sinistro_docs = sinistros_collection.find_one({"id_sinistro": sinistro_sql["id_sinistro"]})

                print(f"\n🚨 SINISTRO #{sinistro_sql['id_sinistro']}")
                print(f"   👤 Cliente: {sinistro_sql['nome_cliente']} ({sinistro_sql['email']})")
                print(f"   📞 Telefone: {sinistro_sql['telefone']}")
                print(f"   🏷️ Tipo Seguro: {sinistro_sql['tipo_seguro']}")
                print(f"   💰 Valor Segurado: R$ {sinistro_sql['valor_segurado']:,.2f}")
                print(f"   📅 Data Ocorrência: {sinistro_sql['data_ocorrencia']}")
                print(f"   💵 Valor Sinistro: R$ {sinistro_sql['valor_sinistro']:,.2f}")
                print(f"   📋 Status: {sinistro_sql['status']}")
                print(f"   📝 Descrição: {sinistro_sql['descricao'][:100]}...")

                if sinistro_docs:
                    print(f"   🔄 Status Processamento: {sinistro_docs['processamento']['status']}")
                    print(f"   📎 Total Anexos: {len(sinistro_docs['anexos'])}")
                    print(f"   👨‍💼 Perito: {sinistro_docs['relatorio_pericial']['perito']}")
                    print(f"   💰 Valor Estimado: R$ {sinistro_docs['relatorio_pericial']['valor_estimado']:,.2f}")

                    # Mostrar anexos
                    if sinistro_docs["anexos"]:
                        print("   📎 Anexos:")
                        for anexo in sinistro_docs["anexos"]:
                            print(f"     - {anexo['tipo']}: {anexo['nome']} ({anexo['tamanho_bytes']} bytes)")

                    # Mostrar etapas de processamento
                    if sinistro_docs["processamento"]["etapas"]:
                        print("   📋 Etapas de Processamento:")
                        for etapa in sinistro_docs["processamento"]["etapas"]:
                            print(
                                f"     - {etapa['etapa']}: {etapa['data'].strftime('%d/%m/%Y %H:%M')} ({etapa['responsavel']})"
                            )
                else:
                    print("   ⚠️ Dados detalhados não encontrados")

            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro no relatório: {e}")
            return False

    def dashboard_executivo_completo(self):
        """Dashboard executivo completo"""
        print("\n📊 DASHBOARD EXECUTIVO COMPLETO")
        print("=" * 70)

        try:
            # 1. MÉTRICAS ESTRUTURADAS (MySQL)
            print("📈 MÉTRICAS ESTRUTURADAS (MySQL):")
            cursor = self.mysql_conn.cursor(dictionary=True)

            # Total de clientes
            cursor.execute("SELECT COUNT(*) as total FROM cliente")
            total_clientes = cursor.fetchone()["total"]

            # Total de apólices
            cursor.execute("SELECT COUNT(*) as total FROM apolice")
            total_apolices = cursor.fetchone()["total"]

            # Total de sinistros
            cursor.execute("SELECT COUNT(*) as total FROM sinistro")
            total_sinistros = cursor.fetchone()["total"]

            # Receita total
            cursor.execute("SELECT SUM(valor_premio) as receita FROM apolice WHERE status = 'Ativa'")
            receita_total = cursor.fetchone()["receita"] or 0

            # Valor total de sinistros
            cursor.execute("SELECT SUM(valor_sinistro) as total_sinistros FROM sinistro")
            valor_total_sinistros = cursor.fetchone()["total_sinistros"] or 0

            print(f"   👥 Total Clientes: {total_clientes}")
            print(f"   📋 Total Apólices: {total_apolices}")
            print(f"   🚨 Total Sinistros: {total_sinistros}")
            print(f"   💰 Receita Total: R$ {receita_total:,.2f}")
            print(f"   💸 Valor Total Sinistros: R$ {valor_total_sinistros:,.2f}")

            # 2. MÉTRICAS NÃO ESTRUTURADAS (MongoDB)
            print("\n📄 MÉTRICAS NÃO ESTRUTURADAS (MongoDB):")

            # Análise de comportamento dos clientes
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            # Score médio de risco
            pipeline_score = [{"$group": {"_id": None, "score_medio": {"$avg": "$dados_comportamentais.score_risco"}}}]
            resultado_score = list(clientes_collection.aggregate(pipeline_score))
            if resultado_score:
                score_medio = resultado_score[0]["score_medio"]
                print(f"   🎯 Score Médio de Risco: {score_medio:.1f}")

            # Distribuição de preferências
            pipeline_pref = [
                {"$group": {"_id": "$preferencias_contato.canal_preferido", "total": {"$sum": 1}}},
                {"$sort": {"total": -1}},
            ]
            preferencias = list(clientes_collection.aggregate(pipeline_pref))
            print("   📱 Preferências de Contato:")
            for pref in preferencias:
                print(f"     - {pref['_id']}: {pref['total']} clientes")

            # Análise de sinistros
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            # Sinistros com anexos
            sinistros_com_anexos = sinistros_collection.count_documents({"anexos": {"$exists": True, "$ne": []}})
            total_sinistros_mongo = sinistros_collection.count_documents({})
            print(f"   📎 Sinistros com Anexos: {sinistros_com_anexos}/{total_sinistros_mongo}")

            # Status de processamento
            pipeline_status = [
                {"$group": {"_id": "$processamento.status", "total": {"$sum": 1}}},
                {"$sort": {"total": -1}},
            ]
            status_sinistros = list(sinistros_collection.aggregate(pipeline_status))
            print("   🔄 Status dos Sinistros:")
            for status in status_sinistros:
                print(f"     - {status['_id']}: {status['total']} sinistros")

            # Análise de atividade do sistema
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            # Operações por tipo
            pipeline_ops = [{"$group": {"_id": "$operacao", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
            operacoes = list(logs_collection.aggregate(pipeline_ops))
            print("   ⚙️ Operações do Sistema:")
            for op in operacoes:
                print(f"     - {op['_id']}: {op['total']} operações")

            # 3. MÉTRICAS COMBINADAS
            print("\n🔄 MÉTRICAS COMBINADAS:")

            # Taxa de sinistros
            if total_apolices > 0:
                taxa_sinistros = (total_sinistros / total_apolices) * 100
                print(f"   📊 Taxa de Sinistros: {taxa_sinistros:.2f}%")

            # Relação receita/sinistros
            if receita_total > 0:
                relacao_receita_sinistros = (valor_total_sinistros / receita_total) * 100
                print(f"   💰 Relação Sinistros/Receita: {relacao_receita_sinistros:.2f}%")

            # Eficiência de processamento
            if total_sinistros_mongo > 0:
                eficiencia_processamento = (sinistros_com_anexos / total_sinistros_mongo) * 100
                print(f"   📎 Eficiência de Processamento: {eficiencia_processamento:.2f}%")

            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro no dashboard: {e}")
            return False

    def gerar_relatorio_json(self):
        """Gerar relatório em formato JSON"""
        print("\n📄 GERANDO RELATÓRIO EM FORMATO JSON")

        try:
            relatorio = {
                "timestamp": datetime.now().isoformat(),
                "metricas_estruturadas": {},
                "metricas_nao_estruturadas": {},
                "metricas_combinadas": {},
            }

            # Métricas estruturadas
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT COUNT(*) as total FROM cliente")
            relatorio["metricas_estruturadas"]["total_clientes"] = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) as total FROM apolice")
            relatorio["metricas_estruturadas"]["total_apolices"] = cursor.fetchone()["total"]

            cursor.execute("SELECT COUNT(*) as total FROM sinistro")
            relatorio["metricas_estruturadas"]["total_sinistros"] = cursor.fetchone()["total"]

            cursor.execute("SELECT SUM(valor_premio) as receita FROM apolice WHERE status = 'Ativa'")
            relatorio["metricas_estruturadas"]["receita_total"] = float(cursor.fetchone()["receita"] or 0)

            # Métricas não estruturadas
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            pipeline_score = [{"$group": {"_id": None, "score_medio": {"$avg": "$dados_comportamentais.score_risco"}}}]
            resultado_score = list(clientes_collection.aggregate(pipeline_score))
            if resultado_score:
                relatorio["metricas_nao_estruturadas"]["score_medio_risco"] = resultado_score[0]["score_medio"]

            # Salvar relatório
            relatorio_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "json")
            os.makedirs(relatorio_path, exist_ok=True)

            relatorio_file = os.path.join(
                relatorio_path, f'relatorio_combinado_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            )
            with open(relatorio_file, "w", encoding="utf-8") as f:
                json.dump(relatorio, f, indent=2, ensure_ascii=False)

            print(f"✅ Relatório salvo em: {relatorio_file}")
            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro na geração do relatório: {e}")
            return False

    def fechar_conexoes(self):
        """Fechar todas as conexões"""
        if self.mysql_conn:
            self.mysql_conn.close()
            print("✅ Conexão MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            print("✅ Conexão MongoDB fechada")


def main():
    """Função principal para gerar relatórios combinados"""
    print("=" * 70)
    print("📊 RELATÓRIOS COMBINADOS SQL + NOSQL")
    print("Sistema de Seguros - Sprint 4")
    print("=" * 70)

    try:
        # Inicializar relatórios
        relatorios = RelatoriosCombinados()

        # Executar relatórios
        print("\n" + "=" * 50)
        print("📋 GERANDO RELATÓRIOS COMBINADOS")
        print("=" * 50)

        # Relatório de clientes com comportamento
        relatorios.relatorio_clientes_comportamento()

        # Relatório detalhado de sinistros
        relatorios.relatorio_sinistros_detalhado()

        # Dashboard executivo completo
        relatorios.dashboard_executivo_completo()

        # Gerar relatório JSON
        relatorios.gerar_relatorio_json()

        print("\n🎉 RELATÓRIOS COMBINADOS GERADOS COM SUCESSO!")
        print("✅ Análise completa SQL + NoSQL concluída")

    except Exception as e:
        print(f"\n❌ ERRO: {e}")

    finally:
        # Fechar conexões
        if "relatorios" in locals():
            relatorios.fechar_conexoes()


if __name__ == "__main__":
    main()
