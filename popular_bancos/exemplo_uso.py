#!/usr/bin/env python3
"""
Exemplo de Uso do Sistema de Popular Bancos
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import logging
import os
import sys

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.config_popular import obter_quantidade
from popular_bancos.dados_ficticios import criar_gerador

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def exemplo_gerador_dados():
    """Exemplo de uso do gerador de dados fictícios"""
    print("=" * 70)
    print("EXEMPLO DE GERAÇÃO DE DADOS FICTÍCIOS")
    print("=" * 70)

    # Criar gerador
    gerador = criar_gerador()

    print("\nDADOS PESSOAIS:")
    print(f"CPF: {gerador.gerar_cpf_valido()}")
    print(f"Nome: {gerador.gerar_nome_completo()}")
    print(f"Email: {gerador.gerar_email('João Silva Santos')}")
    print(f"Telefone: {gerador.gerar_telefone()}")
    print(f"Endereço: {gerador.gerar_endereco_completo()}")
    print(f"Data Nascimento: {gerador.gerar_data_nascimento()}")

    print("\nDADOS DE SEGUROS:")
    tipo_seguro = gerador.gerar_tipo_seguro()
    valor_segurado = gerador.gerar_valor_segurado(tipo_seguro)
    valor_premio = gerador.gerar_valor_premio(valor_segurado, tipo_seguro)

    print(f"Tipo Seguro: {tipo_seguro}")
    print(f"Valor Segurado: R$ {valor_segurado:,.2f}")
    print(f"Valor Prêmio: R$ {valor_premio:,.2f}")
    print(f"Descrição Sinistro: {gerador.gerar_descricao_sinistro(tipo_seguro)}")

    print("\nDADOS DE USUÁRIOS:")
    print(f"Perfil Usuário: {gerador.gerar_perfil_usuario()}")
    print(f"Grau Parentesco: {gerador.gerar_grau_parentesco()}")

    print("\nDADOS DE DOCUMENTOS:")
    tipo_doc = "CPF"
    conteudo_base64 = gerador.gerar_conteudo_base64(tipo_doc)
    metadados = gerador.gerar_metadados_documento(tipo_doc)

    print(f"Tipo Documento: {tipo_doc}")
    print(f"Conteúdo Base64 (primeiros 50 chars): {conteudo_base64[:50]}...")
    print(f"Metadados: {metadados}")

    print("\nDADOS COMPORTAMENTAIS (MongoDB):")
    print(f"Preferências Contato: {gerador.gerar_preferencias_contato()}")
    print(f"Score de Risco: {gerador.gerar_score_risco()}")
    print(f"Histórico Interações: {len(gerador.gerar_historico_interacoes(1))} interações")

    print("\nDADOS DE SINISTROS:")
    relatorio = gerador.gerar_relatorio_pericial(1)
    print(f"Relatório Pericial: {relatorio['perito']}")
    print(f"Timeline Processamento: {len(gerador.gerar_timeline_processamento(1))} etapas")
    print(f"Tags Sinistro: {gerador.gerar_tags_sinistro()}")


def exemplo_configuracao():
    """Exemplo de uso das configurações"""
    print("\n" + "=" * 70)
    print("EXEMPLO DE CONFIGURAÇÕES")
    print("=" * 70)

    print("\nQUANTIDADES CONFIGURADAS:")
    print(f"Clientes: {obter_quantidade('clientes')}")
    print(f"Seguros: {obter_quantidade('seguros')}")
    print(f"Apólices: {obter_quantidade('apolices')}")
    print(f"Sinistros: {obter_quantidade('sinistros')}")
    print(f"Usuários: {obter_quantidade('usuarios')}")
    print(f"Pagamentos: {obter_quantidade('pagamentos')}")

    print("\nDISTRIBUIÇÕES:")
    from popular_bancos.config_popular import (
        obter_distribuicao_apolices,
        obter_distribuicao_pagamentos,
        obter_distribuicao_sinistros,
    )

    print("Apólices por Status:")
    for status, percentual in obter_distribuicao_apolices().items():
        print(f"  {status}: {percentual*100:.0f}%")

    print("Pagamentos por Status:")
    for status, percentual in obter_distribuicao_pagamentos().items():
        print(f"  {status}: {percentual*100:.0f}%")

    print("Sinistros por Status:")
    for status, percentual in obter_distribuicao_sinistros().items():
        print(f"  {status}: {percentual*100:.0f}%")


def exemplo_uso_scripts():
    """Exemplo de como usar os scripts"""
    print("\n" + "=" * 70)
    print("EXEMPLO DE USO DOS SCRIPTS")
    print("=" * 70)

    print("\nCOMANDOS PRINCIPAIS:")
    print("1. Popular tudo de uma vez:")
    print("   python popular_bancos/popular_completo.py")

    print("\n2. Popular apenas MySQL:")
    print("   python popular_bancos/popular_sql.py")

    print("\n3. Popular apenas MongoDB:")
    print("   python popular_bancos/popular_mongodb.py")

    print("\n4. Validar consistência:")
    print("   python popular_bancos/validar_dados.py")

    print("\n5. Limpar dados de teste:")
    print("   python popular_bancos/limpar_dados.py")

    print("\nFLUXO RECOMENDADO:")
    print("1. Verificar se MySQL e MongoDB estão rodando")
    print("2. Executar: python popular_bancos/popular_completo.py")
    print("3. Executar: python popular_bancos/validar_dados.py")
    print("4. Se necessário: python popular_bancos/limpar_dados.py")

    print("\nIMPORTANTE:")
    print("- Execute sempre o popular_sql.py antes do popular_mongodb.py")
    print("- O MongoDB precisa dos IDs gerados pelo MySQL")
    print("- Use o popular_completo.py para execução automática")
    print("- Sempre valide após popular os dados")


def main():
    """Função principal do exemplo"""
    print("SISTEMA DE POPULAR BANCOS DE DADOS")
    print("Sistema de Gerenciamento de Apólices de Seguro - Sprint 3")

    try:
        # Exemplo 1: Gerador de dados
        exemplo_gerador_dados()

        # Exemplo 2: Configurações
        exemplo_configuracao()

        # Exemplo 3: Uso dos scripts
        exemplo_uso_scripts()

        print("\n" + "=" * 70)
        print("EXEMPLOS CONCLUIDOS COM SUCESSO!")
        print("=" * 70)
        print("Agora você pode executar os scripts para popular os bancos.")
        print("Consulte o README.md para mais detalhes.")

    except Exception as e:
        logger.error(f"Erro durante a execução dos exemplos: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
