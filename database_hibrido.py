"""
Camada de Acesso a Dados Híbrida (DAL - Data Access Layer)
Responsável por todas as operações de banco de dados MySQL + MongoDB
"""

import hashlib
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional

# Imports MySQL
import mysql.connector

# Imports MongoDB
# Imports de configuração
from dotenv import load_dotenv
from mysql.connector import Error as MySQLError
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Carregar variáveis do .env
load_dotenv()

# Configurar logger
logger = logging.getLogger(__name__)


class MySQLManager:
    """Gerenciador de operações MySQL"""

    def __init__(self):
        self.connection = None
        self.config = {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "123456",
            "database": "SOMPO_DB",
            "charset": "utf8mb4",
            "autocommit": True,
            "raise_on_warnings": True,
        }
        self.connect()

    def connect(self):
        """Estabelece conexão com MySQL"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            logger.info("Conexão MySQL estabelecida com sucesso")
        except MySQLError as e:
            logger.error(f"Erro ao conectar MySQL: {e}")
            raise

    def get_connection(self):
        """Retorna conexão MySQL"""
        if not self.connection or not self.connection.is_connected():
            self.connect()
        return self.connection

    def execute_query(self, query: str, params: tuple = None, fetch: bool = True):
        """Executa query no MySQL"""
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params)

            result = cursor.fetchall() if fetch else cursor.lastrowid

            cursor.close()
            return result
        except MySQLError as e:
            logger.error(f"Erro ao executar query MySQL: {e}")
            raise

    def execute_procedure(self, procedure: str, params: tuple = None):
        """Executa procedure no MySQL"""
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.callproc(procedure, params)

            # Buscar resultados
            results = []
            for result in cursor.stored_results():
                results.extend(result.fetchall())

            cursor.close()
            return results
        except MySQLError as e:
            logger.error(f"Erro ao executar procedure MySQL: {e}")
            raise

    def close(self):
        """Fecha conexão MySQL"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Conexão MySQL fechada")


class MongoDBManager:
    """Gerenciador de operações MongoDB"""

    def __init__(self):
        self.client = None
        self.db = None
        self.config = {
            "host": os.getenv("MONGODB_HOST", "localhost"),
            "port": int(os.getenv("MONGODB_PORT", 27017)),
            "database": os.getenv("MONGODB_DATABASE", "somposeguros_mongo"),
            "username": os.getenv("MONGODB_USERNAME", ""),
            "password": os.getenv("MONGODB_PASSWORD", ""),
            "auth_source": os.getenv("MONGODB_AUTH_SOURCE", "admin"),
        }
        self.connect()

    def connect(self):
        """Estabelece conexão com MongoDB"""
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

    def get_collection(self, collection_name: str):
        """Retorna coleção MongoDB"""
        if not self.client:
            self.connect()
        return self.db[collection_name]

    def insert_document(self, collection_name: str, document: Dict):
        """Insere documento no MongoDB"""
        try:
            collection = self.get_collection(collection_name)
            result = collection.insert_one(document)
            logger.info(f"Documento inserido em {collection_name} com ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logger.error(f"Erro ao inserir documento em {collection_name}: {e}")
            raise

    def insert_many_documents(self, collection_name: str, documents: List[Dict]):
        """Insere múltiplos documentos no MongoDB"""
        try:
            collection = self.get_collection(collection_name)
            result = collection.insert_many(documents)
            logger.info(f"{len(result.inserted_ids)} documentos inseridos em {collection_name}")
            return result.inserted_ids
        except Exception as e:
            logger.error(f"Erro ao inserir documentos em {collection_name}: {e}")
            raise

    def find_documents(self, collection_name: str, filter_dict: Dict = None, limit: int = None):
        """Busca documentos no MongoDB"""
        try:
            collection = self.get_collection(collection_name)
            cursor = collection.find(filter_dict or {})

            if limit:
                cursor = cursor.limit(limit)

            return list(cursor)
        except Exception as e:
            logger.error(f"Erro ao buscar documentos em {collection_name}: {e}")
            raise

    def update_document(self, collection_name: str, filter_dict: Dict, update_dict: Dict):
        """Atualiza documento no MongoDB"""
        try:
            collection = self.get_collection(collection_name)
            result = collection.update_one(filter_dict, {"$set": update_dict})
            logger.info(f"Documento atualizado em {collection_name}: {result.modified_count} modificado(s)")
            return result.modified_count
        except Exception as e:
            logger.error(f"Erro ao atualizar documento em {collection_name}: {e}")
            raise

    def close(self):
        """Fecha conexão MongoDB"""
        if self.client:
            self.client.close()
            logger.info("Conexão MongoDB fechada")


class DatabaseHibridoManager:
    """Gerenciador híbrido que orquestra MySQL + MongoDB"""

    def __init__(self):
        self.mysql_manager = MySQLManager()
        self.mongodb_manager = MongoDBManager()
        self.init_collections()

    def init_collections(self):
        """Inicializa coleções MongoDB se não existirem"""
        try:
            collections = ["logs_completos", "clientes_docs", "sinistros_docs"]
            for collection_name in collections:
                if collection_name not in self.mongodb_manager.db.list_collection_names():
                    self.mongodb_manager.db.create_collection(collection_name)
                    logger.info(f"Coleção {collection_name} criada")

            # Criar índices
            self.create_indexes()
        except Exception as e:
            logger.error(f"Erro ao inicializar coleções: {e}")

    def create_indexes(self):
        """Cria índices para otimização"""
        try:
            # Índices para logs_completos
            self.mongodb_manager.get_collection("logs_completos").create_index("usuario_id")
            self.mongodb_manager.get_collection("logs_completos").create_index("data_evento")
            self.mongodb_manager.get_collection("logs_completos").create_index("tipo_evento")

            # Índices para clientes_docs
            self.mongodb_manager.get_collection("clientes_docs").create_index("cliente_id")
            self.mongodb_manager.get_collection("clientes_docs").create_index("tipo_documento")

            # Índices para sinistros_docs
            self.mongodb_manager.get_collection("sinistros_docs").create_index("sinistro_id")
            self.mongodb_manager.get_collection("sinistros_docs").create_index("tipo_anexo")

            logger.info("Índices MongoDB criados com sucesso")
        except Exception as e:
            logger.error(f"Erro ao criar índices: {e}")

    def hash_password(self, password: str) -> str:
        """Gera hash SHA-256 da senha"""
        return hashlib.sha256(password.encode()).hexdigest()

    # ========== OPERAÇÕES DE USUÁRIOS ==========

    def criar_usuario(self, nome_usuario: str, senha: str, perfil: str) -> bool:
        """Cria um novo usuário no MySQL"""
        try:
            self.hash_password(senha)
            query = """
                INSERT INTO Usuario (nome_completo, login, perfil_acesso, ativo)
                VALUES (%s, %s, %s, %s)
            """
            self.mysql_manager.execute_query(query, (nome_usuario, nome_usuario, perfil, True), fetch=False)

            # Log no MongoDB
            self.log_auditoria_mongo(
                usuario_id=1,  # Usuário admin por padrão
                acao="CREATE",
                entidade="usuario",
                descricao=f"Usuário {nome_usuario} criado",
            )

            logger.info(f"Usuário {nome_usuario} criado com sucesso")
            return True
        except Exception as e:
            logger.error(f"Erro ao criar usuário {nome_usuario}: {e}")
            return False

    def validar_login(self, nome_usuario: str, senha: str) -> Optional[Dict]:
        """Valida login e retorna dados do usuário se válido"""
        try:
            self.hash_password(senha)
            query = """
                SELECT id_usuario, nome_completo, login, perfil_acesso
                FROM Usuario
                WHERE login = %s AND ativo = 1
            """
            result = self.mysql_manager.execute_query(query, (nome_usuario,))

            if result:
                user = result[0]
                # Log no MongoDB
                self.log_auditoria_mongo(
                    usuario_id=user["id_usuario"],
                    acao="LOGIN",
                    entidade="usuario",
                    descricao=f"Login realizado por {nome_usuario}",
                )

                logger.info(f"Login bem-sucedido para usuário {nome_usuario}")
                return {
                    "id": user["id_usuario"],
                    "nome_usuario": user["nome_completo"],
                    "perfil": user["perfil_acesso"],
                }
            else:
                logger.warning(f"Tentativa de login falhada para usuário {nome_usuario}")
                return None
        except Exception as e:
            logger.error(f"Erro ao validar login: {e}")
            return None

    # ========== OPERAÇÕES DE CLIENTES ==========

    def criar_cliente(self, cliente_data: Dict, user_id: int) -> Optional[int]:
        """Cria um novo cliente no MySQL"""
        try:
            query = """
                INSERT INTO cliente (nome, cpf, data_nasc, endereco, telefone, email)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cliente_id = self.mysql_manager.execute_query(
                query,
                (
                    cliente_data["nome"],
                    cliente_data["cpf"],
                    cliente_data["data_nascimento"],
                    cliente_data["endereco"],
                    cliente_data["telefone"],
                    cliente_data["email"],
                ),
                fetch=False,
            )

            # Log no MongoDB
            self.log_auditoria_mongo(
                usuario_id=user_id,
                acao="CREATE",
                entidade="cliente",
                descricao=f'Cliente {cliente_data["nome"]} criado',
                detalhes={"cliente_id": cliente_id, "cpf": cliente_data["cpf"]},
            )

            logger.info(f"Cliente {cliente_data['nome']} criado com ID {cliente_id}")
            return cliente_id
        except Exception as e:
            logger.error(f"Erro ao criar cliente: {e}")
            return None

    def obter_cliente_por_cpf(self, cpf: str) -> Optional[Dict]:
        """Busca cliente por CPF no MySQL"""
        try:
            query = """
                SELECT id_cliente, nome, cpf, data_nasc, endereco, telefone, email
                FROM cliente WHERE cpf = %s
            """
            result = self.mysql_manager.execute_query(query, (cpf,))
            return result[0] if result else None
        except Exception as e:
            logger.error(f"Erro ao buscar cliente por CPF {cpf}: {e}")
            return None

    def listar_clientes(self) -> List[Dict]:
        """Lista todos os clientes do MySQL"""
        try:
            query = """
                SELECT id_cliente, nome, cpf, data_nasc, endereco, telefone, email
                FROM cliente ORDER BY nome
            """
            return self.mysql_manager.execute_query(query)
        except Exception as e:
            logger.error(f"Erro ao listar clientes: {e}")
            return []

    # ========== OPERAÇÕES DE SEGUROS ==========

    def criar_seguro(self, seguro_data: Dict, user_id: int) -> Optional[int]:
        """Cria um novo seguro no MySQL"""
        try:
            query = """
                INSERT INTO seguro (tipo_seguro, valor_segurado, detalhes_especificos)
                VALUES (%s, %s, %s)
            """
            seguro_id = self.mysql_manager.execute_query(
                query,
                (seguro_data["tipo"], seguro_data["valor_cobertura"], seguro_data.get("detalhes_especificos", "")),
                fetch=False,
            )

            # Log no MongoDB
            self.log_auditoria_mongo(
                usuario_id=user_id,
                acao="CREATE",
                entidade="seguro",
                descricao=f'Seguro {seguro_data["tipo"]} criado',
                detalhes={"seguro_id": seguro_id, "tipo": seguro_data["tipo"]},
            )

            logger.info(f"Seguro {seguro_data['tipo']} criado com ID {seguro_id}")
            return seguro_id
        except Exception as e:
            logger.error(f"Erro ao criar seguro: {e}")
            return None

    # ========== OPERAÇÕES DE APÓLICES ==========

    def criar_apolice(self, apolice_data: Dict, user_id: int) -> Optional[int]:
        """Cria uma nova apólice no MySQL"""
        try:
            query = """
                INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro)
                VALUES (%s, %s, %s, %s, %s)
            """
            apolice_id = self.mysql_manager.execute_query(
                query,
                (
                    apolice_data.get("data_emissao", datetime.now().date()),
                    apolice_data["premio"],
                    apolice_data.get("status", "Ativa"),
                    apolice_data["cliente_id"],
                    apolice_data["seguro_id"],
                ),
                fetch=False,
            )

            # Log no MongoDB
            self.log_auditoria_mongo(
                usuario_id=user_id,
                acao="CREATE",
                entidade="apolice",
                descricao=f'Apólice criada para cliente {apolice_data["cliente_id"]}',
                detalhes={"apolice_id": apolice_id, "valor_premio": apolice_data["premio"]},
            )

            logger.info(f"Apólice criada com ID {apolice_id}")
            return apolice_id
        except Exception as e:
            logger.error(f"Erro ao criar apólice: {e}")
            return None

    # ========== OPERAÇÕES DE SINISTROS ==========

    def criar_sinistro(self, sinistro_data: Dict, user_id: int) -> Optional[int]:
        """Cria um novo sinistro no MySQL"""
        try:
            query = """
                INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice)
                VALUES (%s, %s, %s, %s)
            """
            sinistro_id = self.mysql_manager.execute_query(
                query,
                (
                    sinistro_data["data_ocorrencia"],
                    sinistro_data["descricao"],
                    sinistro_data.get("status", "Aberto"),
                    sinistro_data["apolice_id"],
                ),
                fetch=False,
            )

            # Log no MongoDB
            self.log_auditoria_mongo(
                usuario_id=user_id,
                acao="CREATE",
                entidade="sinistro",
                descricao=f'Sinistro criado para apólice {sinistro_data["apolice_id"]}',
                detalhes={"sinistro_id": sinistro_id, "descricao": sinistro_data["descricao"]},
            )

            logger.info(f"Sinistro criado com ID {sinistro_id}")
            return sinistro_id
        except Exception as e:
            logger.error(f"Erro ao criar sinistro: {e}")
            return None

    # ========== OPERAÇÕES DE LOGS MONGODB ==========

    def log_auditoria_mongo(self, usuario_id: int, acao: str, entidade: str, descricao: str, detalhes: Dict = None):
        """Registra log de auditoria no MongoDB"""
        try:
            log_document = {
                "usuario_id": usuario_id,
                "data_evento": datetime.now(),
                "tipo_evento": acao,
                "descricao": descricao,
                "entidade": entidade,
                "detalhes": detalhes or {},
                "ip_origem": "127.0.0.1",
                "user_agent": "Sistema Híbrido",
                "timestamp": datetime.now().isoformat(),
            }

            self.mongodb_manager.insert_document("logs_completos", log_document)
        except Exception as e:
            logger.error(f"Erro ao registrar log de auditoria: {e}")

    def obter_logs_auditoria(self, limite: int = 100) -> List[Dict]:
        """Obtém logs de auditoria do MongoDB"""
        try:
            return self.mongodb_manager.find_documents("logs_completos", limit=limite)
        except Exception as e:
            logger.error(f"Erro ao obter logs de auditoria: {e}")
            return []

    # ========== OPERAÇÕES DE DOCUMENTOS MONGODB ==========

    def adicionar_documento_cliente(
        self, cliente_id: int, tipo_documento: str, conteudo_base64: str, metadados: Dict = None
    ):
        """Adiciona documento do cliente no MongoDB"""
        try:
            documento = {
                "cliente_id": cliente_id,
                "tipo_documento": tipo_documento,
                "conteudo_base64": conteudo_base64,
                "metadados": metadados or {},
                "data_upload": datetime.now(),
                "tamanho_bytes": len(conteudo_base64),
            }

            doc_id = self.mongodb_manager.insert_document("clientes_docs", documento)
            logger.info(f"Documento do cliente {cliente_id} adicionado com ID {doc_id}")
            return doc_id
        except Exception as e:
            logger.error(f"Erro ao adicionar documento do cliente: {e}")
            return None

    def adicionar_anexo_sinistro(
        self, sinistro_id: int, tipo_anexo: str, conteudo_base64: str, relatorio_pericial: str = None
    ):
        """Adiciona anexo do sinistro no MongoDB"""
        try:
            anexo = {
                "sinistro_id": sinistro_id,
                "tipo_anexo": tipo_anexo,
                "conteudo_base64": conteudo_base64,
                "relatorio_pericial": relatorio_pericial,
                "data_upload": datetime.now(),
                "tamanho_bytes": len(conteudo_base64),
            }

            anexo_id = self.mongodb_manager.insert_document("sinistros_docs", anexo)
            logger.info(f"Anexo do sinistro {sinistro_id} adicionado com ID {anexo_id}")
            return anexo_id
        except Exception as e:
            logger.error(f"Erro ao adicionar anexo do sinistro: {e}")
            return None

    # ========== OPERAÇÕES DE RELATÓRIOS ==========

    def obter_receita_mensal(self, mes: int, ano: int) -> float:
        """Calcula receita mensal das apólices ativas"""
        try:
            query = """
                SELECT SUM(valor_premio) FROM apolice
                WHERE status = 'Ativa'
                AND MONTH(data_emissao) = %s
                AND YEAR(data_emissao) = %s
            """
            result = self.mysql_manager.execute_query(query, (mes, ano))
            return float(result[0]["SUM(valor_premio)"]) if result[0]["SUM(valor_premio)"] else 0.0
        except Exception as e:
            logger.error(f"Erro ao calcular receita mensal: {e}")
            return 0.0

    def obter_top_clientes(self, limite: int = 5) -> List[Dict]:
        """Obtém top clientes por valor segurado"""
        try:
            query = """
                SELECT c.nome, c.cpf, SUM(s.valor_segurado) as total_segurado, COUNT(a.id_apolice) as num_apolices
                FROM cliente c
                JOIN apolice a ON c.id_cliente = a.id_cliente
                JOIN seguro s ON a.id_seguro = s.id_seguro
                WHERE a.status = 'Ativa'
                GROUP BY c.id_cliente, c.nome, c.cpf
                ORDER BY total_segurado DESC
                LIMIT %s
            """
            return self.mysql_manager.execute_query(query, (limite,))
        except Exception as e:
            logger.error(f"Erro ao obter top clientes: {e}")
            return []

    def obter_sinistros_por_status(self) -> List[Dict]:
        """Obtém estatísticas de sinistros por status"""
        try:
            query = """
                SELECT status, COUNT(*) as quantidade, SUM(CASE WHEN valor_prejuizo IS NOT NULL THEN valor_prejuizo ELSE 0 END) as total_prejuizo
                FROM sinistro
                GROUP BY status
                ORDER BY quantidade DESC
            """
            return self.mysql_manager.execute_query(query)
        except Exception as e:
            logger.error(f"Erro ao obter estatísticas de sinistros: {e}")
            return []

    def close(self):
        """Fecha todas as conexões"""
        self.mysql_manager.close()
        self.mongodb_manager.close()
        logger.info("Todas as conexões fechadas")
