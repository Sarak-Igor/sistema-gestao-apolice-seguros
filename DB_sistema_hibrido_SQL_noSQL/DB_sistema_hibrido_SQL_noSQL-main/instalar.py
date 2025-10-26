#!/usr/bin/env python3
"""
Instalador Automático - Sistema Híbrido de Seguros
Sprint 4 - Integrantes Big 5

Este script automatiza a instalação do sistema híbrido
"""

import os
import platform
import subprocess
import sys
from datetime import datetime


class InstaladorAutomatico:
    """Classe para instalação automática do sistema"""

    def __init__(self):
        """Inicializar instalador"""
        self.sistema = platform.system().lower()
        self.erros = []
        self.sucessos = []

    def verificar_python(self):
        """Verificar se Python está instalado"""
        print("🐍 Verificando Python...")

        versao = sys.version_info
        if versao.major >= 3 and versao.minor >= 8:
            print(f"✅ Python {versao.major}.{versao.minor}.{versao.micro} detectado")
            return True
        else:
            print(f"❌ Python {versao.major}.{versao.minor}.{versao.micro} - Requer 3.8+")
            print("📥 Instale Python 3.8+ em: https://www.python.org/downloads/")
            return False

    def instalar_dependencias_python(self):
        """Instalar dependências Python"""
        print("📦 Instalando dependências Python...")

        try:
            # Atualizar pip
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True, capture_output=True
            )

            # Instalar dependências
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", "05_configuracao/requirements.txt"],
                check=True,
                capture_output=True,
            )

            print("✅ Dependências Python instaladas")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao instalar dependências: {e}")
            return False

    def verificar_mysql(self):
        """Verificar se MySQL está instalado"""
        print("🗄️ Verificando MySQL...")

        try:
            import mysql.connector

            conn = mysql.connector.connect(host="localhost", user="root", password="")
            conn.close()
            print("✅ MySQL detectado e funcionando")
            return True
        except Exception:
            print("❌ MySQL não encontrado ou não configurado")
            print("📥 Instale MySQL em: https://dev.mysql.com/downloads/")
            return False

    def verificar_mongodb(self):
        """Verificar se MongoDB está instalado"""
        print("📊 Verificando MongoDB...")

        try:
            from pymongo import MongoClient

            client = MongoClient("localhost", 27017, serverSelectionTimeoutMS=2000)
            client.admin.command("ismaster")
            client.close()
            print("✅ MongoDB detectado e funcionando")
            return True
        except Exception:
            print("❌ MongoDB não encontrado ou não configurado")
            print("📥 Instale MongoDB em: https://www.mongodb.com/try/download/community")
            return False

    def criar_estrutura_diretorios(self):
        """Criar estrutura de diretórios necessária"""
        print("📁 Criando estrutura de diretórios...")

        diretorios = ["07_dados_exemplo/json", "07_dados_exemplo/csv", "07_dados_exemplo/base64", "logs", "backups"]

        for diretorio in diretorios:
            os.makedirs(diretorio, exist_ok=True)
            print(f"✅ Diretório criado: {diretorio}")

    def configurar_arquivos_exemplo(self):
        """Configurar arquivos de exemplo"""
        print("⚙️ Configurando arquivos de exemplo...")

        # Configurar MySQL com credenciais padrão
        config_mysql = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuração MySQL - Exemplo
"""

MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',  # Configure sua senha aqui
    'database': 'sistema_seguros',
    'charset': 'utf8mb4',
    'autocommit': True,
    'raise_on_warnings': True
}
'''

        with open("05_configuracao/config_mysql_exemplo.py", "w", encoding="utf-8") as f:
            f.write(config_mysql)

        print("✅ Arquivo de configuração MySQL criado")

    def executar_scripts_mongodb(self):
        """Executar scripts de configuração MongoDB"""
        print("🚀 Executando configuração MongoDB...")

        try:
            # Executar script de integração
            subprocess.run([sys.executable, "02_nosql_database/01_script_mongodb_integracao.py"], check=True)
            print("✅ MongoDB configurado")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao configurar MongoDB: {e}")
            return False

    def executar_teste_sistema(self):
        """Executar teste do sistema"""
        print("🧪 Testando sistema...")

        try:
            # Executar verificador de ambiente
            subprocess.run([sys.executable, "04_scripts_utilitarios/verificar_ambiente.py"], check=True)
            print("✅ Sistema testado com sucesso")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro no teste do sistema: {e}")
            return False

    def gerar_relatorio_instalacao(self):
        """Gerar relatório de instalação"""
        print("\n" + "=" * 70)
        print("📊 RELATÓRIO DE INSTALAÇÃO")
        print("=" * 70)
        print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Sistema: {platform.system()} {platform.release()}")
        print(f"Python: {sys.version}")

        print(f"\n✅ SUCESSOS ({len(self.sucessos)}):")
        for sucesso in self.sucessos:
            print(f"   • {sucesso}")

        if self.erros:
            print(f"\n❌ ERROS ({len(self.erros)}):")
            for erro in self.erros:
                print(f"   • {erro}")

        print("\n" + "=" * 70)

        if not self.erros:
            print("🎉 INSTALAÇÃO CONCLUÍDA COM SUCESSO!")
            print("✅ Sistema híbrido pronto para uso")
            print("✅ Todas as dependências instaladas")
            print("✅ Configurações aplicadas")
        else:
            print("⚠️ INSTALAÇÃO PARCIAL")
            print("❌ Corrija os erros acima")

    def executar_instalacao_completa(self):
        """Executar instalação completa"""
        print("🚀 INICIANDO INSTALAÇÃO AUTOMÁTICA")
        print("Sistema Híbrido de Seguros - Sprint 4")
        print("=" * 70)

        # Verificar Python
        if not self.verificar_python():
            self.erros.append("Python não compatível")
            return False

        # Instalar dependências
        if not self.instalar_dependencias_python():
            self.erros.append("Falha na instalação de dependências")
            return False

        # Criar estrutura
        self.criar_estrutura_diretorios()
        self.sucessos.append("Estrutura de diretórios criada")

        # Configurar arquivos
        self.configurar_arquivos_exemplo()
        self.sucessos.append("Arquivos de configuração criados")

        # Verificar MySQL
        if self.verificar_mysql():
            self.sucessos.append("MySQL configurado")
        else:
            self.erros.append("MySQL não configurado")

        # Verificar MongoDB
        if self.verificar_mongodb():
            self.sucessos.append("MongoDB configurado")
            # Executar scripts MongoDB
            if self.executar_scripts_mongodb():
                self.sucessos.append("MongoDB configurado com dados")
            else:
                self.erros.append("Falha na configuração MongoDB")
        else:
            self.erros.append("MongoDB não configurado")

        # Testar sistema
        if self.executar_teste_sistema():
            self.sucessos.append("Sistema testado")
        else:
            self.erros.append("Falha no teste do sistema")

        # Gerar relatório
        self.gerar_relatorio_instalacao()

        return len(self.erros) == 0


def main():
    """Função principal"""
    print("🔧 INSTALADOR AUTOMÁTICO - SISTEMA HÍBRIDO DE SEGUROS")
    print("Sprint 4 - Integrantes Big 5")
    print("=" * 70)

    try:
        instalador = InstaladorAutomatico()
        sucesso = instalador.executar_instalacao_completa()

        if sucesso:
            print("\n🎉 INSTALAÇÃO CONCLUÍDA!")
            print("📖 Consulte INSTALACAO.md para instruções detalhadas")
            print("🚀 Execute: python 04_scripts_utilitarios/verificar_ambiente.py")
        else:
            print("\n⚠️ INSTALAÇÃO PARCIAL")
            print("🔧 Corrija os erros e execute novamente")
            print("📖 Consulte INSTALACAO.md para ajuda")

    except Exception as e:
        print(f"\n❌ ERRO CRÍTICO: {e}")
        print("🔧 Execute manualmente: pip install -r 05_configuracao/requirements.txt")


if __name__ == "__main__":
    main()
