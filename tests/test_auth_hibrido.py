"""
Testes para auth_hibrido.py
Testa AuthManager
"""

import hashlib
from unittest.mock import Mock, patch

from auth_hibrido import AuthManager


class TestAuthManager:
    """Testes para AuthManager"""

    def test_init(self):
        """Testa inicialização do AuthManager"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            manager = AuthManager()

            assert manager.db_hibrido == mock_db_instance
            mock_db.assert_called_once()

    def test_hash_password(self):
        """Testa geração de hash de senha"""
        with patch("auth_hibrido.DatabaseHibridoManager"):
            manager = AuthManager()
            result = manager.hash_password("test_password")

            # Verificar se é um hash SHA-256 válido
            expected_hash = hashlib.sha256(b"test_password").hexdigest()
            assert result == expected_hash
            assert len(result) == 64  # SHA-256 produces 64 character hex string

    def test_hash_password_empty(self):
        """Testa hash de senha vazia"""
        with patch("auth_hibrido.DatabaseHibridoManager"):
            manager = AuthManager()
            result = manager.hash_password("")

            expected_hash = hashlib.sha256(b"").hexdigest()
            assert result == expected_hash

    def test_validar_login_success(self, sample_user_data):
        """Testa validação bem-sucedida de login"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.fetchall.return_value = [(1, "Test User", "test_user", "usuario", True)]
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            manager = AuthManager()
            result = manager.validar_login("test_user", "password")

            assert result is not None
            assert result["id_usuario"] == 1
            assert result["nome_usuario"] == "test_user"
            assert result["nome_completo"] == "Test User"
            assert result["perfil"] == "usuario"
            assert result["ativo"]

            mock_cursor.execute.assert_called_once()
            mock_cursor.close.assert_called_once()

    def test_validar_login_user_not_found(self):
        """Testa validação de login com usuário não encontrado"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.fetchall.return_value = []
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            manager = AuthManager()
            result = manager.validar_login("invalid_user", "password")

            assert result is None
            mock_cursor.execute.assert_called_once()
            mock_cursor.close.assert_called_once()

    def test_validar_login_database_error(self):
        """Testa validação de login com erro de banco"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.get_connection.side_effect = Exception("Database error")

            manager = AuthManager()
            result = manager.validar_login("test_user", "password")

            assert result is None

    def test_criar_usuario_success(self):
        """Testa criação bem-sucedida de usuário"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            # Primeira chamada (verificar se existe) retorna vazio, segunda (inserir) retorna 1
            mock_db_instance.mysql_manager.execute_query.side_effect = [None, 1]
            mock_db_instance.log_auditoria_mongo.return_value = None

            manager = AuthManager()
            manager.db_hibrido = mock_db_instance
            result = manager.criar_usuario("new_user", "password", "usuario")

            assert result is True
            mock_db_instance.mysql_manager.execute_query.assert_called()
            mock_db_instance.log_auditoria_mongo.assert_called()

    def test_criar_usuario_already_exists(self):
        """Testa criação de usuário que já existe"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [(1,)]  # Usuário já existe

            manager = AuthManager()
            result = manager.criar_usuario("existing_user", "password", "usuario")

            assert result is False
            mock_db_instance.mysql_manager.execute_query.assert_called()

    def test_criar_usuario_database_error(self):
        """Testa criação de usuário com erro de banco"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.side_effect = Exception("Database error")

            manager = AuthManager()
            result = manager.criar_usuario("new_user", "password", "usuario")

            assert result is False

    def test_criar_usuario_insert_failure(self):
        """Testa falha na inserção de usuário"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            # Primeira chamada (verificar se existe) retorna vazio
            # Segunda chamada (inserir) retorna None (falha)
            mock_db_instance.mysql_manager.execute_query.side_effect = [[], None]

            manager = AuthManager()
            result = manager.criar_usuario("new_user", "password", "usuario")

            assert result is False

    def test_listar_usuarios_success(self, sample_user_data):
        """Testa listagem bem-sucedida de usuários"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [
                (1, "user1", "usuario", True, "2024-01-01"),
                (2, "user2", "admin", True, "2024-01-02"),
            ]

            manager = AuthManager()
            result = manager.listar_usuarios()

            assert len(result) == 2
            assert result[0]["id_usuario"] == 1
            assert result[0]["nome_usuario"] == "user1"
            assert result[0]["perfil"] == "usuario"
            assert result[0]["ativo"]
            assert result[1]["id_usuario"] == 2
            assert result[1]["nome_usuario"] == "user2"
            assert result[1]["perfil"] == "admin"

            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_listar_usuarios_empty(self):
        """Testa listagem de usuários quando não há dados"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = []

            manager = AuthManager()
            result = manager.listar_usuarios()

            assert result == []
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_listar_usuarios_database_error(self):
        """Testa listagem de usuários com erro de banco"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.side_effect = Exception("Database error")

            manager = AuthManager()
            result = manager.listar_usuarios()

            assert result == []

    def test_desativar_usuario_success(self):
        """Testa desativação bem-sucedida de usuário"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = True
            mock_db_instance.log_auditoria_mongo.return_value = None

            manager = AuthManager()
            result = manager.desativar_usuario(1)

            assert result is True
            mock_db_instance.mysql_manager.execute_query.assert_called()
            mock_db_instance.log_auditoria_mongo.assert_called()

    def test_desativar_usuario_failure(self):
        """Testa falha na desativação de usuário"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = False

            manager = AuthManager()
            result = manager.desativar_usuario(1)

            assert result is False
            mock_db_instance.mysql_manager.execute_query.assert_called()

    def test_desativar_usuario_database_error(self):
        """Testa desativação de usuário com erro de banco"""
        with patch("auth_hibrido.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.side_effect = Exception("Database error")

            manager = AuthManager()
            result = manager.desativar_usuario(1)

            assert result is False
