#!/usr/bin/env python3
"""
Teste de Conexão Direto
"""

import mysql.connector
from mysql.connector import Error as MySQLError


def testar_mysql():
    """Testar conexão MySQL diretamente"""
    try:
        connection = mysql.connector.connect(
            host="localhost", port=3306, user="root", password="123456", database="SOMPO_DB", charset="utf8mb4"
        )

        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM cliente")
        result = cursor.fetchone()

        print(f"MySQL conectado! Clientes existentes: {result[0]}")

        cursor.close()
        connection.close()
        return True

    except MySQLError as e:
        print(f"Erro MySQL: {e}")
        return False


if __name__ == "__main__":
    print("Testando conexão MySQL...")
    testar_mysql()
