#!/usr/bin/env python3
"""
Verificador de Ambiente
Sistema Híbrido de Seguros - Sprint 4
Verifica se todas as dependências estão instaladas
"""

import importlib
import sys
from datetime import datetime


class VerificadorAmbiente:
    """Classe para verificar ambiente de desenvolvimento"""

    def __init__(self):
        """Inicializar verificador"""
        self.erros = []
        self.avisos = []
        self.sucessos = []

    def verificar_python(self):
        """Verificar versão do Python"""
        print("🐍 Verificando Python...")

        versao = sys.version_info
        if versao.major >= 3 and versao.minor >= 8:
            self.sucessos.append(f"Python {versao.major}.{versao.minor}.{versao.micro} ✅")
        else:
            self.erros.append(f"Python {versao.major}.{versao.minor}.{versao.micro} - Requer Python 3.8+ ❌")

    def verificar_dependencias_python(self):
        """Verificar dependências Python"""
        print("📦 Verificando dependências Python...")

        dependencias = ["pymongo", "mysql.connector", "pandas", "matplotlib", "pytest"]

        for dep in dependencias:
            try:
                importlib.import_module(dep)
                self.sucessos.append(f"{dep} ✅")
            except ImportError:
                self.erros.append(f"{dep} não instalado ❌")

    def verificar_mysql(self):
        """Verificar MySQL"""
        print("🗄️ Verificando MySQL...")

        try:
            import mysql.connector

            # Tentar conectar
            conn = mysql.connector.connect(host="localhost", user="root", password="", database="mysql")
            conn.close()
            self.sucessos.append("MySQL conectado ✅")

        except mysql.connector.Error as e:
            if "Access denied" in str(e):
                self.avisos.append("MySQL rodando, mas credenciais incorretas ⚠️")
            else:
                self.erros.append(f"MySQL não acessível: {e} ❌")
        except Exception as e:
            self.erros.append(f"Erro MySQL: {e} ❌")

    def verificar_mongodb(self):
        """Verificar MongoDB"""
        print("📊 Verificando MongoDB...")

        try:
            from pymongo import MongoClient

            # Tentar conectar
            client = MongoClient("localhost", 27017, serverSelectionTimeoutMS=2000)
            client.admin.command("ismaster")
            client.close()
            self.sucessos.append("MongoDB conectado ✅")

        except Exception as e:
            self.erros.append(f"MongoDB não acessível: {e} ❌")

    def verificar_arquivos_projeto(self):
        """Verificar arquivos do projeto"""
        print("📁 Verificando arquivos do projeto...")

        arquivos_necessarios = [
            "01_sql_database/Banco Challenge.sql",
            "02_nosql_database/01_script_mongodb_integracao.py",
            "03_integracao_hibrida/01_consultas_hibridas.py",
            "05_configuracao/requirements.txt",
            "05_configuracao/config_mysql.py",
            "05_configuracao/config_mongodb.py",
        ]

        import os

        for arquivo in arquivos_necessarios:
            if os.path.exists(arquivo):
                self.sucessos.append(f"{arquivo} ✅")
            else:
                self.erros.append(f"{arquivo} não encontrado ❌")

    def verificar_permissoes(self):
        """Verificar permissões de escrita"""
        print("🔐 Verificando permissões...")

        import os

        try:
            # Testar escrita na pasta atual
            with open("teste_permissao.tmp", "w") as f:
                f.write("teste")
            os.remove("teste_permissao.tmp")
            self.sucessos.append("Permissões de escrita ✅")
        except Exception as e:
            self.erros.append(f"Sem permissão de escrita: {e} ❌")

    def gerar_relatorio(self):
        """Gerar relatório de verificação"""
        print("\n" + "=" * 70)
        print("📊 RELATÓRIO DE VERIFICAÇÃO DO AMBIENTE")
        print("=" * 70)
        print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Python: {sys.version}")
        print(f"Plataforma: {sys.platform}")

        print(f"\n✅ SUCESSOS ({len(self.sucessos)}):")
        for sucesso in self.sucessos:
            print(f"   • {sucesso}")

        if self.avisos:
            print(f"\n⚠️ AVISOS ({len(self.avisos)}):")
            for aviso in self.avisos:
                print(f"   • {aviso}")

        if self.erros:
            print(f"\n❌ ERROS ({len(self.erros)}):")
            for erro in self.erros:
                print(f"   • {erro}")

        print("\n" + "=" * 70)

        if not self.erros:
            print("🎉 AMBIENTE PRONTO PARA EXECUÇÃO!")
            print("✅ Todas as dependências estão instaladas")
            print("✅ Todos os serviços estão rodando")
            print("✅ Projeto pode ser executado")
        else:
            print("⚠️ AMBIENTE PRECISA DE AJUSTES")
            print("❌ Corrija os erros acima antes de continuar")

        return len(self.erros) == 0

    def executar_verificacao_completa(self):
        """Executar todas as verificações"""
        print("🔍 INICIANDO VERIFICAÇÃO DO AMBIENTE")
        print("=" * 70)

        self.verificar_python()
        self.verificar_dependencias_python()
        self.verificar_mysql()
        self.verificar_mongodb()
        self.verificar_arquivos_projeto()
        self.verificar_permissoes()

        return self.gerar_relatorio()


def main():
    """Função principal"""
    print("🔍 VERIFICADOR DE AMBIENTE - SISTEMA HÍBRIDO DE SEGUROS")
    print("Sprint 4 - Integrantes Big 5")
    print("=" * 70)

    try:
        verificador = VerificadorAmbiente()
        ambiente_ok = verificador.executar_verificacao_completa()

        if ambiente_ok:
            print("\n🚀 PRÓXIMOS PASSOS:")
            print("1. Execute: python 02_nosql_database/01_script_mongodb_integracao.py")
            print("2. Execute: python 02_nosql_database/02_operacoes_crud.py")
            print("3. Execute: python 03_integracao_hibrida/01_consultas_hibridas.py")
        else:
            print("\n🔧 CORREÇÕES NECESSÁRIAS:")
            print("1. Instale dependências: pip install -r 05_configuracao/requirements.txt")
            print("2. Configure MySQL e MongoDB")
            print("3. Execute novamente este verificador")

    except Exception as e:
        print(f"\n❌ ERRO CRÍTICO: {e}")
        print("Verifique se o Python está instalado corretamente")


if __name__ == "__main__":
    main()
