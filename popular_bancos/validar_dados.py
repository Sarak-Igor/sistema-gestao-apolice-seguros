#!/usr/bin/env python3
"""
Script para Validar Consistência entre MySQL e MongoDB
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import json
import logging
import os
import sys
from datetime import datetime

import mysql.connector
from mysql.connector import Error as MySQLError
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Adicionar diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.config_popular import obter_config_mongodb, obter_config_mysql, obter_config_validacao

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("validar_dados.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class ValidarDados:
    """Classe para validar consistência entre MySQL e MongoDB"""

    def __init__(self):
        """Inicializar conexões e configurações"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db_mongo = None

        # Configurações
        self.mysql_config = obter_config_mysql()
        self.mongodb_config = obter_config_mongodb()
        self.validacao_config = obter_config_validacao()

        # Resultados da validação
        self.resultados = {"sucesso": True, "erros": [], "avisos": [], "estatisticas": {}}

        self.conectar()

    def conectar(self):
        """Conectar aos bancos"""
        # Conectar MySQL
        try:
            self.mysql_conn = mysql.connector.connect(**self.mysql_config)
            logger.info("Conexão MySQL estabelecida")
        except MySQLError as e:
            logger.error(f"Erro ao conectar MySQL: {e}")
            raise

        # Conectar MongoDB
        try:
            if self.mongodb_config["username"] and self.mongodb_config["password"]:
                connection_string = f"mongodb://{self.mongodb_config['username']}:{self.mongodb_config['password']}@{self.mongodb_config['host']}:{self.mongodb_config['port']}/{self.mongodb_config['auth_source']}"
            else:
                connection_string = f"mongodb://{self.mongodb_config['host']}:{self.mongodb_config['port']}"

            self.mongo_client = MongoClient(connection_string)
            self.db_mongo = self.mongo_client[self.mongodb_config["database"]]

            # Testar conexão
            self.mongo_client.admin.command("ping")
            logger.info("Conexão MongoDB estabelecida")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Erro ao conectar MongoDB: {e}")
            raise

    def executar_query_mysql(self, query: str, params: tuple = None):
        """Executar query no MySQL"""
        try:
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute(query, params)
            result = cursor.fetchall()
            cursor.close()
            return result
        except MySQLError as e:
            logger.error(f"Erro ao executar query MySQL: {e}")
            raise

    def executar_query_mongodb(self, collection: str, query: dict = None):
        """Executar query no MongoDB"""
        try:
            return list(self.db_mongo[collection].find(query or {}))
        except Exception as e:
            logger.error(f"Erro ao executar query MongoDB: {e}")
            raise

    def validar_foreign_keys(self):
        """Validar integridade das foreign keys"""
        logger.info("Validando foreign keys...")

        erros = []

        try:
            # Verificar apólices com clientes válidos
            query = """
                SELECT a.id_apolice, a.id_cliente, c.id_cliente as cliente_existe
                FROM apolice a
                LEFT JOIN cliente c ON a.id_cliente = c.id_cliente
                WHERE c.id_cliente IS NULL
            """
            apolices_invalidas = self.executar_query_mysql(query)

            if apolices_invalidas:
                erros.append(f"Apólices com clientes inválidos: {len(apolices_invalidas)}")

            # Verificar apólices com seguros válidos
            query = """
                SELECT a.id_apolice, a.id_seguro, s.id_seguro as seguro_existe
                FROM apolice a
                LEFT JOIN seguro s ON a.id_seguro = s.id_seguro
                WHERE s.id_seguro IS NULL
            """
            apolices_invalidas = self.executar_query_mysql(query)

            if apolices_invalidas:
                erros.append(f"Apólices com seguros inválidos: {len(apolices_invalidas)}")

            # Verificar sinistros com apólices válidas
            query = """
                SELECT si.id_sinistro, si.id_apolice, a.id_apolice as apolice_existe
                FROM sinistro si
                LEFT JOIN apolice a ON si.id_apolice = a.id_apolice
                WHERE a.id_apolice IS NULL
            """
            sinistros_invalidos = self.executar_query_mysql(query)

            if sinistros_invalidos:
                erros.append(f"Sinistros com apólices inválidas: {len(sinistros_invalidos)}")

            # Verificar beneficiários com apólices válidas
            query = """
                SELECT b.id_beneficiario, b.id_apolice, a.id_apolice as apolice_existe
                FROM beneficiario b
                LEFT JOIN apolice a ON b.id_apolice = a.id_apolice
                WHERE a.id_apolice IS NULL
            """
            beneficiarios_invalidos = self.executar_query_mysql(query)

            if beneficiarios_invalidos:
                erros.append(f"Beneficiários com apólices inválidas: {len(beneficiarios_invalidos)}")

            if erros:
                self.resultados["erros"].extend(erros)
                self.resultados["sucesso"] = False
            else:
                logger.info("✅ Foreign keys: OK")

        except Exception as e:
            erro = f"Erro ao validar foreign keys: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def validar_cpfs(self):
        """Validar CPFs únicos e formato"""
        logger.info("Validando CPFs...")

        try:
            # Verificar CPFs duplicados em clientes
            query = """
                SELECT cpf, COUNT(*) as total
                FROM cliente
                GROUP BY cpf
                HAVING COUNT(*) > 1
            """
            cpfs_duplicados = self.executar_query_mysql(query)

            if cpfs_duplicados:
                self.resultados["erros"].append(f"CPFs duplicados em clientes: {len(cpfs_duplicados)}")
                self.resultados["sucesso"] = False

            # Verificar CPFs duplicados em beneficiários
            query = """
                SELECT cpf, COUNT(*) as total
                FROM beneficiario
                GROUP BY cpf
                HAVING COUNT(*) > 1
            """
            cpfs_duplicados = self.executar_query_mysql(query)

            if cpfs_duplicados:
                self.resultados["erros"].append(f"CPFs duplicados em beneficiários: {len(cpfs_duplicados)}")
                self.resultados["sucesso"] = False

            # Verificar formato dos CPFs (básico)
            query = """
                SELECT id_cliente, cpf
                FROM cliente
                WHERE cpf NOT REGEXP '^[0-9]{3}\\.[0-9]{3}\\.[0-9]{3}-[0-9]{2}$'
            """
            cpfs_invalidos = self.executar_query_mysql(query)

            if cpfs_invalidos:
                self.resultados["erros"].append(f"CPFs com formato inválido: {len(cpfs_invalidos)}")
                self.resultados["sucesso"] = False

            if not self.resultados["erros"]:
                logger.info("✅ CPFs: OK")

        except Exception as e:
            erro = f"Erro ao validar CPFs: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def validar_percentuais_beneficiarios(self):
        """Validar soma dos percentuais de beneficiários"""
        logger.info("Validando percentuais de beneficiários...")

        try:
            query = """
                SELECT id_apolice, SUM(percentual) as total_percentual
                FROM beneficiario
                GROUP BY id_apolice
                HAVING SUM(percentual) != 100.00
            """
            percentuais_invalidos = self.executar_query_mysql(query)

            if percentuais_invalidos:
                for apolice in percentuais_invalidos:
                    erro = f"Apólice {apolice['id_apolice']}: soma dos percentuais = {apolice['total_percentual']}% (deve ser 100%)"
                    self.resultados["erros"].append(erro)
                self.resultados["sucesso"] = False
            else:
                logger.info("✅ Percentuais de beneficiários: OK")

        except Exception as e:
            erro = f"Erro ao validar percentuais: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def validar_regras_negocio(self):
        """Validar regras de negócio"""
        logger.info("Validando regras de negócio...")

        try:
            # Sinistros apenas em apólices ativas
            query = """
                SELECT si.id_sinistro, si.id_apolice, a.status
                FROM sinistro si
                JOIN apolice a ON si.id_apolice = a.id_apolice
                WHERE a.status != 'Ativa'
            """
            sinistros_invalidos = self.executar_query_mysql(query)

            if sinistros_invalidos:
                self.resultados["erros"].append(f"Sinistros em apólices não ativas: {len(sinistros_invalidos)}")
                self.resultados["sucesso"] = False

            # Datas coerentes (emissão < ocorrência)
            query = """
                SELECT si.id_sinistro, a.data_emissao, si.data_ocorrencia
                FROM sinistro si
                JOIN apolice a ON si.id_apolice = a.id_apolice
                WHERE si.data_ocorrencia < a.data_emissao
            """
            datas_invalidas = self.executar_query_mysql(query)

            if datas_invalidas:
                self.resultados["erros"].append(
                    f"Sinistros com data de ocorrência anterior à emissão: {len(datas_invalidas)}"
                )
                self.resultados["sucesso"] = False

            # Valores de prêmio positivos
            query = """
                SELECT id_apolice, valor_premio
                FROM apolice
                WHERE valor_premio <= 0
            """
            premios_invalidos = self.executar_query_mysql(query)

            if premios_invalidos:
                self.resultados["erros"].append(f"Apólices com prêmio inválido: {len(premios_invalidos)}")
                self.resultados["sucesso"] = False

            if not any([sinistros_invalidos, datas_invalidas, premios_invalidos]):
                logger.info("✅ Regras de negócio: OK")

        except Exception as e:
            erro = f"Erro ao validar regras de negócio: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def validar_sincronizacao_ids(self):
        """Validar sincronização de IDs entre MySQL e MongoDB"""
        logger.info("Validando sincronização de IDs...")

        try:
            # Carregar IDs do SQL
            with open("ids_gerados_sql.json") as f:
                ids_sql = json.load(f)

            # Verificar clientes no MongoDB
            clientes_mongo = self.executar_query_mongodb("clientes_docs")
            clientes_ids_mongo = [doc["cliente_id"] for doc in clientes_mongo]
            clientes_ids_sql = ids_sql["clientes"]

            clientes_ausentes = set(clientes_ids_sql) - set(clientes_ids_mongo)
            if clientes_ausentes:
                self.resultados["avisos"].append(f"Clientes no SQL sem documentos no MongoDB: {len(clientes_ausentes)}")

            # Verificar sinistros no MongoDB
            sinistros_mongo = self.executar_query_mongodb("sinistros_docs")
            sinistros_ids_mongo = [doc["sinistro_id"] for doc in sinistros_mongo]
            sinistros_ids_sql = [s["id"] for s in ids_sql["sinistros"] if isinstance(s, dict)]

            sinistros_ausentes = set(sinistros_ids_sql) - set(sinistros_ids_mongo)
            if sinistros_ausentes:
                self.resultados["avisos"].append(
                    f"Sinistros no SQL sem documentos no MongoDB: {len(sinistros_ausentes)}"
                )

            # Verificar logs
            logs_mongo = self.executar_query_mongodb("logs_completos")
            logs_count_mongo = len(logs_mongo)
            logs_count_sql = ids_sql.get("logs_auditoria", 0)

            if abs(logs_count_mongo - logs_count_sql) > 10:  # Tolerância de 10
                self.resultados["avisos"].append(
                    f"Diferença significativa no número de logs: SQL={logs_count_sql}, MongoDB={logs_count_mongo}"
                )

            logger.info("✅ Sincronização de IDs: OK")

        except FileNotFoundError:
            erro = "Arquivo 'ids_gerados_sql.json' não encontrado"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)
        except Exception as e:
            erro = f"Erro ao validar sincronização: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def gerar_estatisticas(self):
        """Gerar estatísticas dos dados"""
        logger.info("Gerando estatísticas...")

        try:
            # Estatísticas MySQL
            stats_mysql = {}

            # Contar registros por tabela
            tabelas = [
                "cliente",
                "seguro",
                "apolice",
                "sinistro",
                "beneficiario",
                "Usuario",
                "Pagamento",
                "Log_Auditoria",
                "Historico_Apolice",
            ]

            for tabela in tabelas:
                query = f"SELECT COUNT(*) as total FROM {tabela}"
                result = self.executar_query_mysql(query)
                stats_mysql[tabela] = result[0]["total"]

            # Estatísticas MongoDB
            stats_mongodb = {}
            colecoes = ["logs_completos", "clientes_docs", "sinistros_docs"]

            for colecao in colecoes:
                stats_mongodb[colecao] = self.db_mongo[colecao].count_documents({})

            # Estatísticas de apólices por status
            query = """
                SELECT status, COUNT(*) as total
                FROM apolice
                GROUP BY status
            """
            apolices_por_status = self.executar_query_mysql(query)

            # Estatísticas de sinistros por status
            query = """
                SELECT status, COUNT(*) as total
                FROM sinistro
                GROUP BY status
            """
            sinistros_por_status = self.executar_query_mysql(query)

            # Estatísticas de pagamentos por status
            query = """
                SELECT status_pagamento, COUNT(*) as total
                FROM Pagamento
                GROUP BY status_pagamento
            """
            pagamentos_por_status = self.executar_query_mysql(query)

            self.resultados["estatisticas"] = {
                "mysql": stats_mysql,
                "mongodb": stats_mongodb,
                "apolices_por_status": apolices_por_status,
                "sinistros_por_status": sinistros_por_status,
                "pagamentos_por_status": pagamentos_por_status,
            }

            logger.info("✅ Estatísticas geradas")

        except Exception as e:
            erro = f"Erro ao gerar estatísticas: {e}"
            self.resultados["erros"].append(erro)
            self.resultados["sucesso"] = False
            logger.error(erro)

    def validar_tudo(self):
        """Executar todas as validações"""
        logger.info("=" * 70)
        logger.info("INICIANDO VALIDAÇÃO DE CONSISTÊNCIA")
        logger.info("=" * 70)

        try:
            # Executar validações conforme configuração
            if self.validacao_config["verificar_fk"]:
                self.validar_foreign_keys()

            if self.validacao_config["verificar_cpfs"]:
                self.validar_cpfs()

            if self.validacao_config["verificar_percentuais_beneficiarios"]:
                self.validar_percentuais_beneficiarios()

            if self.validacao_config["verificar_regras_negocio"]:
                self.validar_regras_negocio()

            if self.validacao_config["verificar_sincronizacao_ids"]:
                self.validar_sincronizacao_ids()

            # Gerar estatísticas
            self.gerar_estatisticas()

            # Gerar relatório
            self.gerar_relatorio()

            return self.resultados

        except Exception as e:
            logger.error(f"Erro durante a validação: {e}")
            self.resultados["sucesso"] = False
            self.resultados["erros"].append(str(e))
            return self.resultados

    def gerar_relatorio(self):
        """Gerar relatório de validação"""
        logger.info("=" * 70)
        logger.info("RELATÓRIO DE VALIDAÇÃO")
        logger.info("=" * 70)

        if self.resultados["sucesso"]:
            logger.info("✅ VALIDAÇÃO: SUCESSO")
        else:
            logger.error("❌ VALIDAÇÃO: FALHA")

        if self.resultados["erros"]:
            logger.error("\n=== ERROS ENCONTRADOS ===")
            for i, erro in enumerate(self.resultados["erros"], 1):
                logger.error(f"{i}. {erro}")

        if self.resultados["avisos"]:
            logger.warning("\n=== AVISOS ===")
            for i, aviso in enumerate(self.resultados["avisos"], 1):
                logger.warning(f"{i}. {aviso}")

        # Estatísticas
        if self.resultados["estatisticas"]:
            logger.info("\n=== ESTATÍSTICAS MYSQL ===")
            for tabela, total in self.resultados["estatisticas"]["mysql"].items():
                logger.info(f"{tabela}: {total}")

            logger.info("\n=== ESTATÍSTICAS MONGODB ===")
            for colecao, total in self.resultados["estatisticas"]["mongodb"].items():
                logger.info(f"{colecao}: {total}")

        # Salvar relatório em arquivo
        relatorio = {"data_validacao": datetime.now().isoformat(), "resultado": self.resultados}

        with open("relatorio_validacao.json", "w") as f:
            json.dump(relatorio, f, indent=2, default=str)

        logger.info("\nRelatório salvo em: relatorio_validacao.json")

    def fechar_conexoes(self):
        """Fechar conexões com os bancos"""
        if self.mysql_conn and self.mysql_conn.is_connected():
            self.mysql_conn.close()
            logger.info("Conexão MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            logger.info("Conexão MongoDB fechada")


def main():
    """Função principal"""
    try:
        validador = ValidarDados()
        resultado = validador.validar_tudo()
        validador.fechar_conexoes()

        if resultado["sucesso"]:
            logger.info("\n✅ Validação concluída com sucesso!")
            sys.exit(0)
        else:
            logger.error("\n❌ Validação concluída com erros!")
            sys.exit(1)

    except Exception as e:
        logger.error(f"\n❌ Erro na validação: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
