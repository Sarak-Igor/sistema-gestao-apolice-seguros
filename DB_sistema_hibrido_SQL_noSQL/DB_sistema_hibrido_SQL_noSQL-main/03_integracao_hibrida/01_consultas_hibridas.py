#!/usr/bin/env python3
"""
SISTEMA HIBRIDO DE SEGUROS - SPRINT 4
Consultas Híbridas SQL + NoSQL
"""

from datetime import datetime, timedelta

import mysql.connector
import pymongo


class ConsultasHibridas:
    """Classe para consultas híbridas MySQL + MongoDB"""

    def __init__(self):
        """Inicializar conexões"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db_mongo = None

        # Configurações MySQL
        self.mysql_config = {
            "host": "localhost",
            "user": "root",
            "password": "123456",  # Ajustar conforme necessário
            "database": "somposeguros",
        }

        # Conectar bancos
        self.conectar_bancos()

    def conectar_bancos(self):
        """Conectar aos bancos MySQL e MongoDB"""
        # Conectar MySQL
        try:
            self.mysql_conn = mysql.connector.connect(**self.mysql_config)
            print("Conexao MySQL estabelecida")
        except Exception as e:
            print(f"Erro na conexao MySQL: {e}")
            print("Continuando apenas com MongoDB...")

        # Conectar MongoDB
        try:
            self.mongo_client = pymongo.MongoClient("localhost", 27017)
            self.db_mongo = self.mongo_client["somposeguros_mongo"]
            print("Conexao MongoDB estabelecida")
        except Exception as e:
            print(f"Erro na conexao MongoDB: {e}")

    def perfil_completo_cliente(self, cliente_id):
        """Perfil completo do cliente combinando SQL + NoSQL"""
        print(f"\n=== PERFIL COMPLETO DO CLIENTE {cliente_id} ===")

        perfil = {
            "cliente_id": cliente_id,
            "dados_estruturados": {},
            "dados_nao_estruturados": {},
            "historico_interacoes": [],
        }

        # Dados estruturados do MySQL (se disponível)
        if self.mysql_conn:
            try:
                cursor = self.mysql_conn.cursor(dictionary=True)
                cursor.execute(
                    """
                    SELECT c.*, COUNT(a.id) as total_apolices,
                           COUNT(s.id) as total_sinistros
                    FROM cliente c
                    LEFT JOIN apolice a ON c.id = a.id_cliente
                    LEFT JOIN sinistro s ON c.id = s.id_cliente
                    WHERE c.id = %s
                    GROUP BY c.id
                """,
                    (cliente_id,),
                )

                resultado = cursor.fetchone()
                if resultado:
                    perfil["dados_estruturados"] = resultado
                    print(f"Dados estruturados: {resultado['nome']} - {resultado['email']}")
                cursor.close()
            except Exception as e:
                print(f"Erro ao consultar MySQL: {e}")

        # Dados não estruturados do MongoDB
        try:
            # Documentos do cliente
            docs_cliente = list(self.db_mongo.clientes_docs.find({"cliente_id": cliente_id}))
            perfil["dados_nao_estruturados"]["documentos"] = docs_cliente
            print(f"Documentos encontrados: {len(docs_cliente)}")

            # Histórico de interações
            for doc in docs_cliente:
                if "historico_interacoes" in doc:
                    perfil["historico_interacoes"].extend(doc["historico_interacoes"])

            print(f"Interacoes registradas: {len(perfil['historico_interacoes'])}")

        except Exception as e:
            print(f"Erro ao consultar MongoDB: {e}")

        return perfil

    def analise_detalhada_sinistro(self, sinistro_id):
        """Análise detalhada de sinistro combinando dados"""
        print(f"\n=== ANALISE DETALHADA DO SINISTRO {sinistro_id} ===")

        analise = {
            "sinistro_id": sinistro_id,
            "dados_estruturados": {},
            "anexos_documentos": [],
            "relatorios_periciais": [],
        }

        # Dados estruturados do MySQL (se disponível)
        if self.mysql_conn:
            try:
                cursor = self.mysql_conn.cursor(dictionary=True)
                cursor.execute(
                    """
                    SELECT s.*, c.nome as cliente_nome, seg.tipo as tipo_seguro
                    FROM sinistro s
                    JOIN cliente c ON s.id_cliente = c.id
                    JOIN apolice a ON s.id_apolice = a.id
                    JOIN seguro seg ON a.id_seguro = seg.id
                    WHERE s.id = %s
                """,
                    (sinistro_id,),
                )

                resultado = cursor.fetchone()
                if resultado:
                    analise["dados_estruturados"] = resultado
                    print(f"Dados estruturados: {resultado['cliente_nome']} - {resultado['tipo_seguro']}")
                cursor.close()
            except Exception as e:
                print(f"Erro ao consultar MySQL: {e}")

        # Anexos e documentos do MongoDB
        try:
            anexos = list(self.db_mongo.sinistros_docs.find({"sinistro_id": sinistro_id}))
            analise["anexos_documentos"] = anexos

            print(f"Anexos encontrados: {len(anexos)}")
            for anexo in anexos:
                print(f"- {anexo['tipo_anexo']}: {anexo['nome_arquivo']}")
                if "relatorio_pericial" in anexo:
                    analise["relatorios_periciais"].append(anexo["relatorio_pericial"])

        except Exception as e:
            print(f"Erro ao consultar MongoDB: {e}")

        return analise

    def relatorio_auditoria_completo(self, usuario_id=None, dias=30):
        """Relatório completo de auditoria"""
        print("\n=== RELATORIO DE AUDITORIA COMPLETO ===")

        relatorio = {"periodo_dias": dias, "usuario_filtro": usuario_id, "logs_sistema": [], "estatisticas": {}}

        # Logs do MongoDB
        try:
            filtro = {}
            if usuario_id:
                filtro["usuario_id"] = usuario_id

            data_inicio = datetime.now() - timedelta(days=dias)
            filtro["data_evento"] = {"$gte": data_inicio}

            logs = list(self.db_mongo.logs_completos.find(filtro).sort("data_evento", -1))
            relatorio["logs_sistema"] = logs

            print(f"Logs encontrados: {len(logs)}")

            # Estatísticas
            tipos_evento = {}
            for log in logs:
                tipo = log.get("tipo_evento", "DESCONHECIDO")
                tipos_evento[tipo] = tipos_evento.get(tipo, 0) + 1

            relatorio["estatisticas"]["tipos_evento"] = tipos_evento
            relatorio["estatisticas"]["total_logs"] = len(logs)

            print("Distribuicao por tipo de evento:")
            for tipo, count in tipos_evento.items():
                print(f"- {tipo}: {count}")

        except Exception as e:
            print(f"Erro ao consultar logs: {e}")

        return relatorio

    def dashboard_executivo(self):
        """Dashboard executivo com métricas combinadas"""
        print("\n=== DASHBOARD EXECUTIVO ===")

        dashboard = {"timestamp": datetime.now().isoformat(), "metricas_gerais": {}, "alertas": [], "tendencias": {}}

        # Métricas do MongoDB
        try:
            # Total de documentos
            total_logs = self.db_mongo.logs_completos.count_documents({})
            total_clientes_docs = self.db_mongo.clientes_docs.count_documents({})
            total_sinistros_docs = self.db_mongo.sinistros_docs.count_documents({})

            dashboard["metricas_gerais"]["total_logs"] = total_logs
            dashboard["metricas_gerais"]["total_documentos_clientes"] = total_clientes_docs
            dashboard["metricas_gerais"]["total_documentos_sinistros"] = total_sinistros_docs

            print("Metricas gerais:")
            print(f"- Total de logs: {total_logs}")
            print(f"- Documentos de clientes: {total_clientes_docs}")
            print(f"- Documentos de sinistros: {total_sinistros_docs}")

            # Análise de atividade recente
            logs_recentes = list(
                self.db_mongo.logs_completos.find({"data_evento": {"$gte": datetime.now() - timedelta(days=7)}})
            )

            dashboard["tendencias"]["atividade_7_dias"] = len(logs_recentes)
            print(f"- Atividade ultimos 7 dias: {len(logs_recentes)} eventos")

        except Exception as e:
            print(f"Erro ao gerar dashboard: {e}")

        return dashboard

    def fechar_conexoes(self):
        """Fechar conexões"""
        if self.mysql_conn:
            self.mysql_conn.close()
            print("Conexao MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            print("Conexao MongoDB fechada")


def main():
    """Função principal"""
    print("=" * 70)
    print("CONSULTAS HIBRIDAS SQL + NOSQL")
    print("Sistema Hibrido de Seguros")
    print("=" * 70)

    try:
        # Inicializar consultas híbridas
        hibridas = ConsultasHibridas()

        # Executar consultas híbridas
        print("\n1. PERFIL COMPLETO DO CLIENTE...")
        perfil = hibridas.perfil_completo_cliente(1)

        print("\n2. ANALISE DETALHADA DE SINISTRO...")
        analise = hibridas.analise_detalhada_sinistro(1)

        print("\n3. RELATORIO DE AUDITORIA COMPLETO...")
        relatorio = hibridas.relatorio_auditoria_completo()

        print("\n4. DASHBOARD EXECUTIVO...")
        dashboard = hibridas.dashboard_executivo()

        print("\n" + "=" * 70)
        print("CONSULTAS HIBRIDAS CONCLUIDAS COM SUCESSO!")
        print("=" * 70)
        print("Integracao SQL + NoSQL funcionando!")
        print("Dados combinados de ambas as fontes!")
        print("=" * 70)

    except Exception as e:
        print(f"\nERRO: {e}")

    finally:
        if "hibridas" in locals():
            hibridas.fechar_conexoes()


if __name__ == "__main__":
    main()
