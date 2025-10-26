#!/usr/bin/env python3
"""
Script Rápido para Popular Dados Adicionais
"""

import random
from datetime import date, datetime, timedelta
from decimal import Decimal

import mysql.connector
from pymongo import MongoClient


def conectar_mysql():
    """Conectar ao MySQL"""
    return mysql.connector.connect(
        host="localhost", port=3306, user="root", password="123456", database="SOMPO_DB", charset="utf8mb4"
    )


def conectar_mongodb():
    """Conectar ao MongoDB"""
    client = MongoClient("mongodb://localhost:27017/")
    return client["somposeguros_mongo"]


def popular_clientes_adicionais():
    """Adicionar mais clientes"""
    print("Adicionando clientes...")

    nomes = [
        "Ana Beatriz Silva",
        "Carlos Eduardo Santos",
        "Fernanda Lima Costa",
        "Gabriel Oliveira",
        "Isabela Rodrigues",
        "João Pedro Almeida",
        "Larissa Ferreira",
        "Marcos Antonio Souza",
        "Natália Barbosa",
        "Paulo Roberto Lima",
        "Rafaela Martins",
        "Sérgio Carlos Silva",
    ]

    connection = conectar_mysql()
    cursor = connection.cursor()

    for _i, nome in enumerate(nomes):
        cpf = (
            f"{random.randint(100, 999)}.{random.randint(100, 999)}.{random.randint(100, 999)}-{random.randint(10, 99)}"
        )
        email = f"{nome.split()[0].lower()}@email.com"
        telefone = f"(11) 9{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
        endereco = f"Rua {nome.split()[0]}, {random.randint(100, 9999)}, São Paulo-SP"
        data_nasc = date(1980 + random.randint(0, 30), random.randint(1, 12), random.randint(1, 28))

        try:
            cursor.execute(
                """
                INSERT INTO cliente (nome, cpf, data_nasc, endereco, telefone, email)
                VALUES (%s, %s, %s, %s, %s, %s)
            """,
                (nome, cpf, email, telefone, endereco, data_nasc),
            )
            print(f"Cliente adicionado: {nome}")
        except Exception as e:
            print(f"Erro ao adicionar {nome}: {e}")

    connection.commit()
    cursor.close()
    connection.close()


def popular_apolices_adicionais():
    """Adicionar mais apólices"""
    print("Adicionando apólices...")

    connection = conectar_mysql()
    cursor = connection.cursor()

    # Buscar clientes e seguros existentes
    cursor.execute("SELECT id_cliente FROM cliente")
    clientes = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT id_seguro FROM seguro")
    seguros = [row[0] for row in cursor.fetchall()]

    if not clientes or not seguros:
        print("Não há clientes ou seguros suficientes")
        return

    for i in range(20):  # Adicionar 20 apólices
        cliente_id = random.choice(clientes)
        seguro_id = random.choice(seguros)
        valor_premio = Decimal(str(random.randint(500, 5000)))
        data_emissao = date.today() - timedelta(days=random.randint(1, 365))
        status = random.choice(["Ativa", "Ativa", "Ativa", "Suspensa", "Cancelada"])

        try:
            cursor.execute(
                """
                INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro)
                VALUES (%s, %s, %s, %s, %s)
            """,
                (data_emissao, valor_premio, status, cliente_id, seguro_id),
            )
            print(f"Apólice {i+1} adicionada")
        except Exception as e:
            print(f"Erro ao adicionar apólice {i+1}: {e}")

    connection.commit()
    cursor.close()
    connection.close()


def popular_sinistros_adicionais():
    """Adicionar mais sinistros"""
    print("Adicionando sinistros...")

    connection = conectar_mysql()
    cursor = connection.cursor()

    # Buscar apólices ativas
    cursor.execute("SELECT id_apolice FROM apolice WHERE status = 'Ativa'")
    apolices = [row[0] for row in cursor.fetchall()]

    if not apolices:
        print("Não há apólices ativas")
        return

    descricoes = [
        "Acidente de trânsito com danos materiais",
        "Furto de equipamentos eletrônicos",
        "Incêndio em residência por curto-circuito",
        "Roubo de veículo em via pública",
        "Danos causados por enchente",
        "Acidente pessoal durante viagem",
        "Furto de documentos pessoais",
        "Danos por granizo no veículo",
    ]

    for i in range(15):  # Adicionar 15 sinistros
        apolice_id = random.choice(apolices)
        descricao = random.choice(descricoes)
        data_ocorrencia = date.today() - timedelta(days=random.randint(1, 180))
        status = random.choice(["Aberto", "Em análise", "Aprovado", "Negado"])

        try:
            cursor.execute(
                """
                INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice)
                VALUES (%s, %s, %s, %s)
            """,
                (data_ocorrencia, descricao, status, apolice_id),
            )
            print(f"Sinistro {i+1} adicionado")
        except Exception as e:
            print(f"Erro ao adicionar sinistro {i+1}: {e}")

    connection.commit()
    cursor.close()
    connection.close()


def popular_logs_mongodb():
    """Adicionar logs no MongoDB"""
    print("Adicionando logs no MongoDB...")

    db = conectar_mongodb()

    logs = []
    operacoes = ["LOGIN", "LOGOUT", "CONSULTA", "CADASTRO", "ATUALIZACAO"]

    for i in range(50):
        log = {
            "usuario_id": random.randint(1, 10),
            "data_evento": datetime.now() - timedelta(days=random.randint(1, 30)),
            "tipo_evento": random.choice(operacoes),
            "descricao": f"Evento de sistema {i+1}",
            "ip_origem": f"192.168.1.{random.randint(100, 200)}",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "detalhes": {
                "modulo": random.choice(["CLIENTES", "APOLICES", "SINISTROS"]),
                "acao": random.choice(operacoes),
                "resultado": "SUCCESS",
            },
            "timestamp": datetime.now().isoformat(),
        }
        logs.append(log)

    if logs:
        db.logs_completos.insert_many(logs)
        print(f"{len(logs)} logs adicionados ao MongoDB")


def main():
    """Função principal"""
    print("=" * 70)
    print("POPULANDO DADOS ADICIONAIS")
    print("=" * 70)

    try:
        popular_clientes_adicionais()
        popular_apolices_adicionais()
        popular_sinistros_adicionais()
        popular_logs_mongodb()

        print("=" * 70)
        print("POPULAÇÃO CONCLUÍDA!")
        print("Agora você deve ver mais dados no sistema!")
        print("=" * 70)

    except Exception as e:
        print(f"Erro: {e}")


if __name__ == "__main__":
    main()
