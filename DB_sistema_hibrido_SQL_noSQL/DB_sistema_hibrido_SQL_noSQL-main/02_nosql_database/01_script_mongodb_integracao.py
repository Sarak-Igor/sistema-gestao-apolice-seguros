#!/usr/bin/env python3
"""
SISTEMA HIBRIDO DE SEGUROS - SPRINT 4
Integração MySQL + MongoDB
Script Principal de Configuração
"""

import base64
import random
from datetime import datetime, timedelta

import mysql.connector
import pymongo


class SistemaHibridoSeguros:
    """Sistema híbrido de seguros integrando MySQL e MongoDB"""

    def __init__(self):
        """Inicializar conexões com os bancos"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db_mongo = None

        # Configurações MySQL
        self.mysql_config = {"host": "localhost", "user": "root", "password": "123456", "database": "SOMPO_DB"}

        # Configurações MongoDB
        self.mongo_config = {"host": "localhost", "port": 27017}

        self.conectar_bancos()

    def conectar_bancos(self):
        """Conectar aos bancos MySQL e MongoDB"""
        # Conectar MySQL
        try:
            self.mysql_conn = mysql.connector.connect(**self.mysql_config)
            print("Conexao MySQL estabelecida")
        except Exception as e:
            print(f"Erro na conexao MySQL: {e}")

        # Conectar MongoDB
        try:
            self.mongo_client = pymongo.MongoClient(**self.mongo_config)
            self.db_mongo = self.mongo_client["somposeguros_mongo"]
            print("Conexao MongoDB estabelecida")
        except Exception as e:
            print(f"Erro na conexao MongoDB: {e}")

    def criar_colecoes_e_indices(self):
        """Criar coleções e índices no MongoDB"""
        print("\nCRIANDO COLECOES E INDICES...")

        try:
            # Lista de coleções a serem criadas
            colecoes = ["logs_completos", "clientes_docs", "sinistros_docs"]

            for nome_colecao in colecoes:
                if nome_colecao not in self.db_mongo.list_collection_names():
                    self.db_mongo.create_collection(nome_colecao)
                    print(f"Colecao '{nome_colecao}' criada")
                else:
                    print(f"Colecao '{nome_colecao}' ja existe")

            # Criar índices
            self.criar_indices()
            print("Todas as colecoes e indices criados com sucesso!")

        except Exception as e:
            print(f"Erro ao criar colecoes: {e}")

    def criar_indices(self):
        """Criar índices para otimização"""
        print("\nCriando indices...")

        # Índices para logs_completos
        self.db_mongo.logs_completos.create_index("usuario_id")
        self.db_mongo.logs_completos.create_index("data_evento")
        self.db_mongo.logs_completos.create_index("tipo_evento")
        print("Indices para logs_completos criados")

        # Índices para clientes_docs
        self.db_mongo.clientes_docs.create_index("cliente_id")
        self.db_mongo.clientes_docs.create_index("tipo_documento")
        self.db_mongo.clientes_docs.create_index("data_upload")
        print("Indices para clientes_docs criados")

        # Índices para sinistros_docs
        self.db_mongo.sinistros_docs.create_index("sinistro_id")
        self.db_mongo.sinistros_docs.create_index("tipo_anexo")
        self.db_mongo.sinistros_docs.create_index("data_upload")
        print("Indices para sinistros_docs criados")

    def inserir_dados_exemplo(self):
        """Inserir dados de exemplo nas coleções"""
        print("\nINSERINDO DADOS DE EXEMPLO...")

        try:
            # Inserir logs
            self.inserir_logs_exemplo()

            # Inserir documentos de clientes
            self.inserir_clientes_docs_exemplo()

            # Inserir documentos de sinistros
            self.inserir_sinistros_docs_exemplo()

            print("Dados de exemplo inseridos com sucesso!")

        except Exception as e:
            print(f"Erro ao inserir dados: {e}")

    def inserir_logs_exemplo(self):
        """Inserir logs de exemplo"""
        logs = []

        # Gerar 7 logs de exemplo
        for i in range(1, 8):
            log = {
                "usuario_id": i,
                "data_evento": datetime.now() - timedelta(days=random.randint(1, 30)),
                "tipo_evento": random.choice(["LOGIN", "LOGOUT", "CONSULTA", "CADASTRO", "ATUALIZACAO"]),
                "descricao": f"Evento de sistema {i}",
                "ip_origem": f"192.168.1.{i}",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "detalhes": {
                    "modulo": random.choice(["CLIENTES", "APOLICES", "SINISTROS", "PAGAMENTOS"]),
                    "acao": random.choice(["CREATE", "READ", "UPDATE", "DELETE"]),
                    "resultado": random.choice(["SUCCESS", "ERROR", "WARNING"]),
                },
                "timestamp": datetime.now().isoformat(),
            }
            logs.append(log)

        resultado = self.db_mongo.logs_completos.insert_many(logs)
        print(f"{len(resultado.inserted_ids)} logs inseridos")

    def inserir_clientes_docs_exemplo(self):
        """Inserir documentos de clientes de exemplo"""
        docs = []

        # Gerar 7 documentos de exemplo
        for i in range(1, 8):
            doc = {
                "cliente_id": i,
                "tipo_documento": random.choice(["CPF", "RG", "CNH", "COMPROVANTE_RESIDENCIA", "CONTRATO"]),
                "nome_arquivo": f"documento_cliente_{i}.pdf",
                "conteudo_base64": base64.b64encode(f"Conteudo do documento {i}".encode()).decode(),
                "tamanho_bytes": random.randint(1000, 50000),
                "data_upload": datetime.now() - timedelta(days=random.randint(1, 15)),
                "status": random.choice(["ATIVO", "ARQUIVADO", "PENDENTE"]),
                "metadados": {
                    "formato": "PDF",
                    "qualidade": random.choice(["ALTA", "MEDIA", "BAIXA"]),
                    "versao": "1.0",
                    "observacoes": f"Documento do cliente {i}",
                },
                "historico_interacoes": [
                    {
                        "data": datetime.now() - timedelta(days=random.randint(1, 10)),
                        "acao": random.choice(["UPLOAD", "DOWNLOAD", "VISUALIZACAO", "ATUALIZACAO"]),
                        "usuario": f"usuario_{i}",
                        "ip": f"192.168.1.{i}",
                    }
                ],
            }
            docs.append(doc)

        resultado = self.db_mongo.clientes_docs.insert_many(docs)
        print(f"{len(resultado.inserted_ids)} documentos de clientes inseridos")

    def inserir_sinistros_docs_exemplo(self):
        """Inserir documentos de sinistros de exemplo"""
        docs = []

        # Gerar 7 documentos de exemplo
        for i in range(1, 8):
            doc = {
                "sinistro_id": i,
                "tipo_anexo": random.choice(["FOTO", "RELATORIO", "LAUDO", "VIDEO", "AUDIO"]),
                "nome_arquivo": f"anexo_sinistro_{i}.jpg",
                "conteudo_base64": base64.b64encode(f"Conteudo do anexo {i}".encode()).decode(),
                "tamanho_bytes": random.randint(5000, 100000),
                "data_upload": datetime.now() - timedelta(days=random.randint(1, 20)),
                "status": random.choice(["PENDENTE", "ANALISADO", "APROVADO", "REJEITADO"]),
                "metadados": {
                    "formato": random.choice(["JPG", "PNG", "PDF", "MP4", "WAV"]),
                    "qualidade": random.choice(["ALTA", "MEDIA", "BAIXA"]),
                    "resolucao": f"{random.randint(800, 4000)}x{random.randint(600, 3000)}",
                    "localizacao": f"GPS: -23.5505{i}, -46.6333{i}",
                    "equipamento": random.choice(["SMARTPHONE", "CAMERA", "DRONE", "TABLET"]),
                },
                "relatorio_pericial": {
                    "perito": f"Perito {i}",
                    "data_analise": datetime.now() - timedelta(days=random.randint(1, 5)),
                    "conclusao": f"Conclusao do perito para sinistro {i}",
                    "recomendacoes": f"Recomendacoes para sinistro {i}",
                    "nota_tecnica": random.randint(1, 10),
                },
                "tags": [f"tag{i}", "urgente", "analise_pendente"],
                "versao": "1.0",
            }
            docs.append(doc)

        resultado = self.db_mongo.sinistros_docs.insert_many(docs)
        print(f"{len(resultado.inserted_ids)} documentos de sinistros inseridos")

    def fechar_conexoes(self):
        """Fechar conexões com os bancos"""
        if self.mysql_conn:
            self.mysql_conn.close()
            print("Conexao MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            print("Conexao MongoDB fechada")


def main():
    """Função principal"""
    print("=" * 70)
    print("SISTEMA HIBRIDO DE SEGUROS - SPRINT 4")
    print("Integrantes Big 5")
    print("=" * 70)

    try:
        # Inicializar sistema
        sistema = SistemaHibridoSeguros()

        # Criar coleções e índices
        sistema.criar_colecoes_e_indices()

        # Inserir dados de exemplo
        sistema.inserir_dados_exemplo()

        print("\n" + "=" * 70)
        print("CONFIGURACAO CONCLUIDA COM SUCESSO!")
        print("=" * 70)
        print("Colecoes MongoDB criadas")
        print("Dados de exemplo inseridos")
        print("Indices otimizados")
        print("\nProximos passos:")
        print("1. Executar operacoes CRUD")
        print("2. Executar consultas agregadas")
        print("3. Testar integracao hibrida")
        print("=" * 70)

    except Exception as e:
        print(f"\nERRO: {e}")

    finally:
        # Fechar conexões
        if "sistema" in locals():
            sistema.fechar_conexoes()


if __name__ == "__main__":
    main()
