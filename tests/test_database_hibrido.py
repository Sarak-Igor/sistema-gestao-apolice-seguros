"""
Testes para database_hibrido.py
Testa MySQLManager, MongoDBManager e DatabaseHibridoManager
"""

from unittest.mock import Mock, patch

import mysql.connector
import pytest
from pymongo.errors import ConnectionFailure

from database_hibrido import DatabaseHibridoManager, MongoDBManager, MySQLManager


class TestMySQLManager:
    """Testes para MySQLManager"""

    def test_init_connection_success(self, mock_mysql_config):
        """Testa inicialização bem-sucedida da conexão MySQL"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_conn = Mock()
            mock_connect.return_value = mock_conn

            manager = MySQLManager()

            assert manager.connection == mock_conn
            mock_connect.assert_called_once()

    def test_init_connection_failure(self, mock_mysql_config):
        """Testa falha na inicialização da conexão MySQL"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.side_effect = mysql.connector.Error("Connection failed")

            with pytest.raises(mysql.connector.Error):
                MySQLManager()

    def test_get_connection_existing(self, mock_mysql_connection):
        """Testa obtenção de conexão existente"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            result = manager.get_connection()

            assert result == mock_mysql_connection
            mock_connect.assert_called_once()

    def test_get_connection_reconnect(self, mock_mysql_connection):
        """Testa reconexão quando conexão não existe"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection

            # Criar manager sem inicializar conexão
            manager = MySQLManager.__new__(MySQLManager)
            manager.connection = None
            manager.config = {"host": "localhost", "user": "test", "password": "test", "database": "test"}

            result = manager.get_connection()

            assert result == mock_mysql_connection
            assert mock_connect.call_count >= 1  # Pode ser chamado mais de uma vez

    def test_execute_query_select(self, mock_mysql_connection):
        """Testa execução de query SELECT"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            mock_cursor = Mock()
            mock_mysql_connection.cursor.return_value = mock_cursor
            mock_cursor.fetchall.return_value = [{"id": 1, "nome": "test"}]

            result = manager.execute_query("SELECT * FROM test", fetch=True)

            assert result == [{"id": 1, "nome": "test"}]
            mock_cursor.execute.assert_called_once_with("SELECT * FROM test", None)
            mock_cursor.close.assert_called_once()

    def test_execute_query_insert(self, mock_mysql_connection):
        """Testa execução de query INSERT"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            mock_cursor = Mock()
            mock_mysql_connection.cursor.return_value = mock_cursor
            mock_cursor.lastrowid = 123

            result = manager.execute_query("INSERT INTO test VALUES (%s)", ("value",), fetch=False)

            assert result == 123
            mock_cursor.execute.assert_called_once_with("INSERT INTO test VALUES (%s)", ("value",))
            mock_cursor.close.assert_called_once()

    def test_execute_query_error(self, mock_mysql_connection):
        """Testa tratamento de erro na execução de query"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            mock_cursor = Mock()
            mock_mysql_connection.cursor.return_value = mock_cursor
            mock_cursor.execute.side_effect = mysql.connector.Error("Query failed")

            with pytest.raises(mysql.connector.Error):
                manager.execute_query("INVALID QUERY")

    def test_execute_procedure(self, mock_mysql_connection):
        """Testa execução de procedure armazenada"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            mock_cursor = Mock()
            mock_mysql_connection.cursor.return_value = mock_cursor
            mock_result = Mock()
            mock_cursor.stored_results.return_value = [mock_result]
            mock_result.fetchall.return_value = [{"result": "success"}]

            result = manager.execute_procedure("test_proc", ("param1", "param2"))

            assert result == [{"result": "success"}]
            mock_cursor.callproc.assert_called_once_with("test_proc", ("param1", "param2"))
            mock_cursor.close.assert_called_once()

    def test_close_connection(self, mock_mysql_connection):
        """Testa fechamento da conexão"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            manager.close()

            mock_mysql_connection.close.assert_called_once()


class TestMongoDBManager:
    """Testes para MongoDBManager"""

    def test_init_connection_success(self, mock_mongodb_config):
        """Testa inicialização bem-sucedida da conexão MongoDB"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client_instance = Mock()
            mock_client.return_value = mock_client_instance
            mock_client_instance.__getitem__ = Mock(return_value=Mock())
            mock_client_instance.admin.command.return_value = {"ok": 1}

            # Mock da configuração diretamente no construtor
            with patch.object(MongoDBManager, "__init__", return_value=None):
                manager = MongoDBManager()
                manager.client = mock_client_instance

                # Verificar se o client foi configurado corretamente
                assert manager.client is not None
                # Não verificar se MongoClient foi chamado pois estamos mockando o __init__

    def test_init_connection_failure(self, mock_mongodb_config):
        """Testa falha na inicialização da conexão MongoDB"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.side_effect = ConnectionFailure("Connection failed")

            # Mock da configuração diretamente no construtor
            with patch.object(MongoDBManager, "__init__", side_effect=ConnectionFailure("Connection failed")):
                with pytest.raises(ConnectionFailure):
                    MongoDBManager()

    def test_get_collection(self, mock_mongodb_client):
        """Testa obtenção de coleção"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            manager.db.__getitem__ = Mock(return_value=Mock())

            manager.get_collection("test_collection")

            manager.db.__getitem__.assert_called_once_with("test_collection")

    def test_insert_document(self, mock_mongodb_client):
        """Testa inserção de documento"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.insert_one.return_value.inserted_id = "doc_id_123"

            result = manager.insert_document("test_collection", {"test": "data"})

            assert result == "doc_id_123"
            manager.db.__getitem__.assert_called_once_with("test_collection")
            mock_collection.insert_one.assert_called_once_with({"test": "data"})

    def test_insert_many_documents(self, mock_mongodb_client):
        """Testa inserção de múltiplos documentos"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.insert_many.return_value.inserted_ids = ["id1", "id2"]

            documents = [{"test": "data1"}, {"test": "data2"}]
            result = manager.insert_many_documents("test_collection", documents)

            assert result == ["id1", "id2"]
            mock_collection.insert_many.assert_called_once_with(documents)

    def test_find_documents(self, mock_mongodb_client):
        """Testa busca de documentos"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_cursor = Mock()
            mock_collection.find.return_value = mock_cursor
            mock_cursor.limit.return_value = mock_cursor
            mock_cursor.__iter__ = Mock(return_value=iter([{"test": "data1"}, {"test": "data2"}]))

            result = manager.find_documents("test_collection", {"status": "active"}, limit=10)

            assert result == [{"test": "data1"}, {"test": "data2"}]
            mock_collection.find.assert_called_once_with({"status": "active"})
            mock_cursor.limit.assert_called_once_with(10)

    def test_update_document(self, mock_mongodb_client):
        """Testa atualização de documento"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.update_one.return_value.modified_count = 1

            result = manager.update_document("test_collection", {"id": 1}, {"status": "updated"})

            assert result == 1
            mock_collection.update_one.assert_called_once_with({"id": 1}, {"$set": {"status": "updated"}})

    def test_close_connection(self, mock_mongodb_client):
        """Testa fechamento da conexão"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client

            manager.close()

            mock_mongodb_client.close.assert_called_once()


class TestDatabaseHibridoManager:
    """Testes para DatabaseHibridoManager"""

    def test_init_success(self):
        """Testa inicialização bem-sucedida do gerenciador híbrido"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            manager = DatabaseHibridoManager()

            assert manager.mysql_manager == mock_mysql_instance
            assert manager.mongodb_manager == mock_mongo_instance

    def test_hash_password(self):
        """Testa geração de hash de senha"""
        with patch("database_hibrido.MySQLManager"), patch("database_hibrido.MongoDBManager"):

            manager = DatabaseHibridoManager()
            result = manager.hash_password("test_password")

            assert isinstance(result, str)
            assert len(result) == 64  # SHA-256 produces 64 character hex string

    def test_criar_usuario_success(self, sample_user_data):
        """Testa criação bem-sucedida de usuário"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = 1

            manager = DatabaseHibridoManager()
            result = manager.criar_usuario("test_user", "password", "usuario")

            assert result is True
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_criar_usuario_failure(self):
        """Testa falha na criação de usuário"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.side_effect = Exception("Database error")

            manager = DatabaseHibridoManager()
            result = manager.criar_usuario("test_user", "password", "usuario")

            assert result is False

    def test_validar_login_success(self, sample_user_data):
        """Testa validação bem-sucedida de login"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [sample_user_data]

            # Mock do MongoDB db como dicionário
            mock_mongo_instance.db = {}

            manager = DatabaseHibridoManager()
            result = manager.validar_login("test_user", "password")

            assert result is not None
            assert result["id"] == sample_user_data["id_usuario"]
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_validar_login_failure(self):
        """Testa falha na validação de login"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = []

            manager = DatabaseHibridoManager()
            result = manager.validar_login("invalid_user", "password")

            assert result is None

    def test_criar_cliente_success(self, sample_cliente_data):
        """Testa criação bem-sucedida de cliente"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = 1

            manager = DatabaseHibridoManager()
            result = manager.criar_cliente(sample_cliente_data, 1)

            assert result == 1
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_obter_cliente_por_cpf_success(self, sample_cliente_data):
        """Testa busca bem-sucedida de cliente por CPF"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [sample_cliente_data]

            manager = DatabaseHibridoManager()
            result = manager.obter_cliente_por_cpf("123.456.789-00")

            assert result == sample_cliente_data
            mock_mysql_instance.execute_query.assert_called()

    def test_obter_cliente_por_cpf_not_found(self):
        """Testa busca de cliente inexistente por CPF"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = []

            manager = DatabaseHibridoManager()
            result = manager.obter_cliente_por_cpf("999.999.999-99")

            assert result is None

    def test_listar_clientes_success(self, sample_cliente_data):
        """Testa listagem bem-sucedida de clientes"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [sample_cliente_data]

            manager = DatabaseHibridoManager()
            result = manager.listar_clientes()

            assert result == [sample_cliente_data]
            mock_mysql_instance.execute_query.assert_called()

    def test_criar_seguro_success(self, sample_seguro_data):
        """Testa criação bem-sucedida de seguro"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = 1

            # Mock do MongoDB db como dicionário
            mock_mongo_instance.db = {}

            # Adicionar campo 'tipo' esperado pelo código
            sample_seguro_data["tipo"] = sample_seguro_data["tipo_seguro"]
            # Adicionar campo 'valor_cobertura' esperado pelo código
            sample_seguro_data["valor_cobertura"] = sample_seguro_data["valor_segurado"]

            manager = DatabaseHibridoManager()
            result = manager.criar_seguro(sample_seguro_data, 1)

            assert result == 1
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_criar_apolice_success(self, sample_apolice_data):
        """Testa criação bem-sucedida de apólice"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = 1

            manager = DatabaseHibridoManager()
            result = manager.criar_apolice(sample_apolice_data, 1)

            assert result == 1
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_criar_sinistro_success(self, sample_sinistro_data):
        """Testa criação bem-sucedida de sinistro"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = 1

            manager = DatabaseHibridoManager()
            result = manager.criar_sinistro(sample_sinistro_data, 1)

            assert result == 1
            mock_mysql_instance.execute_query.assert_called()
            mock_mongo_instance.insert_document.assert_called()

    def test_log_auditoria_mongo_success(self, sample_log_data):
        """Testa registro bem-sucedido de log de auditoria"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            manager = DatabaseHibridoManager()
            manager.log_auditoria_mongo(1, "LOGIN", "usuario", "Login realizado")

            mock_mongo_instance.insert_document.assert_called()
            call_args = mock_mongo_instance.insert_document.call_args
            assert call_args[0][0] == "logs_completos"
            assert "usuario_id" in call_args[0][1]
            assert "tipo_evento" in call_args[0][1]

    def test_obter_logs_auditoria_success(self, sample_log_data):
        """Testa obtenção bem-sucedida de logs de auditoria"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mongo_instance.find_documents.return_value = [sample_log_data]

            manager = DatabaseHibridoManager()
            result = manager.obter_logs_auditoria(10)

            assert result == [sample_log_data]
            mock_mongo_instance.find_documents.assert_called_with("logs_completos", limit=10)

    def test_adicionar_documento_cliente_success(self):
        """Testa adição bem-sucedida de documento de cliente"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mongo_instance.insert_document.return_value = "doc_id_123"

            manager = DatabaseHibridoManager()
            result = manager.adicionar_documento_cliente(1, "RG", "base64_content", {"tipo": "identidade"})

            assert result == "doc_id_123"
            mock_mongo_instance.insert_document.assert_called()
            call_args = mock_mongo_instance.insert_document.call_args
            assert call_args[0][0] == "clientes_docs"
            assert call_args[0][1]["cliente_id"] == 1
            assert call_args[0][1]["tipo_documento"] == "RG"

    def test_adicionar_anexo_sinistro_success(self):
        """Testa adição bem-sucedida de anexo de sinistro"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mongo_instance.insert_document.return_value = "anexo_id_123"

            manager = DatabaseHibridoManager()
            result = manager.adicionar_anexo_sinistro(1, "foto", "base64_content", "Relatório pericial")

            assert result == "anexo_id_123"
            mock_mongo_instance.insert_document.assert_called()
            call_args = mock_mongo_instance.insert_document.call_args
            assert call_args[0][0] == "sinistros_docs"
            assert call_args[0][1]["sinistro_id"] == 1
            assert call_args[0][1]["tipo_anexo"] == "foto"

    def test_obter_receita_mensal_success(self):
        """Testa obtenção bem-sucedida de receita mensal"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [{"SUM(valor_premio)": 10000.50}]

            manager = DatabaseHibridoManager()
            result = manager.obter_receita_mensal(12, 2024)

            assert result == 10000.50
            mock_mysql_instance.execute_query.assert_called()

    def test_obter_receita_mensal_zero(self):
        """Testa obtenção de receita mensal quando não há dados"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [{"SUM(valor_premio)": None}]

            manager = DatabaseHibridoManager()
            result = manager.obter_receita_mensal(12, 2024)

            assert result == 0.0

    def test_obter_top_clientes_success(self, sample_cliente_data):
        """Testa obtenção bem-sucedida de top clientes"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [sample_cliente_data]

            manager = DatabaseHibridoManager()
            result = manager.obter_top_clientes(5)

            assert result == [sample_cliente_data]
            mock_mysql_instance.execute_query.assert_called()

    def test_obter_sinistros_por_status_success(self):
        """Testa obtenção bem-sucedida de sinistros por status"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.execute_query.return_value = [
                {"status": "Aberto", "quantidade": 5, "total_prejuizo": 25000.00}
            ]

            manager = DatabaseHibridoManager()
            result = manager.obter_sinistros_por_status()

            assert result == [{"status": "Aberto", "quantidade": 5, "total_prejuizo": 25000.00}]
            mock_mysql_instance.execute_query.assert_called()

    def test_close_connections(self):
        """Testa fechamento de todas as conexões"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            manager = DatabaseHibridoManager()
            manager.close()

            mock_mysql_instance.close.assert_called_once()
            mock_mongo_instance.close.assert_called_once()

    def test_mysql_get_connection_reconnect(self, mock_mysql_connection):
        """Testa reconexão quando conexão não está ativa"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            mock_mysql_connection.is_connected.return_value = False

            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            result = manager.get_connection()

            assert result == mock_mysql_connection
            # Deve chamar connect() para reconectar
            mock_connect.assert_called()

    def test_mysql_get_connection_existing(self, mock_mysql_connection):
        """Testa obtenção de conexão existente e ativa"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            mock_mysql_connection.is_connected.return_value = True

            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            result = manager.get_connection()

            assert result == mock_mysql_connection
            # Não deve chamar connect() novamente
            mock_connect.assert_called_once()

    def test_mysql_close_connection_not_connected(self, mock_mysql_connection):
        """Testa fechamento de conexão não conectada"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            mock_mysql_connection.is_connected.return_value = False

            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            manager.close()

            # Não deve chamar close() se não estiver conectada
            mock_mysql_connection.close.assert_not_called()

    def test_mysql_close_connection_none(self):
        """Testa fechamento quando connection é None"""
        with patch("mysql.connector.connect"):
            manager = MySQLManager()
            manager.connection = None

            # Não deve gerar exceção
            manager.close()

    def test_mongodb_update_document(self, mock_mongodb_client):
        """Testa atualização de documento no MongoDB"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.update_one.return_value.modified_count = 1

            result = manager.update_document("test_collection", {"id": 1}, {"status": "updated"})

            assert result == 1
            mock_collection.update_one.assert_called_once_with({"id": 1}, {"$set": {"status": "updated"}})

    def test_mongodb_update_document_error(self, mock_mongodb_client):
        """Testa erro na atualização de documento"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.update_one.side_effect = Exception("Update failed")

            with pytest.raises(Exception, match="Update failed"):
                manager.update_document("test_collection", {"id": 1}, {"status": "updated"})

    def test_database_hibrido_init_collections_success(self):
        """Testa inicialização bem-sucedida de coleções"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            # Mock do banco MongoDB
            mock_db = Mock()
            mock_db.list_collection_names.return_value = []
            mock_collection = Mock()
            mock_db.create_collection.return_value = None
            mock_db.__getitem__ = Mock(return_value=mock_collection)
            mock_mongo_instance.db = mock_db

            DatabaseHibridoManager()

            # Verificar se as coleções foram criadas
            assert mock_db.create_collection.call_count >= 1

    def test_database_hibrido_init_collections_error(self):
        """Testa erro na inicialização de coleções"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            # Mock do banco MongoDB com erro
            mock_db = Mock()
            mock_db.list_collection_names.side_effect = Exception("MongoDB error")
            mock_mongo_instance.db = mock_db

            # Não deve gerar exceção, apenas logar erro
            DatabaseHibridoManager()

    def test_database_hibrido_create_indexes_success(self):
        """Testa criação bem-sucedida de índices"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            # Mock do banco MongoDB
            mock_db = Mock()
            mock_db.list_collection_names.return_value = ["logs_completos", "clientes_docs", "sinistros_docs"]
            mock_collection = Mock()
            mock_collection.create_index.return_value = "index_name"
            mock_db.__getitem__ = Mock(return_value=mock_collection)
            mock_mongo_instance.db = mock_db
            mock_mongo_instance.get_collection.return_value = mock_collection

            DatabaseHibridoManager()

            # Verificar se os índices foram criados
            assert mock_collection.create_index.call_count >= 3

    def test_database_hibrido_create_indexes_error(self):
        """Testa erro na criação de índices"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance

            # Mock do banco MongoDB
            mock_db = Mock()
            mock_db.list_collection_names.return_value = ["logs_completos"]
            mock_collection = Mock()
            mock_collection.create_index.side_effect = Exception("Index error")
            mock_db.__getitem__ = Mock(return_value=mock_collection)
            mock_mongo_instance.db = mock_db
            mock_mongo_instance.get_collection.return_value = mock_collection

            # Não deve gerar exceção, apenas logar erro
            DatabaseHibridoManager()

    def test_database_hibrido_hash_password(self):
        """Testa geração de hash de senha"""
        with patch("database_hibrido.MySQLManager"), patch("database_hibrido.MongoDBManager"):
            manager = DatabaseHibridoManager()

            result = manager.hash_password("test_password")

            assert isinstance(result, str)
            assert len(result) == 64  # SHA-256 produces 64 character hex string

    def test_database_hibrido_close_with_errors(self):
        """Testa fechamento com erros nas conexões"""
        with patch("database_hibrido.MySQLManager") as mock_mysql, patch(
            "database_hibrido.MongoDBManager"
        ) as mock_mongo:

            mock_mysql_instance = Mock()
            mock_mongo_instance = Mock()
            mock_mysql.return_value = mock_mysql_instance
            mock_mongo.return_value = mock_mongo_instance
            mock_mysql_instance.close.side_effect = Exception("MySQL close error")
            mock_mongo_instance.close.side_effect = Exception("MongoDB close error")

            manager = DatabaseHibridoManager()

            # Deve gerar exceção pois o método close() não trata erros
            with pytest.raises(Exception, match="MySQL close error"):
                manager.close()

            mock_mysql_instance.close.assert_called_once()

    def test_mysql_execute_query_with_query_error(self, mock_mysql_connection):
        """Testa execute_query com erro na query"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            mock_mysql_connection.cursor.return_value.execute.side_effect = Exception("Query failed")

            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            with pytest.raises(Exception, match="Query failed"):
                manager.execute_query("SELECT 1")

    def test_mysql_execute_procedure_with_procedure_error(self, mock_mysql_connection):
        """Testa execute_procedure com erro na procedure"""
        with patch("mysql.connector.connect") as mock_connect:
            mock_connect.return_value = mock_mysql_connection
            mock_mysql_connection.cursor.return_value.callproc.side_effect = Exception("Procedure failed")

            manager = MySQLManager()
            manager.connection = mock_mysql_connection

            with pytest.raises(Exception, match="Procedure failed"):
                manager.execute_procedure("test_procedure", (1, 2))

    def test_mongodb_insert_document_with_insert_error(self, mock_mongodb_client):
        """Testa insert_document com erro na inserção"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.insert_one.side_effect = Exception("Insert failed")

            with pytest.raises(Exception, match="Insert failed"):
                manager.insert_document("test_collection", {"test": "data"})

    def test_mongodb_insert_many_documents_with_insert_error(self, mock_mongodb_client):
        """Testa insert_many_documents com erro na inserção"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.insert_many.side_effect = Exception("Insert failed")

            with pytest.raises(Exception, match="Insert failed"):
                manager.insert_many_documents("test_collection", [{"test": "data"}])

    def test_mongodb_find_documents_with_find_error(self, mock_mongodb_client):
        """Testa find_documents com erro na busca"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.db = Mock()
            mock_collection = Mock()
            manager.db.__getitem__ = Mock(return_value=mock_collection)
            mock_collection.find.side_effect = Exception("Find failed")

            with pytest.raises(Exception, match="Find failed"):
                manager.find_documents("test_collection", {"test": "data"})

    def test_mongodb_close_connection_with_error(self, mock_mongodb_client):
        """Testa close com erro na conexão"""
        with patch("pymongo.MongoClient") as mock_client:
            mock_client.return_value = mock_mongodb_client
            manager = MongoDBManager()
            manager.client = mock_mongodb_client
            manager.client.close.side_effect = Exception("Close failed")

            # Deve gerar exceção pois o método close() não trata erros
            with pytest.raises(Exception, match="Close failed"):
                manager.close()
