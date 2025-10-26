#!/usr/bin/env python3
"""
Setup Script - Sistema Híbrido de Seguros
Sprint 4 - Integrantes Big 5

Este script configura o ambiente de desenvolvimento
"""

import os
import shutil
import sys
from datetime import datetime


def criar_estrutura_diretorios():
    """Criar estrutura de diretórios necessária"""
    print("📁 Criando estrutura de diretórios...")

    diretorios = [
        "logs",
        "backups",
        "07_dados_exemplo/json",
        "07_dados_exemplo/csv",
        "07_dados_exemplo/base64",
        "04_documentacao/evidencias/prints_mongodb",
        "04_documentacao/evidencias/resultados_consultas",
        "04_documentacao/evidencias/casos_teste",
    ]

    for diretorio in diretorios:
        os.makedirs(diretorio, exist_ok=True)
        print(f"✅ {diretorio}")


def criar_arquivo_config_local():
    """Criar arquivo de configuração local"""
    print("⚙️ Criando arquivo de configuração local...")

    if not os.path.exists("config_local.py"):
        shutil.copy("config_local.py.example", "config_local.py")
        print("✅ config_local.py criado (configure suas credenciais)")
    else:
        print("⚠️ config_local.py já existe")


def criar_arquivo_gitignore():
    """Criar arquivo .gitignore se não existir"""
    print("🔒 Verificando .gitignore...")

    if not os.path.exists(".gitignore"):
        print("❌ .gitignore não encontrado")
    else:
        print("✅ .gitignore encontrado")


def verificar_arquivos_necessarios():
    """Verificar se todos os arquivos necessários existem"""
    print("🔍 Verificando arquivos necessários...")

    arquivos_necessarios = [
        "01_sql_database/Banco Challenge.sql",
        "02_nosql_database/01_script_mongodb_integracao.py",
        "03_integracao_hibrida/01_consultas_hibridas.py",
        "05_configuracao/requirements.txt",
        "05_configuracao/config_mysql.py",
        "05_configuracao/config_mongodb.py",
        "Readme.md",
        "integrantes.txt",
    ]

    arquivos_faltando = []
    for arquivo in arquivos_necessarios:
        if os.path.exists(arquivo):
            print(f"✅ {arquivo}")
        else:
            print(f"❌ {arquivo}")
            arquivos_faltando.append(arquivo)

    return arquivos_faltando


def criar_script_inicializacao():
    """Criar script de inicialização"""
    print("🚀 Criando script de inicialização...")

    script_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Inicialização - Sistema Híbrido de Seguros
Execute este script para inicializar o sistema
"""

import sys
import os

def main():
    print("🚀 INICIALIZANDO SISTEMA HÍBRIDO DE SEGUROS")
    print("="*50)

    # Verificar configuração
    if not os.path.exists('config_local.py'):
        print("❌ Arquivo config_local.py não encontrado")
        print("📝 Execute: cp config_local.py.example config_local.py")
        print("⚙️ Configure suas credenciais no arquivo")
        return False

    # Executar scripts em ordem
    scripts = [
        "02_nosql_database/01_script_mongodb_integracao.py",
        "02_nosql_database/02_operacoes_crud.py",
        "03_integracao_hibrida/01_consultas_hibridas.py"
    ]

    for script in scripts:
        if os.path.exists(script):
            print(f"▶️ Executando {script}...")
            os.system(f"python {script}")
        else:
            print(f"❌ {script} não encontrado")

    print("✅ Sistema inicializado com sucesso!")

if __name__ == "__main__":
    main()
'''

    with open("inicializar.py", "w", encoding="utf-8") as f:
        f.write(script_content)

    print("✅ inicializar.py criado")


def gerar_relatorio_setup():
    """Gerar relatório de setup"""
    print("\n" + "=" * 70)
    print("📊 RELATÓRIO DE SETUP")
    print("=" * 70)
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Python: {sys.version}")
    print(f"Diretório: {os.getcwd()}")

    print("\n✅ ESTRUTURA CRIADA:")
    print("   • Diretórios de logs e backups")
    print("   • Estrutura de dados de exemplo")
    print("   • Arquivo de configuração local")
    print("   • Script de inicialização")

    print("\n📋 PRÓXIMOS PASSOS:")
    print("1. Configure suas credenciais em config_local.py")
    print("2. Instale dependências: pip install -r 05_configuracao/requirements.txt")
    print("3. Configure MySQL e MongoDB")
    print("4. Execute: python inicializar.py")
    print("5. Execute: python 04_scripts_utilitarios/verificar_ambiente.py")


def main():
    """Função principal"""
    print("🔧 SETUP - SISTEMA HÍBRIDO DE SEGUROS")
    print("Sprint 4 - Integrantes Big 5")
    print("=" * 70)

    try:
        # Criar estrutura
        criar_estrutura_diretorios()

        # Criar arquivos de configuração
        criar_arquivo_config_local()

        # Verificar arquivos
        arquivos_faltando = verificar_arquivos_necessarios()

        # Criar script de inicialização
        criar_script_inicializacao()

        # Gerar relatório
        gerar_relatorio_setup()

        if arquivos_faltando:
            print(f"\n⚠️ ARQUIVOS FALTANDO ({len(arquivos_faltando)}):")
            for arquivo in arquivos_faltando:
                print(f"   • {arquivo}")
            print("\n🔧 Certifique-se de que todos os arquivos estão presentes")
        else:
            print("\n🎉 SETUP CONCLUÍDO COM SUCESSO!")
            print("✅ Sistema pronto para configuração")

    except Exception as e:
        print(f"\n❌ ERRO NO SETUP: {e}")
        print("🔧 Execute manualmente as etapas necessárias")


if __name__ == "__main__":
    main()
