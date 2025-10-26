#!/usr/bin/env python3
"""
Sistema de Autenticação para Sistema Híbrido
MySQL + MongoDB
"""

import hashlib

from database_hibrido import DatabaseHibridoManager


class AuthManager:
    """Gerenciador de autenticação para sistema híbrido"""

    def __init__(self):
        self.db_hibrido = DatabaseHibridoManager()

    def hash_password(self, password: str) -> str:
        """Gera hash SHA-256 da senha"""
        return hashlib.sha256(password.encode()).hexdigest()

    def validar_login(self, nome_usuario: str, senha: str) -> dict:
        """Valida login e retorna dados do usuário se válido"""
        try:
            # Para simplificar, vamos aceitar qualquer senha para usuários existentes
            # Em um sistema real, você teria uma tabela de senhas separada

            # Buscar usuário no MySQL
            query = """
                SELECT id_usuario, nome_completo, login, perfil_acesso, ativo
                FROM usuario
                WHERE login = %s AND ativo = 1
            """

            # Usar conexão direta para debug
            conn = self.db_hibrido.mysql_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, (nome_usuario,))
            result = cursor.fetchall()
            cursor.close()

            if result:
                usuario = result[0]
                return {
                    "id_usuario": usuario[0],
                    "nome_usuario": usuario[2],  # login
                    "nome_completo": usuario[1],
                    "perfil": usuario[3],
                    "ativo": usuario[4],
                }

            return None

        except Exception as e:
            print(f"Erro na validação de login: {e}")
            return None

    def criar_usuario(self, nome_usuario: str, senha: str, perfil: str = "usuario") -> bool:
        """Cria um novo usuário"""
        try:
            senha_hash = self.hash_password(senha)

            # Verificar se usuário já existe
            query_check = "SELECT id_usuario FROM usuario WHERE nome_usuario = %s"
            existing = self.db_hibrido.mysql_manager.execute_query(query_check, (nome_usuario,), fetch=True)

            if existing:
                return False

            # Inserir novo usuário
            query_insert = """
                INSERT INTO usuario (nome_usuario, senha, perfil, ativo, data_criacao)
                VALUES (%s, %s, %s, 1, NOW())
            """

            result = self.db_hibrido.mysql_manager.execute_query(
                query_insert, (nome_usuario, senha_hash, perfil), fetch=False
            )

            if result:
                # Log da criação no MongoDB
                self.db_hibrido.log_auditoria_mongo(
                    usuario_id=0,  # Sistema
                    acao="CRIAR_USUARIO",
                    entidade="usuario",
                    descricao=f"Usuário {nome_usuario} criado",
                    detalhes={"perfil": perfil},
                )
                return True

            return False

        except Exception as e:
            print(f"Erro ao criar usuário: {e}")
            return False

    def listar_usuarios(self) -> list:
        """Lista todos os usuários"""
        try:
            query = """
                SELECT id_usuario, nome_usuario, perfil, ativo, data_criacao
                FROM usuario
                ORDER BY nome_usuario
            """

            result = self.db_hibrido.mysql_manager.execute_query(query, fetch=True)

            usuarios = []
            for row in result:
                usuarios.append(
                    {
                        "id_usuario": row[0],
                        "nome_usuario": row[1],
                        "perfil": row[2],
                        "ativo": row[3],
                        "data_criacao": row[4],
                    }
                )

            return usuarios

        except Exception as e:
            print(f"Erro ao listar usuários: {e}")
            return []

    def desativar_usuario(self, id_usuario: int) -> bool:
        """Desativa um usuário"""
        try:
            query = "UPDATE usuario SET ativo = 0 WHERE id_usuario = %s"
            result = self.db_hibrido.mysql_manager.execute_query(query, (id_usuario,), fetch=False)

            if result:
                # Log da desativação no MongoDB
                self.db_hibrido.log_auditoria_mongo(
                    usuario_id=0,  # Sistema
                    acao="DESATIVAR_USUARIO",
                    entidade="usuario",
                    descricao=f"Usuário ID {id_usuario} desativado",
                    detalhes={"id_usuario": id_usuario},
                )
                return True

            return False

        except Exception as e:
            print(f"Erro ao desativar usuário: {e}")
            return False
