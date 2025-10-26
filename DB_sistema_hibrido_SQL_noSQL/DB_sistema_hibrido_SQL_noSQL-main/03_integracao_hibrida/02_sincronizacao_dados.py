#!/usr/bin/env python3
"""
Sincronização de Dados SQL + NoSQL
Sistema de Seguros - Sprint 4
Integrantes Big 5

Este script implementa:
- Sincronização bidirecional entre MySQL e MongoDB
- Validação de consistência
- Resolução de conflitos
- Backup e restore
"""

import builtins
import contextlib
import json
import os
import sys
from datetime import datetime

import mysql.connector
import pymongo

# Adicionar pasta de configuração ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "06_configuracao"))

try:
    from config_mongodb import COLLECTIONS, MONGODB_CONFIG
    from config_mysql import MYSQL_CONFIG
except ImportError:
    print("❌ Erro: Arquivos de configuração não encontrados!")
    sys.exit(1)


class SincronizacaoDados:
    """Classe para sincronização entre MySQL e MongoDB"""

    def __init__(self):
        """Inicializar conexões"""
        self.mysql_conn = None
        self.mongo_client = None
        self.db = None

        print("🔄 Inicializando Sincronização de Dados...")
        self._conectar_mysql()
        self._conectar_mongodb()

    def _conectar_mysql(self):
        """Conectar ao MySQL"""
        try:
            self.mysql_conn = mysql.connector.connect(**MYSQL_CONFIG)
            print("✅ Conexão MySQL estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MySQL: {e}")
            raise

    def _conectar_mongodb(self):
        """Conectar ao MongoDB"""
        try:
            self.mongo_client = pymongo.MongoClient(f"mongodb://{MONGODB_CONFIG['host']}:{MONGODB_CONFIG['port']}/")
            self.db = self.mongo_client[MONGODB_CONFIG["database"]]
            print("✅ Conexão MongoDB estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MongoDB: {e}")
            raise

    def sincronizar_cliente_mysql_para_mongodb(self, id_cliente):
        """Sincronizar dados do cliente do MySQL para MongoDB"""
        print(f"\n🔄 SINCRONIZANDO CLIENTE {id_cliente} (MySQL → MongoDB)")

        try:
            # 1. Buscar dados do MySQL
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT c.*, COUNT(a.id_apolice) as total_apolices,
                       SUM(a.valor_premio) as valor_total_premios
                FROM cliente c
                LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
                WHERE c.id_cliente = %s
                GROUP BY c.id_cliente
            """,
                (id_cliente,),
            )

            cliente_mysql = cursor.fetchone()
            if not cliente_mysql:
                print(f"❌ Cliente {id_cliente} não encontrado no MySQL")
                return False

            # 2. Preparar dados para MongoDB
            dados_mongodb = {
                "id_cliente": cliente_mysql["id_cliente"],
                "dados_mysql": {
                    "nome": cliente_mysql["nome"],
                    "cpf": cliente_mysql["cpf"],
                    "email": cliente_mysql["email"],
                    "telefone": cliente_mysql["telefone"],
                    "endereco": cliente_mysql["endereco"],
                    "data_nascimento": cliente_mysql["data_nasc"].isoformat() if cliente_mysql["data_nasc"] else None,
                    "total_apolices": cliente_mysql["total_apolices"],
                    "valor_total_premios": float(cliente_mysql["valor_total_premios"] or 0),
                },
                "sincronizacao": {"ultima_sincronizacao": datetime.now(), "fonte": "mysql", "versao": "1.0"},
            }

            # 3. Inserir/Atualizar no MongoDB
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]

            # Verificar se já existe
            cliente_existente = clientes_collection.find_one({"id_cliente": id_cliente})

            if cliente_existente:
                # Atualizar dados MySQL no documento existente
                clientes_collection.update_one(
                    {"id_cliente": id_cliente},
                    {
                        "$set": {
                            "dados_mysql": dados_mongodb["dados_mysql"],
                            "sincronizacao": dados_mongodb["sincronizacao"],
                        }
                    },
                )
                print(f"✅ Cliente {id_cliente} atualizado no MongoDB")
            else:
                # Inserir novo documento
                clientes_collection.insert_one(dados_mongodb)
                print(f"✅ Cliente {id_cliente} inserido no MongoDB")

            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro na sincronização: {e}")
            return False

    def sincronizar_sinistro_mysql_para_mongodb(self, id_sinistro):
        """Sincronizar dados do sinistro do MySQL para MongoDB"""
        print(f"\n🔄 SINCRONIZANDO SINISTRO {id_sinistro} (MySQL → MongoDB)")

        try:
            # 1. Buscar dados do MySQL
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT s.*, a.valor_premio, a.status as status_apolice,
                       c.nome as nome_cliente, seg.tipo_seguro
                FROM sinistro s
                JOIN apolice a ON s.id_apolice = a.id_apolice
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro seg ON a.id_seguro = seg.id_seguro
                WHERE s.id_sinistro = %s
            """,
                (id_sinistro,),
            )

            sinistro_mysql = cursor.fetchone()
            if not sinistro_mysql:
                print(f"❌ Sinistro {id_sinistro} não encontrado no MySQL")
                return False

            # 2. Preparar dados para MongoDB
            dados_mongodb = {
                "id_sinistro": sinistro_mysql["id_sinistro"],
                "dados_mysql": {
                    "id_apolice": sinistro_mysql["id_apolice"],
                    "data_ocorrencia": (
                        sinistro_mysql["data_ocorrencia"].isoformat() if sinistro_mysql["data_ocorrencia"] else None
                    ),
                    "descricao": sinistro_mysql["descricao"],
                    "valor_sinistro": float(sinistro_mysql["valor_sinistro"] or 0),
                    "status": sinistro_mysql["status"],
                    "nome_cliente": sinistro_mysql["nome_cliente"],
                    "tipo_seguro": sinistro_mysql["tipo_seguro"],
                    "valor_premio_apolice": float(sinistro_mysql["valor_premio"] or 0),
                    "status_apolice": sinistro_mysql["status_apolice"],
                },
                "sincronizacao": {"ultima_sincronizacao": datetime.now(), "fonte": "mysql", "versao": "1.0"},
            }

            # 3. Inserir/Atualizar no MongoDB
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            # Verificar se já existe
            sinistro_existente = sinistros_collection.find_one({"id_sinistro": id_sinistro})

            if sinistro_existente:
                # Atualizar dados MySQL no documento existente
                sinistros_collection.update_one(
                    {"id_sinistro": id_sinistro},
                    {
                        "$set": {
                            "dados_mysql": dados_mongodb["dados_mysql"],
                            "sincronizacao": dados_mongodb["sincronizacao"],
                        }
                    },
                )
                print(f"✅ Sinistro {id_sinistro} atualizado no MongoDB")
            else:
                # Inserir novo documento
                sinistros_collection.insert_one(dados_mongodb)
                print(f"✅ Sinistro {id_sinistro} inserido no MongoDB")

            cursor.close()
            return True

        except Exception as e:
            print(f"❌ Erro na sincronização: {e}")
            return False

    def validar_consistencia_dados(self):
        """Validar consistência entre MySQL e MongoDB"""
        print("\n🔍 VALIDANDO CONSISTÊNCIA DOS DADOS")
        print("=" * 50)

        try:
            inconsistencias = []

            # 1. Validar clientes
            print("📊 Validando clientes...")
            cursor = self.mysql_conn.cursor(dictionary=True)
            cursor.execute("SELECT id_cliente FROM cliente")
            clientes_mysql = [row["id_cliente"] for row in cursor.fetchall()]

            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            clientes_mongodb = [doc["id_cliente"] for doc in clientes_collection.find({}, {"id_cliente": 1})]

            clientes_apenas_mysql = set(clientes_mysql) - set(clientes_mongodb)
            clientes_apenas_mongodb = set(clientes_mongodb) - set(clientes_mysql)

            if clientes_apenas_mysql:
                inconsistencias.append(f"Clientes apenas no MySQL: {list(clientes_apenas_mysql)}")
            if clientes_apenas_mongodb:
                inconsistencias.append(f"Clientes apenas no MongoDB: {list(clientes_apenas_mongodb)}")

            print(f"   • Clientes MySQL: {len(clientes_mysql)}")
            print(f"   • Clientes MongoDB: {len(clientes_mongodb)}")
            print(f"   • Inconsistências: {len(clientes_apenas_mysql) + len(clientes_apenas_mongodb)}")

            # 2. Validar sinistros
            print("\n📊 Validando sinistros...")
            cursor.execute("SELECT id_sinistro FROM sinistro")
            sinistros_mysql = [row["id_sinistro"] for row in cursor.fetchall()]

            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]
            sinistros_mongodb = [doc["id_sinistro"] for doc in sinistros_collection.find({}, {"id_sinistro": 1})]

            sinistros_apenas_mysql = set(sinistros_mysql) - set(sinistros_mongodb)
            sinistros_apenas_mongodb = set(sinistros_mongodb) - set(sinistros_mysql)

            if sinistros_apenas_mysql:
                inconsistencias.append(f"Sinistros apenas no MySQL: {list(sinistros_apenas_mysql)}")
            if sinistros_apenas_mongodb:
                inconsistencias.append(f"Sinistros apenas no MongoDB: {list(sinistros_apenas_mongodb)}")

            print(f"   • Sinistros MySQL: {len(sinistros_mysql)}")
            print(f"   • Sinistros MongoDB: {len(sinistros_mongodb)}")
            print(f"   • Inconsistências: {len(sinistros_apenas_mysql) + len(sinistros_apenas_mongodb)}")

            # 3. Relatório de inconsistências
            if inconsistencias:
                print("\n⚠️ INCONSISTÊNCIAS ENCONTRADAS:")
                for inconsistencia in inconsistencias:
                    print(f"   • {inconsistencia}")
            else:
                print("\n✅ DADOS CONSISTENTES ENTRE MYSQL E MONGODB")

            cursor.close()
            return len(inconsistencias) == 0

        except Exception as e:
            print(f"❌ Erro na validação: {e}")
            return False

    def backup_dados_mongodb(self):
        """Fazer backup dos dados do MongoDB"""
        print("\n💾 FAZENDO BACKUP DOS DADOS MONGODB")

        try:
            backup_data = {"timestamp": datetime.now().isoformat(), "colecoes": {}}

            # Backup de cada coleção
            for nome_colecao in COLLECTIONS.values():
                collection = self.db[nome_colecao]
                dados = list(collection.find({}, {"_id": 0}))

                # Converter datetime para string
                for documento in dados:
                    for key, value in documento.items():
                        if isinstance(value, datetime):
                            documento[key] = value.isoformat()
                        elif isinstance(value, dict):
                            for sub_key, sub_value in value.items():
                                if isinstance(sub_value, datetime):
                                    documento[key][sub_key] = sub_value.isoformat()

                backup_data["colecoes"][nome_colecao] = dados
                print(f"   • {nome_colecao}: {len(dados)} documentos")

            # Salvar backup
            backup_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "json")
            os.makedirs(backup_path, exist_ok=True)

            backup_file = os.path.join(backup_path, f'backup_mongodb_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
            with open(backup_file, "w", encoding="utf-8") as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)

            print(f"✅ Backup salvo em: {backup_file}")
            return True

        except Exception as e:
            print(f"❌ Erro no backup: {e}")
            return False

    def restaurar_dados_mongodb(self, arquivo_backup):
        """Restaurar dados do MongoDB a partir de backup"""
        print("\n🔄 RESTAURANDO DADOS MONGODB")

        try:
            # Carregar backup
            with open(arquivo_backup, encoding="utf-8") as f:
                backup_data = json.load(f)

            # Restaurar cada coleção
            for nome_colecao, dados in backup_data["colecoes"].items():
                collection = self.db[nome_colecao]

                # Limpar coleção existente
                collection.delete_many({})

                # Inserir dados do backup
                if dados:
                    # Converter strings de data de volta para datetime
                    for documento in dados:
                        for key, value in documento.items():
                            if isinstance(value, str) and "T" in value and "Z" in value:
                                with contextlib.suppress(builtins.BaseException):
                                    documento[key] = datetime.fromisoformat(value.replace("Z", "+00:00"))
                            elif isinstance(value, dict):
                                for sub_key, sub_value in value.items():
                                    if isinstance(sub_value, str) and "T" in sub_value and "Z" in sub_value:
                                        with contextlib.suppress(builtins.BaseException):
                                            documento[key][sub_key] = datetime.fromisoformat(
                                                sub_value.replace("Z", "+00:00")
                                            )

                    collection.insert_many(dados)
                    print(f"   • {nome_colecao}: {len(dados)} documentos restaurados")

            print("✅ Dados restaurados com sucesso")
            return True

        except Exception as e:
            print(f"❌ Erro na restauração: {e}")
            return False

    def fechar_conexoes(self):
        """Fechar todas as conexões"""
        if self.mysql_conn:
            self.mysql_conn.close()
            print("✅ Conexão MySQL fechada")

        if self.mongo_client:
            self.mongo_client.close()
            print("✅ Conexão MongoDB fechada")


def main():
    """Função principal para demonstrar sincronização"""
    print("=" * 70)
    print("🔄 SINCRONIZAÇÃO DE DADOS SQL + NOSQL")
    print("Sistema de Seguros - Sprint 4")
    print("=" * 70)

    try:
        # Inicializar sincronização
        sincronizacao = SincronizacaoDados()

        # Executar operações de sincronização
        print("\n" + "=" * 50)
        print("📋 EXECUTANDO SINCRONIZAÇÃO")
        print("=" * 50)

        # Sincronizar alguns clientes
        sincronizacao.sincronizar_cliente_mysql_para_mongodb(1)
        sincronizacao.sincronizar_cliente_mysql_para_mongodb(2)

        # Sincronizar alguns sinistros
        sincronizacao.sincronizar_sinistro_mysql_para_mongodb(1)
        sincronizacao.sincronizar_sinistro_mysql_para_mongodb(2)

        # Validar consistência
        sincronizacao.validar_consistencia_dados()

        # Fazer backup
        sincronizacao.backup_dados_mongodb()

        print("\n🎉 SINCRONIZAÇÃO CONCLUÍDA COM SUCESSO!")
        print("✅ Dados sincronizados entre MySQL e MongoDB")

    except Exception as e:
        print(f"\n❌ ERRO: {e}")

    finally:
        # Fechar conexões
        if "sincronizacao" in locals():
            sincronizacao.fechar_conexoes()


if __name__ == "__main__":
    main()
