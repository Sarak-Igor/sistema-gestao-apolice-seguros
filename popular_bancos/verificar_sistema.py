#!/usr/bin/env python3
"""
Script para Verificar e Forçar Atualização do Sistema
"""

import os
import sys

import mysql.connector
from mysql.connector import Error as MySQLError
from pymongo import MongoClient

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def verificar_mysql():
    """Verificar dados no MySQL"""
    print("=" * 50)
    print("VERIFICANDO MYSQL")
    print("=" * 50)

    try:
        conn = mysql.connector.connect(host="localhost", user="root", password="123456", database="SOMPO_DB")
        cursor = conn.cursor(dictionary=True)

        # Verificar clientes
        cursor.execute("SELECT COUNT(*) as total FROM cliente")
        clientes = cursor.fetchone()["total"]
        print(f"Clientes: {clientes}")

        # Verificar apólices
        cursor.execute("SELECT COUNT(*) as total FROM apolice")
        apolices = cursor.fetchone()["total"]
        print(f"Apólices: {apolices}")

        # Verificar sinistros
        cursor.execute("SELECT COUNT(*) as total FROM sinistro")
        sinistros = cursor.fetchone()["total"]
        print(f"Sinistros: {sinistros}")

        # Mostrar algumas apólices
        cursor.execute(
            "SELECT id_apolice, data_emissao, valor_premio, status FROM apolice ORDER BY id_apolice DESC LIMIT 5"
        )
        apolices_recentes = cursor.fetchall()
        print("\nApólices mais recentes:")
        for ap in apolices_recentes:
            print(
                f"  ID: {ap['id_apolice']}, Data: {ap['data_emissao']}, Valor: R$ {ap['valor_premio']}, Status: {ap['status']}"
            )

        # Mostrar alguns sinistros
        cursor.execute(
            "SELECT id_sinistro, data_ocorrencia, descricao, status FROM sinistro ORDER BY id_sinistro DESC LIMIT 5"
        )
        sinistros_recentes = cursor.fetchall()
        print("\nSinistros mais recentes:")
        for sin in sinistros_recentes:
            print(f"  ID: {sin['id_sinistro']}, Data: {sin['data_ocorrencia']}, Status: {sin['status']}")
            print(f"    Descrição: {sin['descricao'][:50]}...")

        cursor.close()
        conn.close()
        return True

    except MySQLError as e:
        print(f"Erro MySQL: {e}")
        return False


def verificar_mongodb():
    """Verificar dados no MongoDB"""
    print("\n" + "=" * 50)
    print("VERIFICANDO MONGODB")
    print("=" * 50)

    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["somposeguros_mongo"]

        # Verificar logs
        logs_count = db.logs_completos.count_documents({})
        print(f"Logs completos: {logs_count}")

        # Verificar documentos de clientes
        clientes_docs_count = db.clientes_docs.count_documents({})
        print(f"Documentos de clientes: {clientes_docs_count}")

        # Verificar documentos de sinistros
        sinistros_docs_count = db.sinistros_docs.count_documents({})
        print(f"Documentos de sinistros: {sinistros_docs_count}")

        # Mostrar alguns logs recentes
        logs_recentes = list(db.logs_completos.find().sort("data_evento", -1).limit(3))
        print("\nLogs mais recentes:")
        for log in logs_recentes:
            print(f"  Data: {log['data_evento']}, Usuário: {log['usuario_id']}, Operação: {log['tipo_evento']}")

        client.close()
        return True

    except Exception as e:
        print(f"Erro MongoDB: {e}")
        return False


def testar_sistema_hibrido():
    """Testar o sistema híbrido"""
    print("\n" + "=" * 50)
    print("TESTANDO SISTEMA HÍBRIDO")
    print("=" * 50)

    try:
        from database_hibrido import DatabaseHibridoManager

        db_manager = DatabaseHibridoManager()

        # Testar listagem de clientes
        print("Testando listagem de clientes...")
        clientes = db_manager.listar_clientes()
        print(f"Clientes encontrados pelo sistema: {len(clientes)}")

        if clientes:
            print("Primeiros 3 clientes:")
            for i, cliente in enumerate(clientes[:3]):
                print(f"  {i+1}. {cliente['nome']} - {cliente['email']}")

        # Testar logs de auditoria
        print("\nTestando logs de auditoria...")
        logs = db_manager.obter_logs_auditoria(5)
        print(f"Logs encontrados pelo sistema: {len(logs)}")

        if logs:
            print("Primeiros 3 logs:")
            for i, log in enumerate(logs[:3]):
                print(f"  {i+1}. {log.get('data_evento', 'N/A')} - {log.get('tipo_evento', 'N/A')}")

        db_manager.close()
        return True

    except Exception as e:
        print(f"Erro no sistema híbrido: {e}")
        return False


def forcar_atualizacao():
    """Forçar atualização dos dados"""
    print("\n" + "=" * 50)
    print("FORÇANDO ATUALIZAÇÃO")
    print("=" * 50)

    try:
        # Adicionar mais dados para garantir que apareçam
        conn = mysql.connector.connect(host="localhost", user="root", password="123456", database="SOMPO_DB")
        cursor = conn.cursor()

        # Adicionar mais apólices com dados mais recentes
        cursor.execute("SELECT id_cliente FROM cliente LIMIT 3")
        clientes = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT id_seguro FROM seguro LIMIT 3")
        seguros = [row[0] for row in cursor.fetchall()]

        if clientes and seguros:
            for i in range(5):
                cursor.execute(
                    """
                    INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro)
                    VALUES (CURDATE(), %s, 'Ativa', %s, %s)
                """,
                    (1000 + i * 100, clientes[i % len(clientes)], seguros[i % len(seguros)]),
                )
                print(f"Apólice {i+1} adicionada com data de hoje")

        conn.commit()
        cursor.close()
        conn.close()

        print("Dados atualizados com sucesso!")
        return True

    except Exception as e:
        print(f"Erro ao forçar atualização: {e}")
        return False


def main():
    """Função principal"""
    print("DIAGNÓSTICO DO SISTEMA DE SEGUROS")
    print("=" * 70)

    # 1. Verificar MySQL
    mysql_ok = verificar_mysql()

    # 2. Verificar MongoDB
    mongodb_ok = verificar_mongodb()

    # 3. Testar sistema híbrido
    sistema_ok = testar_sistema_hibrido()

    # 4. Forçar atualização se necessário
    if mysql_ok and not sistema_ok:
        forcar_atualizacao()

    print("\n" + "=" * 70)
    if mysql_ok and mongodb_ok:
        print("DIAGNÓSTICO CONCLUÍDO!")
        print("Os dados estão no banco. Se não aparecem no sistema:")
        print("1. Feche e abra o sistema novamente")
        print("2. Clique em 'Atualizar Lista' em cada seção")
        print("3. Verifique se não há erros no console do sistema")
    else:
        print("PROBLEMAS ENCONTRADOS!")
        print("Verifique as conexões com os bancos de dados.")
    print("=" * 70)


if __name__ == "__main__":
    main()
