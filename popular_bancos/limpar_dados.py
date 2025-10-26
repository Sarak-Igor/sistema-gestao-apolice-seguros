#!/usr/bin/env python3
"""
Script para Limpar Dados de Teste dos Bancos
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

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

from popular_bancos.config_popular import obter_config_mongodb, obter_config_mysql

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("limpar_dados.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class LimparDados:
    """Classe para limpar dados de teste dos bancos"""

    def __init__(self):
        """Inicializar conexões"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db_mongo = None

        # Configurações
        self.mysql_config = obter_config_mysql()
        self.mongodb_config = obter_config_mongodb()

        # Resultados da limpeza
        self.resultados = {
            "mysql": {"sucesso": False, "tabelas_limpas": 0, "erro": None},
            "mongodb": {"sucesso": False, "colecoes_limpas": 0, "erro": None},
        }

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

    def confirmar_limpeza(self):
        """Confirmar se o usuário realmente quer limpar os dados"""
        logger.warning("=" * 70)
        logger.warning("⚠️  ATENÇÃO: OPERAÇÃO IRREVERSÍVEL")
        logger.warning("=" * 70)
        logger.warning("Este script irá REMOVER TODOS os dados dos bancos:")
        logger.warning("- MySQL: Todas as tabelas serão truncadas")
        logger.warning("- MongoDB: Todas as coleções serão removidas")
        logger.warning("Esta operação NÃO PODE ser desfeita!")
        logger.warning("=" * 70)

        # Mostrar estatísticas atuais
        self.mostrar_estatisticas_atuais()

        resposta = input("\nDigite 'CONFIRMAR' para prosseguir com a limpeza: ").strip()

        if resposta == "CONFIRMAR":
            logger.info("Limpeza confirmada pelo usuário")
            return True
        else:
            logger.info("Limpeza cancelada pelo usuário")
            return False

    def mostrar_estatisticas_atuais(self):
        """Mostrar estatísticas dos dados atuais"""
        logger.info("\n=== DADOS ATUAIS ===")

        try:
            # Estatísticas MySQL
            cursor = self.mysql_conn.cursor(dictionary=True)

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

            logger.info("MySQL:")
            for tabela in tabelas:
                try:
                    cursor.execute(f"SELECT COUNT(*) as total FROM {tabela}")
                    result = cursor.fetchone()
                    logger.info(f"  {tabela}: {result['total']} registros")
                except Exception:
                    logger.info(f"  {tabela}: tabela não existe")

            cursor.close()

            # Estatísticas MongoDB
            logger.info("MongoDB:")
            colecoes = ["logs_completos", "clientes_docs", "sinistros_docs"]

            for colecao in colecoes:
                try:
                    total = self.db_mongo[colecao].count_documents({})
                    logger.info(f"  {colecao}: {total} documentos")
                except Exception:
                    logger.info(f"  {colecao}: coleção não existe")

        except Exception as e:
            logger.error(f"Erro ao obter estatísticas: {e}")

    def limpar_mysql(self):
        """Limpar todas as tabelas do MySQL"""
        logger.info("=" * 50)
        logger.info("LIMPANDO MYSQL")
        logger.info("=" * 50)

        try:
            cursor = self.mysql_conn.cursor()

            # Ordem correta para evitar problemas de foreign key
            # Primeiro as tabelas que referenciam outras
            tabelas_para_limpar = [
                "Historico_Apolice",
                "Log_Auditoria",
                "Pagamento",
                "sinistro",
                "beneficiario",
                "apolice",
                "seguro",
                "cliente",
                "Usuario",
            ]

            tabelas_limpas = 0

            for tabela in tabelas_para_limpar:
                try:
                    # Verificar se a tabela existe
                    cursor.execute(f"SHOW TABLES LIKE '{tabela}'")
                    if cursor.fetchone():
                        # Desabilitar verificação de foreign key temporariamente
                        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

                        # Truncar tabela
                        cursor.execute(f"TRUNCATE TABLE {tabela}")

                        # Reabilitar verificação de foreign key
                        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

                        # Resetar auto_increment
                        cursor.execute(f"ALTER TABLE {tabela} AUTO_INCREMENT = 1")

                        logger.info(f"✅ Tabela {tabela} limpa")
                        tabelas_limpas += 1
                    else:
                        logger.warning(f"⚠️ Tabela {tabela} não existe")

                except Exception as e:
                    logger.error(f"❌ Erro ao limpar tabela {tabela}: {e}")

            cursor.close()
            self.mysql_conn.commit()

            self.resultados["mysql"] = {"sucesso": True, "tabelas_limpas": tabelas_limpas, "erro": None}

            logger.info(f"✅ MySQL limpo: {tabelas_limpas} tabelas")

        except Exception as e:
            self.resultados["mysql"] = {"sucesso": False, "tabelas_limpas": 0, "erro": str(e)}
            logger.error(f"❌ Erro ao limpar MySQL: {e}")
            raise

    def limpar_mongodb(self):
        """Limpar todas as coleções do MongoDB"""
        logger.info("=" * 50)
        logger.info("LIMPANDO MONGODB")
        logger.info("=" * 50)

        try:
            colecoes_para_limpar = ["logs_completos", "clientes_docs", "sinistros_docs"]
            colecoes_limpas = 0

            for colecao in colecoes_para_limpar:
                try:
                    # Verificar se a coleção existe
                    if colecao in self.db_mongo.list_collection_names():
                        # Remover todos os documentos
                        result = self.db_mongo[colecao].delete_many({})
                        logger.info(f"✅ Coleção {colecao}: {result.deleted_count} documentos removidos")
                        colecoes_limpas += 1
                    else:
                        logger.warning(f"⚠️ Coleção {colecao} não existe")

                except Exception as e:
                    logger.error(f"❌ Erro ao limpar coleção {colecao}: {e}")

            self.resultados["mongodb"] = {"sucesso": True, "colecoes_limpas": colecoes_limpas, "erro": None}

            logger.info(f"✅ MongoDB limpo: {colecoes_limpas} coleções")

        except Exception as e:
            self.resultados["mongodb"] = {"sucesso": False, "colecoes_limpas": 0, "erro": str(e)}
            logger.error(f"❌ Erro ao limpar MongoDB: {e}")
            raise

    def remover_arquivos_gerados(self):
        """Remover arquivos gerados pelos scripts de população"""
        logger.info("Removendo arquivos gerados...")

        arquivos_para_remover = [
            "ids_gerados_sql.json",
            "relatorio_mongodb.json",
            "relatorio_validacao.json",
            "relatorio_populacao_completa.json",
            "popular_sql.log",
            "popular_mongodb.log",
            "popular_completo.log",
            "validar_dados.log",
            "limpar_dados.log",
        ]

        arquivos_removidos = 0

        for arquivo in arquivos_para_remover:
            try:
                if os.path.exists(arquivo):
                    os.remove(arquivo)
                    logger.info(f"✅ Arquivo removido: {arquivo}")
                    arquivos_removidos += 1
                else:
                    logger.debug(f"Arquivo não encontrado: {arquivo}")
            except Exception as e:
                logger.error(f"❌ Erro ao remover arquivo {arquivo}: {e}")

        logger.info(f"✅ {arquivos_removidos} arquivos removidos")

    def limpar_tudo(self):
        """Executar limpeza completa"""
        logger.info("=" * 70)
        logger.info("INICIANDO LIMPEZA COMPLETA DOS BANCOS")
        logger.info("=" * 70)

        try:
            # Confirmar operação
            if not self.confirmar_limpeza():
                logger.info("Limpeza cancelada pelo usuário")
                return False

            # Limpar MySQL
            self.limpar_mysql()

            # Limpar MongoDB
            self.limpar_mongodb()

            # Remover arquivos gerados
            self.remover_arquivos_gerados()

            # Gerar relatório
            self.gerar_relatorio()

            return True

        except Exception as e:
            logger.error(f"Erro durante a limpeza: {e}")
            return False

    def gerar_relatorio(self):
        """Gerar relatório da limpeza"""
        logger.info("=" * 70)
        logger.info("RELATÓRIO DE LIMPEZA")
        logger.info("=" * 70)

        # MySQL
        mysql_result = self.resultados["mysql"]
        if mysql_result["sucesso"]:
            logger.info(f"✅ MySQL: {mysql_result['tabelas_limpas']} tabelas limpas")
        else:
            logger.error(f"❌ MySQL: Erro - {mysql_result['erro']}")

        # MongoDB
        mongodb_result = self.resultados["mongodb"]
        if mongodb_result["sucesso"]:
            logger.info(f"✅ MongoDB: {mongodb_result['colecoes_limpas']} coleções limpas")
        else:
            logger.error(f"❌ MongoDB: Erro - {mongodb_result['erro']}")

        # Status geral
        sucesso_total = mysql_result["sucesso"] and mongodb_result["sucesso"]

        if sucesso_total:
            logger.info("\n🎉 LIMPEZA CONCLUÍDA COM SUCESSO!")
            logger.info("Os bancos estão limpos e prontos para nova população.")
        else:
            logger.error("\n❌ LIMPEZA CONCLUÍDA COM ERROS!")
            logger.error("Verifique os logs para detalhes dos problemas.")

        # Salvar relatório
        relatorio = {
            "data_limpeza": datetime.now().isoformat(),
            "resultados": self.resultados,
            "sucesso_total": sucesso_total,
        }

        import json

        with open("relatorio_limpeza.json", "w") as f:
            json.dump(relatorio, f, indent=2, default=str)

        logger.info("Relatório salvo em: relatorio_limpeza.json")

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
        limpeza = LimparDados()
        sucesso = limpeza.limpar_tudo()
        limpeza.fechar_conexoes()

        if sucesso:
            logger.info("\n✅ Limpeza concluída com sucesso!")
            sys.exit(0)
        else:
            logger.error("\n❌ Limpeza concluída com erros!")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\n⚠️ Limpeza interrompida pelo usuário")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
