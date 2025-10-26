#!/usr/bin/env python3
"""
Script de Inicialização do Frontend Streamlit
Sistema de Gerenciamento de Apólices
"""

import os
import subprocess
import sys
from pathlib import Path


def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    print("🔍 Verificando dependências...")

    try:
        import importlib.util

        # Verificar se as dependências estão disponíveis
        dependencies = ["mysql.connector", "pandas", "plotly", "pymongo", "streamlit"]
        for dep in dependencies:
            if importlib.util.find_spec(dep) is None:
                print(f"❌ {dep} não encontrado")
                return False
        print("✅ Todas as dependências estão instaladas")
        return True
    except ImportError as e:
        print(f"❌ Dependência não encontrada: {e}")
        print("💡 Execute: pip install -r requirements.txt")
        return False


def check_database_connection():
    """Verifica conexão com os bancos de dados"""
    print("🔍 Verificando conexão com bancos de dados...")

    try:
        # Verificar MySQL
        import mysql.connector
        from dotenv import load_dotenv

        load_dotenv()

        mysql_config = {
            "host": os.getenv("MYSQL_HOST", "localhost"),
            "port": int(os.getenv("MYSQL_PORT", 3306)),
            "user": os.getenv("MYSQL_USER", "root"),
            "password": os.getenv("MYSQL_PASSWORD", "123456"),
            "database": os.getenv("MYSQL_DATABASE", "SOMPO_DB"),
        }

        mysql_conn = mysql.connector.connect(**mysql_config)
        mysql_conn.close()
        print("✅ Conexão com MySQL estabelecida")

        # Verificar MongoDB
        import pymongo

        mongodb_config = {"host": os.getenv("MONGODB_HOST", "localhost"), "port": int(os.getenv("MONGODB_PORT", 27017))}

        mongo_client = pymongo.MongoClient(f"mongodb://{mongodb_config['host']}:{mongodb_config['port']}")
        mongo_client.admin.command("ping")
        mongo_client.close()
        print("✅ Conexão com MongoDB estabelecida")

        return True

    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        print("💡 Verifique as configurações no arquivo .env")
        return False


def create_env_file():
    """Cria arquivo .env se não existir"""
    env_file = Path(".env")

    if not env_file.exists():
        print("📝 Criando arquivo .env...")

        env_content = """# Configurações do Sistema de Seguros
# MySQL Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=123456
MYSQL_DATABASE=SOMPO_DB

# MongoDB Configuration
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=somposeguros_mongo
MONGODB_USERNAME=
MONGODB_PASSWORD=
"""

        with open(env_file, "w", encoding="utf-8") as f:
            f.write(env_content)

        print("✅ Arquivo .env criado")
        print("💡 Edite o arquivo .env com suas configurações de banco de dados")
        return False

    return True


def run_streamlit():
    """Executa a aplicação Streamlit"""
    print("🚀 Iniciando aplicação Streamlit...")

    try:
        # Configurar Streamlit
        os.environ["STREAMLIT_SERVER_PORT"] = "8501"
        os.environ["STREAMLIT_SERVER_ADDRESS"] = "localhost"
        os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"

        # Executar Streamlit
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "app.py",
                "--server.port=8501",
                "--server.address=localhost",
                "--browser.gatherUsageStats=false",
            ]
        )

    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao executar aplicação: {e}")


def main():
    """Função principal"""
    print("🛡️ Sistema de Gerenciamento de Apólices - Frontend Streamlit")
    print("=" * 60)

    # Verificar se estamos no diretório correto
    if not Path("app.py").exists():
        print("❌ Arquivo app.py não encontrado")
        print("💡 Execute este script no diretório frontend_streamlit")
        sys.exit(1)

    # Criar arquivo .env se necessário
    if not create_env_file():
        print("⚠️ Configure o arquivo .env e execute novamente")
        sys.exit(1)

    # Verificar dependências
    if not check_dependencies():
        sys.exit(1)

    # Verificar conexão com bancos
    if not check_database_connection():
        print("⚠️ Verifique as configurações de banco de dados")
        response = input("Deseja continuar mesmo assim? (s/N): ")
        if response.lower() != "s":
            sys.exit(1)

    print("\n🎉 Tudo pronto! Iniciando aplicação...")
    print("🌐 A aplicação estará disponível em: http://localhost:8501")
    print("⏹️ Pressione Ctrl+C para parar a aplicação")
    print("-" * 60)

    # Executar aplicação
    run_streamlit()


if __name__ == "__main__":
    main()
