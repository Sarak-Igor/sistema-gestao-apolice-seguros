#!/usr/bin/env python3
"""
Script para Forçar Atualização dos Dados no Sistema
"""

import random
from datetime import date, datetime

import mysql.connector
from pymongo import MongoClient


def forcar_atualizacao_completa():
    """Forçar atualização completa dos dados"""
    print("FORÇANDO ATUALIZAÇÃO COMPLETA DOS DADOS")
    print("=" * 60)

    try:
        # Conectar ao MySQL
        conn = mysql.connector.connect(host="localhost", user="root", password="123456", database="SOMPO_DB")
        cursor = conn.cursor()

        # 1. Adicionar mais clientes com dados bem visíveis
        print("1. Adicionando clientes com dados recentes...")
        clientes_novos = [
            ("João Silva Santos", "111.222.333-44", "joao.silva@email.com", "(11) 99999-1111"),
            ("Maria Oliveira Costa", "222.333.444-55", "maria.oliveira@email.com", "(11) 99999-2222"),
            ("Pedro Santos Lima", "333.444.555-66", "pedro.santos@email.com", "(11) 99999-3333"),
            ("Ana Paula Ferreira", "444.555.666-77", "ana.paula@email.com", "(11) 99999-4444"),
            ("Carlos Eduardo Silva", "555.666.777-88", "carlos.eduardo@email.com", "(11) 99999-5555"),
        ]

        for nome, cpf, email, telefone in clientes_novos:
            try:
                cursor.execute(
                    """
                    INSERT INTO cliente (nome, cpf, data_nasc, endereco, telefone, email)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """,
                    (nome, cpf, date(1990, 1, 1), "Rua Teste, 123, São Paulo-SP", telefone, email),
                )
                print(f"   Cliente adicionado: {nome}")
            except Exception as e:
                print(f"   Erro ao adicionar {nome}: {e}")

        # 2. Adicionar apólices com data de hoje (muito visíveis)
        print("\n2. Adicionando apólices com data de hoje...")
        cursor.execute("SELECT id_cliente FROM cliente ORDER BY id_cliente DESC LIMIT 5")
        clientes_ids = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT id_seguro FROM seguro LIMIT 3")
        seguros_ids = [row[0] for row in cursor.fetchall()]

        for i in range(10):
            try:
                cursor.execute(
                    """
                    INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro)
                    VALUES (CURDATE(), %s, 'Ativa', %s, %s)
                """,
                    (1500 + i * 100, clientes_ids[i % len(clientes_ids)], seguros_ids[i % len(seguros_ids)]),
                )
                print(f"   Apólice {i+1} adicionada com data de hoje")
            except Exception as e:
                print(f"   Erro ao adicionar apólice {i+1}: {e}")

        # 3. Adicionar sinistros com data de hoje
        print("\n3. Adicionar sinistros com data de hoje...")
        cursor.execute("SELECT id_apolice FROM apolice WHERE status = 'Ativa' ORDER BY id_apolice DESC LIMIT 5")
        apolices_ids = [row[0] for row in cursor.fetchall()]

        descricoes = [
            "Acidente de trânsito com danos materiais",
            "Furto de equipamentos eletrônicos",
            "Incêndio em residência por curto-circuito",
            "Roubo de veículo em via pública",
            "Danos causados por enchente",
        ]

        for i in range(5):
            try:
                cursor.execute(
                    """
                    INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice)
                    VALUES (CURDATE(), %s, 'Aberto', %s)
                """,
                    (descricoes[i], apolices_ids[i % len(apolices_ids)]),
                )
                print(f"   Sinistro {i+1} adicionado com data de hoje")
            except Exception as e:
                print(f"   Erro ao adicionar sinistro {i+1}: {e}")

        # 4. Adicionar logs de auditoria com data de hoje
        print("\n4. Adicionando logs de auditoria...")
        cursor.execute("SELECT id_usuario FROM Usuario LIMIT 3")
        usuarios_ids = [row[0] for row in cursor.fetchall()]

        operacoes = ["CADASTRO", "CONSULTA", "ATUALIZACAO", "LOGIN", "LOGOUT"]

        for i in range(20):
            try:
                cursor.execute(
                    """
                    INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, data_hora, observacoes)
                    VALUES (%s, %s, %s, %s, NOW(), %s)
                """,
                    (
                        usuarios_ids[i % len(usuarios_ids)],
                        operacoes[i % len(operacoes)],
                        "cliente",
                        clientes_ids[i % len(clientes_ids)],
                        f'Log de teste {i+1} - {datetime.now().strftime("%H:%M:%S")}',
                    ),
                )
                print(f"   Log {i+1} adicionado")
            except Exception as e:
                print(f"   Erro ao adicionar log {i+1}: {e}")

        conn.commit()
        cursor.close()
        conn.close()

        # 5. Adicionar logs no MongoDB
        print("\n5. Adicionando logs no MongoDB...")
        client = MongoClient("mongodb://localhost:27017/")
        db = client["somposeguros_mongo"]

        logs_mongo = []
        for i in range(30):
            log = {
                "usuario_id": random.randint(1, 10),
                "data_evento": datetime.now(),
                "tipo_evento": operacoes[i % len(operacoes)],
                "descricao": f'Log MongoDB de teste {i+1} - {datetime.now().strftime("%H:%M:%S")}',
                "ip_origem": f"192.168.1.{random.randint(100, 200)}",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "detalhes": {
                    "modulo": "TESTE",
                    "acao": operacoes[i % len(operacoes)],
                    "resultado": "SUCCESS",
                    "timestamp": datetime.now().isoformat(),
                },
            }
            logs_mongo.append(log)

        if logs_mongo:
            db.logs_completos.insert_many(logs_mongo)
            print(f"   {len(logs_mongo)} logs adicionados ao MongoDB")

        client.close()

        print("\n" + "=" * 60)
        print("ATUALIZAÇÃO FORÇADA CONCLUÍDA!")
        print("=" * 60)
        print("Agora feche e abra o sistema novamente.")
        print("Os dados devem aparecer com datas de hoje!")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"Erro durante atualização forçada: {e}")
        return False


if __name__ == "__main__":
    forcar_atualizacao_completa()
