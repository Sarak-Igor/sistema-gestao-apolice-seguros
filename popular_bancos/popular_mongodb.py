#!/usr/bin/env python3
"""
Script para Popular MongoDB com Dados Fictícios Sincronizados
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import json
import logging
import os
import random
import sys
from datetime import datetime, timedelta

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Adicionar diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.config_popular import obter_config_mongodb, obter_quantidade
from popular_bancos.dados_ficticios import criar_gerador

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("popular_mongodb.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class PopularMongoDB:
    """Classe para popular MongoDB com dados sincronizados"""

    def __init__(self):
        """Inicializar conexão e gerador de dados"""
        self.client = None
        self.db = None
        self.gerador = criar_gerador()

        # Configurações
        self.config = obter_config_mongodb()
        self.quantidades = {
            "logs_mongodb": obter_quantidade("logs_mongodb"),
            "clientes_docs": obter_quantidade("clientes_docs"),
            "sinistros_docs": obter_quantidade("sinistros_docs"),
        }

        # IDs do SQL (serão carregados do arquivo JSON)
        self.ids_sql = {}

        self.conectar()
        self.carregar_ids_sql()

    def conectar(self):
        """Conectar ao MongoDB"""
        try:
            # Configurar string de conexão
            if self.config["username"] and self.config["password"]:
                connection_string = f"mongodb://{self.config['username']}:{self.config['password']}@{self.config['host']}:{self.config['port']}/{self.config['auth_source']}"
            else:
                connection_string = f"mongodb://{self.config['host']}:{self.config['port']}"

            self.client = MongoClient(connection_string)
            self.db = self.client[self.config["database"]]

            # Testar conexão
            self.client.admin.command("ping")
            logger.info("Conexão MongoDB estabelecida com sucesso")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Erro ao conectar MongoDB: {e}")
            raise

    def carregar_ids_sql(self):
        """Carregar IDs gerados no SQL do arquivo JSON"""
        try:
            with open("ids_gerados_sql.json") as f:
                self.ids_sql = json.load(f)
            logger.info("IDs do SQL carregados com sucesso")
        except FileNotFoundError:
            logger.error("Arquivo 'ids_gerados_sql.json' não encontrado. Execute primeiro o popular_sql.py")
            raise
        except Exception as e:
            logger.error(f"Erro ao carregar IDs do SQL: {e}")
            raise

    def criar_indices(self):
        """Criar índices para otimização"""
        logger.info("Criando índices MongoDB...")

        try:
            # Índices para logs_completos
            self.db.logs_completos.create_index("usuario_id")
            self.db.logs_completos.create_index("data_evento")
            self.db.logs_completos.create_index("tipo_evento")
            self.db.logs_completos.create_index("timestamp")

            # Índices para clientes_docs
            self.db.clientes_docs.create_index("cliente_id")
            self.db.clientes_docs.create_index("tipo_documento")
            self.db.clientes_docs.create_index("data_upload")
            self.db.clientes_docs.create_index("status")

            # Índices para sinistros_docs
            self.db.sinistros_docs.create_index("sinistro_id")
            self.db.sinistros_docs.create_index("tipo_anexo")
            self.db.sinistros_docs.create_index("data_upload")
            self.db.sinistros_docs.create_index("status")

            logger.info("Índices MongoDB criados com sucesso")
        except Exception as e:
            logger.error(f"Erro ao criar índices: {e}")
            raise

    def popular_logs_completos(self):
        """Popular coleção logs_completos"""
        logger.info("Inserindo logs completos...")

        logs = []
        operacoes = ["LOGIN", "LOGOUT", "CONSULTA", "CADASTRO", "ATUALIZACAO", "EXCLUSAO"]
        modulos = ["CLIENTES", "APOLICES", "SINISTROS", "PAGAMENTOS", "BENEFICIARIOS", "USUARIOS"]
        resultados = ["SUCCESS", "ERROR", "WARNING"]

        for _i in range(self.quantidades["logs_mongodb"]):
            usuario_id = random.choice(self.ids_sql["usuarios"])
            operacao = random.choice(operacoes)
            modulo = random.choice(modulos)
            resultado = random.choice(resultados)

            log = {
                "usuario_id": usuario_id,
                "data_evento": datetime.now() - timedelta(days=random.randint(1, 90)),
                "tipo_evento": operacao,
                "descricao": f"Evento {operacao} no módulo {modulo}",
                "ip_origem": f"192.168.1.{random.randint(100, 200)}",
                "user_agent": random.choice(
                    [
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
                    ]
                ),
                "detalhes": {
                    "modulo": modulo,
                    "acao": operacao,
                    "resultado": resultado,
                    "tempo_execucao_ms": random.randint(50, 2000),
                    "sessao_id": f"sess_{random.randint(1000, 9999)}",
                    "versao_app": "1.0.0",
                },
                "contexto": {
                    "nivel_criticidade": "INFO" if resultado == "SUCCESS" else "ERROR",
                    "categoria": "SISTEMA",
                    "subcategoria": modulo.lower(),
                    "ambiente": "PRODUCAO",
                },
                "timestamp": datetime.now().isoformat(),
                "versao_schema": "1.0",
            }
            logs.append(log)

        # Inserir logs em lotes
        if logs:
            resultado = self.db.logs_completos.insert_many(logs)
            logger.info(f"{len(resultado.inserted_ids)} logs completos inseridos")

    def popular_clientes_docs(self):
        """Popular coleção clientes_docs"""
        logger.info("Inserindo documentos de clientes...")

        documentos = []
        tipos_documento = ["CPF", "RG", "CNH", "COMPROVANTE_RESIDENCIA", "CONTRATO", "CERTIDAO"]

        for cliente_id in self.ids_sql["clientes"]:
            # Gerar 1-3 documentos por cliente
            num_docs = random.randint(1, 3)

            for i in range(num_docs):
                tipo_doc = random.choice(tipos_documento)
                conteudo_base64 = self.gerador.gerar_conteudo_base64(tipo_doc)
                metadados = self.gerador.gerar_metadados_documento(tipo_doc)

                # Adicionar metadados específicos do cliente
                metadados.update(
                    {
                        "cliente_id": cliente_id,
                        "data_emissao_documento": (
                            datetime.now() - timedelta(days=random.randint(30, 3650))
                        ).isoformat(),
                        "orgao_emissor": random.choice(["SSP", "DETRAN", "CARTORIO", "PREFEITURA", "GOVERNO"]),
                        "numero_documento": f"{random.randint(100000, 999999)}-{random.randint(10, 99)}",
                        "validade_documento": (datetime.now() + timedelta(days=random.randint(30, 3650))).isoformat(),
                    }
                )

                doc = {
                    "cliente_id": cliente_id,
                    "tipo_documento": tipo_doc,
                    "nome_arquivo": f"documento_{cliente_id}_{tipo_doc}_{i+1}.pdf",
                    "conteudo_base64": conteudo_base64,
                    "tamanho_bytes": len(conteudo_base64),
                    "data_upload": datetime.now() - timedelta(days=random.randint(1, 30)),
                    "status": random.choice(["ATIVO", "ARQUIVADO", "PENDENTE_VALIDACAO"]),
                    "metadados": metadados,
                    "preferencias_contato": self.gerador.gerar_preferencias_contato(),
                    "score_risco": self.gerador.gerar_score_risco(),
                    "historico_interacoes": self.gerador.gerar_historico_interacoes(cliente_id),
                    "dados_comportamentais": {
                        "frequencia_acesso": random.choice(["DIARIA", "SEMANAL", "MENSAL", "RARA"]),
                        "preferencia_canal": random.choice(["WEB", "MOBILE", "TELEFONE", "PRESENCIAL"]),
                        "nivel_satisfacao": random.randint(1, 5),
                        "tendencia_pagamento": random.choice(["PONTUAL", "ATRASADO", "IRREGULAR"]),
                        "perfil_risco": random.choice(["BAIXO", "MEDIO", "ALTO"]),
                    },
                    "versao": "1.0",
                    "criado_em": datetime.now().isoformat(),
                    "atualizado_em": datetime.now().isoformat(),
                }
                documentos.append(doc)

        # Inserir documentos em lotes
        if documentos:
            resultado = self.db.clientes_docs.insert_many(documentos)
            logger.info(f"{len(resultado.inserted_ids)} documentos de clientes inseridos")

    def popular_sinistros_docs(self):
        """Popular coleção sinistros_docs"""
        logger.info("Inserindo documentos de sinistros...")

        documentos = []
        tipos_anexo = ["FOTO", "RELATORIO", "LAUDO", "VIDEO", "AUDIO", "BOLETIM_OCORRENCIA"]

        # Filtrar sinistros que têm IDs válidos
        sinistros_validos = [s for s in self.ids_sql["sinistros"] if isinstance(s, dict) and "id" in s]

        if not sinistros_validos:
            logger.warning("Nenhum sinistro válido encontrado para documentos")
            return

        for sinistro in sinistros_validos:
            sinistro_id = sinistro["id"]

            # Gerar 2-5 anexos por sinistro
            num_anexos = random.randint(2, 5)

            for i in range(num_anexos):
                tipo_anexo = random.choice(tipos_anexo)
                conteudo_base64 = self.gerador.gerar_conteudo_base64(tipo_anexo)
                metadados = self.gerador.gerar_metadados_documento(tipo_anexo)

                # Adicionar metadados específicos do sinistro
                metadados.update(
                    {
                        "sinistro_id": sinistro_id,
                        "data_ocorrencia": (datetime.now() - timedelta(days=random.randint(1, 90))).isoformat(),
                        "localizacao": f"GPS: -23.5505{random.randint(100, 999)}, -46.6333{random.randint(100, 999)}",
                        "equipamento_captura": random.choice(["SMARTPHONE", "CAMERA", "DRONE", "TABLET", "SCANNER"]),
                        "qualidade_imagem": random.choice(["ALTA", "MEDIA", "BAIXA"]),
                        "resolucao": f"{random.randint(800, 4000)}x{random.randint(600, 3000)}",
                    }
                )

                doc = {
                    "sinistro_id": sinistro_id,
                    "tipo_anexo": tipo_anexo,
                    "nome_arquivo": f"anexo_sinistro_{sinistro_id}_{tipo_anexo}_{i+1}.{metadados['formato'].lower()}",
                    "conteudo_base64": conteudo_base64,
                    "tamanho_bytes": len(conteudo_base64),
                    "data_upload": datetime.now() - timedelta(days=random.randint(1, 30)),
                    "status": random.choice(["PENDENTE", "ANALISADO", "APROVADO", "REJEITADO"]),
                    "metadados": metadados,
                    "relatorio_pericial": self.gerador.gerar_relatorio_pericial(sinistro_id),
                    "processamento": {
                        "status": random.choice(["PENDENTE", "EM_ANALISE", "CONCLUIDO", "ERRO"]),
                        "prioridade": random.choice(["BAIXA", "MEDIA", "ALTA", "URGENTE"]),
                        "etapas": self.gerador.gerar_timeline_processamento(sinistro_id),
                        "responsavel": f"Analista {random.randint(1, 10)}",
                        "data_inicio": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
                        "data_fim": (
                            (datetime.now() - timedelta(days=random.randint(1, 15))).isoformat()
                            if random.random() < 0.7
                            else None
                        ),
                    },
                    "tags": self.gerador.gerar_tags_sinistro(),
                    "classificacao": {
                        "categoria": random.choice(
                            ["DANOS_MATERIAIS", "DANOS_CORPORAIS", "ROUBO", "FURTO", "ACIDENTE"]
                        ),
                        "gravidade": random.choice(["LEVE", "MODERADA", "GRAVE", "CRITICA"]),
                        "probabilidade_cobertura": random.randint(1, 100),
                        "valor_estimado_danos": random.randint(1000, 100000),
                    },
                    "auditoria": {
                        "criado_por": f"Usuario {random.randint(1, 10)}",
                        "criado_em": datetime.now().isoformat(),
                        "atualizado_por": f"Usuario {random.randint(1, 10)}",
                        "atualizado_em": datetime.now().isoformat(),
                        "versao": "1.0",
                    },
                }
                documentos.append(doc)

        # Inserir documentos em lotes
        if documentos:
            resultado = self.db.sinistros_docs.insert_many(documentos)
            logger.info(f"{len(resultado.inserted_ids)} documentos de sinistros inseridos")

    def popular_todas_colecoes(self):
        """Popular todas as coleções MongoDB"""
        logger.info("Iniciando população do MongoDB...")

        try:
            # Criar índices primeiro
            self.criar_indices()

            # Popular coleções
            self.popular_logs_completos()
            self.popular_clientes_docs()
            self.popular_sinistros_docs()

            logger.info("População do MongoDB concluída com sucesso!")

            # Gerar relatório
            self.gerar_relatorio()

        except Exception as e:
            logger.error(f"Erro durante a população: {e}")
            raise

    def gerar_relatorio(self):
        """Gerar relatório da população"""
        logger.info("=== RELATÓRIO DE POPULAÇÃO MONGODB ===")

        # Contar documentos inseridos
        total_logs = self.db.logs_completos.count_documents({})
        total_clientes_docs = self.db.clientes_docs.count_documents({})
        total_sinistros_docs = self.db.sinistros_docs.count_documents({})

        logger.info(f"Logs completos inseridos: {total_logs}")
        logger.info(f"Documentos de clientes inseridos: {total_clientes_docs}")
        logger.info(f"Documentos de sinistros inseridos: {total_sinistros_docs}")

        # Estatísticas por coleção
        logger.info("\n=== ESTATÍSTICAS DETALHADAS ===")

        # Logs por tipo de evento
        logs_por_tipo = list(
            self.db.logs_completos.aggregate(
                [{"$group": {"_id": "$tipo_evento", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
            )
        )

        logger.info("Logs por tipo de evento:")
        for log in logs_por_tipo:
            logger.info(f"  {log['_id']}: {log['total']}")

        # Documentos por tipo
        docs_por_tipo = list(
            self.db.clientes_docs.aggregate(
                [{"$group": {"_id": "$tipo_documento", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
            )
        )

        logger.info("Documentos de clientes por tipo:")
        for doc in docs_por_tipo:
            logger.info(f"  {doc['_id']}: {doc['total']}")

        # Anexos por tipo
        anexos_por_tipo = list(
            self.db.sinistros_docs.aggregate(
                [{"$group": {"_id": "$tipo_anexo", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
            )
        )

        logger.info("Anexos de sinistros por tipo:")
        for anexo in anexos_por_tipo:
            logger.info(f"  {anexo['_id']}: {anexo['total']}")

        # Salvar relatório em arquivo
        relatorio = {
            "data_geracao": datetime.now().isoformat(),
            "total_documentos": {
                "logs_completos": total_logs,
                "clientes_docs": total_clientes_docs,
                "sinistros_docs": total_sinistros_docs,
            },
            "estatisticas": {
                "logs_por_tipo": logs_por_tipo,
                "docs_por_tipo": docs_por_tipo,
                "anexos_por_tipo": anexos_por_tipo,
            },
        }

        with open("relatorio_mongodb.json", "w") as f:
            json.dump(relatorio, f, indent=2, default=str)
        logger.info("Relatório salvo em 'relatorio_mongodb.json'")

    def fechar_conexao(self):
        """Fechar conexão MongoDB"""
        if self.client:
            self.client.close()
            logger.info("Conexão MongoDB fechada")


def main():
    """Função principal"""
    logger.info("=" * 70)
    logger.info("POPULAR MONGODB COM DADOS FICTÍCIOS")
    logger.info("Sistema de Gerenciamento de Apólices de Seguro - Sprint 3")
    logger.info("=" * 70)

    try:
        # Criar instância e popular
        popular = PopularMongoDB()
        popular.popular_todas_colecoes()

        logger.info("=" * 70)
        logger.info("POPULAÇÃO CONCLUÍDA COM SUCESSO!")
        logger.info("=" * 70)

    except Exception as e:
        logger.error(f"Erro na execução: {e}")
        sys.exit(1)

    finally:
        # Fechar conexão
        if "popular" in locals():
            popular.fechar_conexao()


if __name__ == "__main__":
    main()
