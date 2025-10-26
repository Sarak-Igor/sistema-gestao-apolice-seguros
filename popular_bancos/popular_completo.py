#!/usr/bin/env python3
"""
Script Orquestrador para Popular Ambos os Bancos
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import logging
import os
import sys
import time
from datetime import datetime

# Adicionar diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.popular_mongodb import PopularMongoDB
from popular_bancos.popular_sql import PopularMySQL

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("popular_completo.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class PopularCompleto:
    """Classe orquestradora para popular ambos os bancos"""

    def __init__(self):
        """Inicializar orquestrador"""
        self.tempo_inicio = None
        self.tempo_fim = None
        self.resultados = {
            "mysql": {"sucesso": False, "tempo": 0, "erro": None},
            "mongodb": {"sucesso": False, "tempo": 0, "erro": None},
        }

    def verificar_conexoes(self):
        """Verificar conexões com ambos os bancos"""
        logger.info("Verificando conexões com os bancos...")

        # Verificar MySQL
        try:
            mysql = PopularMySQL()
            mysql.fechar_conexao()
            logger.info("Conexão MySQL: OK")
        except Exception as e:
            logger.error(f"Conexão MySQL: FALHA - {e}")
            return False

        # Verificar MongoDB
        try:
            mongodb = PopularMongoDB()
            mongodb.fechar_conexao()
            logger.info("Conexão MongoDB: OK")
        except Exception as e:
            logger.error(f"Conexão MongoDB: FALHA - {e}")
            return False

        return True

    def confirmar_limpeza(self):
        """Confirmar se deve limpar dados existentes"""
        logger.info("=" * 70)
        logger.info("⚠️  ATENÇÃO: Este script irá popular os bancos com dados fictícios")
        logger.info("=" * 70)

        resposta = input("Deseja limpar dados existentes antes de popular? (s/N): ").strip().lower()

        if resposta in ["s", "sim", "y", "yes"]:
            logger.info("Dados existentes serão limpos antes da população")
            return True
        else:
            logger.info("Dados existentes serão mantidos (pode haver duplicatas)")
            return False

    def popular_mysql(self):
        """Popular MySQL"""
        logger.info("=" * 50)
        logger.info("INICIANDO POPULAÇÃO DO MYSQL")
        logger.info("=" * 50)

        tempo_inicio = time.time()

        try:
            mysql = PopularMySQL()
            mysql.popular_todas_tabelas()
            mysql.fechar_conexao()

            tempo_fim = time.time()
            self.resultados["mysql"] = {"sucesso": True, "tempo": tempo_fim - tempo_inicio, "erro": None}

            logger.info(f"✅ MySQL populado com sucesso em {tempo_fim - tempo_inicio:.2f} segundos")

        except Exception as e:
            tempo_fim = time.time()
            self.resultados["mysql"] = {"sucesso": False, "tempo": tempo_fim - tempo_inicio, "erro": str(e)}

            logger.error(f"❌ Erro ao popular MySQL: {e}")
            raise

    def popular_mongodb(self):
        """Popular MongoDB"""
        logger.info("=" * 50)
        logger.info("INICIANDO POPULAÇÃO DO MONGODB")
        logger.info("=" * 50)

        tempo_inicio = time.time()

        try:
            mongodb = PopularMongoDB()
            mongodb.popular_todas_colecoes()
            mongodb.fechar_conexao()

            tempo_fim = time.time()
            self.resultados["mongodb"] = {"sucesso": True, "tempo": tempo_fim - tempo_inicio, "erro": None}

            logger.info(f"✅ MongoDB populado com sucesso em {tempo_fim - tempo_inicio:.2f} segundos")

        except Exception as e:
            tempo_fim = time.time()
            self.resultados["mongodb"] = {"sucesso": False, "tempo": tempo_fim - tempo_inicio, "erro": str(e)}

            logger.error(f"❌ Erro ao popular MongoDB: {e}")
            raise

    def validar_consistencia(self):
        """Validar consistência entre os bancos"""
        logger.info("=" * 50)
        logger.info("VALIDANDO CONSISTÊNCIA ENTRE BANCOS")
        logger.info("=" * 50)

        try:
            # Importar validador
            from popular_bancos.validar_dados import ValidarDados

            validador = ValidarDados()
            resultado = validador.validar_tudo()
            validador.fechar_conexoes()

            if resultado["sucesso"]:
                logger.info("✅ Validação de consistência: OK")
            else:
                logger.warning(f"⚠️ Validação de consistência: {resultado['erros']}")

            return resultado

        except Exception as e:
            logger.error(f"❌ Erro na validação: {e}")
            return {"sucesso": False, "erro": str(e)}

    def gerar_relatorio_final(self):
        """Gerar relatório final da operação"""
        logger.info("=" * 70)
        logger.info("RELATÓRIO FINAL DE POPULAÇÃO")
        logger.info("=" * 70)

        tempo_total = self.tempo_fim - self.tempo_inicio

        logger.info(f"Tempo total de execução: {tempo_total:.2f} segundos")
        logger.info(f"Data/Hora de início: {datetime.fromtimestamp(self.tempo_inicio).strftime('%d/%m/%Y %H:%M:%S')}")
        logger.info(f"Data/Hora de fim: {datetime.fromtimestamp(self.tempo_fim).strftime('%d/%m/%Y %H:%M:%S')}")

        logger.info("\n=== RESULTADOS POR BANCO ===")

        # MySQL
        mysql_result = self.resultados["mysql"]
        status_mysql = "✅ SUCESSO" if mysql_result["sucesso"] else "❌ FALHA"
        logger.info(f"MySQL: {status_mysql} - {mysql_result['tempo']:.2f}s")
        if mysql_result["erro"]:
            logger.info(f"  Erro: {mysql_result['erro']}")

        # MongoDB
        mongodb_result = self.resultados["mongodb"]
        status_mongodb = "✅ SUCESSO" if mongodb_result["sucesso"] else "❌ FALHA"
        logger.info(f"MongoDB: {status_mongodb} - {mongodb_result['tempo']:.2f}s")
        if mongodb_result["erro"]:
            logger.info(f"  Erro: {mongodb_result['erro']}")

        # Salvar relatório em arquivo
        relatorio = {
            "data_execucao": datetime.now().isoformat(),
            "tempo_total_segundos": tempo_total,
            "resultados": self.resultados,
            "arquivos_gerados": [
                "ids_gerados_sql.json",
                "relatorio_mongodb.json",
                "popular_sql.log",
                "popular_mongodb.log",
                "popular_completo.log",
            ],
        }

        import json

        with open("relatorio_populacao_completa.json", "w") as f:
            json.dump(relatorio, f, indent=2, default=str)

        logger.info("\nRelatório salvo em: relatorio_populacao_completa.json")

        # Status final
        sucesso_total = mysql_result["sucesso"] and mongodb_result["sucesso"]

        if sucesso_total:
            logger.info("\n🎉 POPULAÇÃO CONCLUÍDA COM SUCESSO!")
            logger.info("Os bancos estão prontos para demonstração.")
        else:
            logger.error("\n❌ POPULAÇÃO CONCLUÍDA COM ERROS!")
            logger.error("Verifique os logs para detalhes dos problemas.")

        return sucesso_total

    def executar(self):
        """Executar processo completo de população"""
        self.tempo_inicio = time.time()

        try:
            logger.info("=" * 70)
            logger.info("INICIANDO POPULAÇÃO COMPLETA DOS BANCOS")
            logger.info("Sistema de Gerenciamento de Apólices de Seguro - Sprint 3")
            logger.info("=" * 70)

            # 1. Verificar conexões
            if not self.verificar_conexoes():
                logger.error("Falha na verificação de conexões. Abortando.")
                return False

            # 2. Confirmar limpeza
            limpar_dados = self.confirmar_limpeza()

            if limpar_dados:
                logger.info("Executando limpeza de dados...")
                from popular_bancos.limpar_dados import LimparDados

                limpeza = LimparDados()
                limpeza.limpar_tudo()
                limpeza.fechar_conexoes()
                logger.info("Limpeza concluída.")

            # 3. Popular MySQL
            self.popular_mysql()

            # 4. Popular MongoDB
            self.popular_mongodb()

            # 5. Validar consistência
            self.validar_consistencia()

            # 6. Gerar relatório final
            self.tempo_fim = time.time()
            sucesso = self.gerar_relatorio_final()

            return sucesso

        except Exception as e:
            self.tempo_fim = time.time()
            logger.error(f"Erro durante a execução: {e}")
            return False


def main():
    """Função principal"""
    try:
        popular = PopularCompleto()
        sucesso = popular.executar()

        if sucesso:
            logger.info("\n✅ Processo concluído com sucesso!")
            sys.exit(0)
        else:
            logger.error("\n❌ Processo concluído com erros!")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\n⚠️ Processo interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
