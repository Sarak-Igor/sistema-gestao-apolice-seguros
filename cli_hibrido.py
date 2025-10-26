#!/usr/bin/env python3
"""
Interface de Linha de Comando (CLI) para Sistema Híbrido
Adaptada para usar MySQL + MongoDB
"""

import os
import sys

# Adicionar o diretório atual ao path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database_hibrido import DatabaseHibridoManager
from servicos_hibridos import ServicosHibridos


class CLIHibrido:
    """Interface de linha de comando para sistema híbrido"""

    def __init__(self):
        self.db_hibrido = DatabaseHibridoManager()
        self.servicos = ServicosHibridos()
        self.usuario_logado = None

    def exibir_menu_principal(self):
        """Exibe menu principal"""
        print("\n" + "=" * 60)
        print("SISTEMA HÍBRIDO DE SEGUROS - MySQL + MongoDB")
        print("=" * 60)
        print("1. Login")
        print("2. Cadastrar Cliente")
        print("3. Listar Clientes")
        print("4. Cadastrar Seguro")
        print("5. Emitir Apólice")
        print("6. Registrar Sinistro")
        print("7. Relatórios")
        print("8. Logs de Auditoria")
        print("9. Sair")
        print("=" * 60)

    def login(self):
        """Realiza login do usuário"""
        print("\n--- LOGIN ---")
        nome_usuario = input("Nome de usuário: ")
        senha = input("Senha: ")

        usuario = self.db_hibrido.validar_login(nome_usuario, senha)
        if usuario:
            self.usuario_logado = usuario
            print(f"SUCESSO Login realizado com sucesso! Bem-vindo, {usuario['nome_usuario']}")
            return True
        else:
            print("ERRO Login falhou. Verifique suas credenciais.")
            return False

    def cadastrar_cliente(self):
        """Cadastra novo cliente"""
        if not self.usuario_logado:
            print("ERRO Você precisa estar logado para cadastrar clientes.")
            return

        print("\n--- CADASTRAR CLIENTE ---")

        try:
            nome = input("Nome completo: ")
            cpf = input("CPF (xxx.xxx.xxx-xx): ")
            data_nascimento = input("Data de nascimento (YYYY-MM-DD): ")
            endereco = input("Endereço completo: ")
            telefone = input("Telefone: ")
            email = input("Email: ")

            cliente_data = {
                "nome": nome,
                "cpf": cpf,
                "data_nascimento": data_nascimento,
                "endereco": endereco,
                "telefone": telefone,
                "email": email,
            }

            cliente_id = self.db_hibrido.criar_cliente(cliente_data, self.usuario_logado["id"])
            if cliente_id:
                print(f"SUCESSO Cliente {nome} cadastrado com sucesso! ID: {cliente_id}")
            else:
                print("ERRO Erro ao cadastrar cliente.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def listar_clientes(self):
        """Lista todos os clientes"""
        print("\n--- LISTA DE CLIENTES ---")

        try:
            clientes = self.db_hibrido.listar_clientes()
            if clientes:
                print(f"{'ID':<5} {'Nome':<30} {'CPF':<15} {'Email':<30}")
                print("-" * 80)
                for cliente in clientes:
                    print(
                        f"{cliente['id_cliente']:<5} {cliente['nome']:<30} {cliente['cpf']:<15} {cliente['email']:<30}"
                    )
            else:
                print("Nenhum cliente encontrado.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def cadastrar_seguro(self):
        """Cadastra novo seguro"""
        if not self.usuario_logado:
            print("ERRO Você precisa estar logado para cadastrar seguros.")
            return

        print("\n--- CADASTRAR SEGURO ---")

        try:
            print("Tipos disponíveis: Auto, Vida, Residencial, Saúde, Viagem, Empresarial")
            tipo = input("Tipo do seguro: ").title()
            valor_cobertura = float(input("Valor da cobertura: "))
            detalhes = input("Detalhes específicos (opcional): ")

            seguro_data = {"tipo": tipo, "valor_cobertura": valor_cobertura, "detalhes_especificos": detalhes}

            seguro_id = self.db_hibrido.criar_seguro(seguro_data, self.usuario_logado["id"])
            if seguro_id:
                print(f"SUCESSO Seguro {tipo} cadastrado com sucesso! ID: {seguro_id}")
            else:
                print("ERRO Erro ao cadastrar seguro.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def emitir_apolice(self):
        """Emite nova apólice"""
        if not self.usuario_logado:
            print("ERRO Você precisa estar logado para emitir apólices.")
            return

        print("\n--- EMITIR APÓLICE ---")

        try:
            cliente_id = int(input("ID do cliente: "))
            seguro_id = int(input("ID do seguro: "))
            valor_premio = float(input("Valor do prêmio: "))
            forma_cobranca = input("Forma de cobrança (Mensal/Trimestral/Semestral/Anual): ").title()

            resultado = self.servicos.emitir_apolice(
                cliente_id=cliente_id,
                seguro_id=seguro_id,
                valor_premio=valor_premio,
                forma_cobranca=forma_cobranca,
                usuario_id=self.usuario_logado["id"],
            )

            if resultado["sucesso"]:
                print(f"SUCESSO {resultado['mensagem']}")
                print(f"ID da apólice: {resultado['apolice_id']}")
            else:
                print(f"ERRO {resultado['mensagem']}")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def registrar_sinistro(self):
        """Registra novo sinistro"""
        if not self.usuario_logado:
            print("ERRO Você precisa estar logado para registrar sinistros.")
            return

        print("\n--- REGISTRAR SINISTRO ---")

        try:
            apolice_id = int(input("ID da apólice: "))
            data_ocorrencia = input("Data da ocorrência (YYYY-MM-DD): ")
            descricao = input("Descrição do sinistro: ")
            valor_prejuizo = float(input("Valor do prejuízo (0 se não aplicável): "))

            # Perguntar sobre anexos
            tem_anexos = input("Deseja adicionar anexos? (s/n): ").lower() == "s"
            anexos = []

            if tem_anexos:
                print("Adicionando anexos (digite 'fim' para terminar):")
                while True:
                    tipo_anexo = input("Tipo do anexo (foto/relatorio/documento): ")
                    if tipo_anexo.lower() == "fim":
                        break

                    conteudo = input("Conteúdo do anexo (texto): ")
                    relatorio = input("Relatório pericial (opcional): ")

                    anexos.append({"tipo": tipo_anexo, "conteudo_base64": conteudo, "relatorio_pericial": relatorio})

            resultado = self.servicos.registrar_sinistro(
                apolice_id=apolice_id,
                data_ocorrencia=data_ocorrencia,
                descricao=descricao,
                valor_prejuizo=valor_prejuizo,
                usuario_id=self.usuario_logado["id"],
                anexos=anexos,
            )

            if resultado["sucesso"]:
                print(f"SUCESSO {resultado['mensagem']}")
                print(f"ID do sinistro: {resultado['sinistro_id']}")
                if "anexos_processados" in resultado:
                    print(f"Anexos processados: {resultado['anexos_processados']}")
            else:
                print(f"ERRO {resultado['mensagem']}")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def exibir_relatorios(self):
        """Exibe menu de relatórios"""
        print("\n--- RELATÓRIOS ---")
        print("1. Receita Mensal")
        print("2. Top Clientes")
        print("3. Sinistros por Status")
        print("4. Relatório Completo do Cliente")
        print("5. Voltar")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            self.relatorio_receita_mensal()
        elif opcao == "2":
            self.relatorio_top_clientes()
        elif opcao == "3":
            self.relatorio_sinistros_status()
        elif opcao == "4":
            self.relatorio_completo_cliente()
        elif opcao == "5":
            return
        else:
            print("ERRO Opção inválida.")

    def relatorio_receita_mensal(self):
        """Exibe relatório de receita mensal"""
        try:
            mes = int(input("Mês (1-12): "))
            ano = int(input("Ano: "))

            receita = self.db_hibrido.obter_receita_mensal(mes, ano)
            print(f"\n💰 Receita do mês {mes}/{ano}: R$ {receita:,.2f}")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def relatorio_top_clientes(self):
        """Exibe relatório de top clientes"""
        try:
            limite = int(input("Quantos clientes exibir? (padrão: 5): ") or "5")

            clientes = self.db_hibrido.obter_top_clientes(limite)
            if clientes:
                print(f"\n🏆 TOP {limite} CLIENTES")
                print(f"{'Nome':<30} {'CPF':<15} {'Total Segurado':<15} {'Apólices':<10}")
                print("-" * 70)
                for cliente in clientes:
                    print(
                        f"{cliente['nome']:<30} {cliente['cpf']:<15} R$ {cliente['total_segurado']:<12,.2f} {cliente['num_apolices']:<10}"
                    )
            else:
                print("Nenhum cliente encontrado.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def relatorio_sinistros_status(self):
        """Exibe relatório de sinistros por status"""
        try:
            sinistros = self.db_hibrido.obter_sinistros_por_status()
            if sinistros:
                print("\n📊 SINISTROS POR STATUS")
                print(f"{'Status':<15} {'Quantidade':<12} {'Total Prejuízo':<15}")
                print("-" * 42)
                for sinistro in sinistros:
                    print(
                        f"{sinistro['status']:<15} {sinistro['quantidade']:<12} R$ {sinistro['total_prejuizo']:<12,.2f}"
                    )
            else:
                print("Nenhum sinistro encontrado.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def relatorio_completo_cliente(self):
        """Exibe relatório completo do cliente"""
        try:
            cliente_id = int(input("ID do cliente: "))

            relatorio = self.servicos.obter_relatorio_completo_cliente(cliente_id)
            if relatorio["sucesso"]:
                cliente = relatorio["cliente"]
                resumo = relatorio["resumo"]

                print(f"\n📋 RELATÓRIO COMPLETO - {cliente['nome']}")
                print(f"CPF: {cliente['cpf']}")
                print(f"Email: {cliente['email']}")
                print(f"Telefone: {cliente['telefone']}")
                print("\n📊 RESUMO:")
                print(f"Total de apólices: {resumo['total_apolices']}")
                print(f"Apólices ativas: {resumo['apolices_ativas']}")
                print(f"Total de sinistros: {resumo['total_sinistros']}")
                print(f"Sinistros abertos: {resumo['sinistros_abertos']}")
                print(f"Documentos: {relatorio['documentos']}")
                print(f"Logs relacionados: {relatorio['logs_relacionados']}")
            else:
                print(f"ERRO {relatorio['mensagem']}")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def exibir_logs_auditoria(self):
        """Exibe logs de auditoria"""
        try:
            limite = int(input("Quantos logs exibir? (padrão: 20): ") or "20")

            logs = self.db_hibrido.obter_logs_auditoria(limite)
            if logs:
                print(f"\n📝 LOGS DE AUDITORIA (últimos {limite})")
                print(f"{'Data':<20} {'Usuário':<10} {'Operação':<15} {'Entidade':<15} {'Descrição':<30}")
                print("-" * 90)
                for log in logs:
                    data_str = log["data_evento"].strftime("%Y-%m-%d %H:%M") if "data_evento" in log else "N/A"
                    print(
                        f"{data_str:<20} {log.get('usuario_id', 'N/A'):<10} {log.get('tipo_evento', 'N/A'):<15} {log.get('entidade', 'N/A'):<15} {log.get('descricao', 'N/A')[:30]:<30}"
                    )
            else:
                print("Nenhum log encontrado.")

        except Exception as e:
            print(f"ERRO Erro: {e}")

    def executar(self):
        """Executa o CLI"""
        print("Iniciando Sistema Híbrido de Seguros...")

        while True:
            self.exibir_menu_principal()
            opcao = input("Escolha uma opção: ")

            if opcao == "1":
                self.login()
            elif opcao == "2":
                self.cadastrar_cliente()
            elif opcao == "3":
                self.listar_clientes()
            elif opcao == "4":
                self.cadastrar_seguro()
            elif opcao == "5":
                self.emitir_apolice()
            elif opcao == "6":
                self.registrar_sinistro()
            elif opcao == "7":
                self.exibir_relatorios()
            elif opcao == "8":
                self.exibir_logs_auditoria()
            elif opcao == "9":
                print("👋 Encerrando sistema...")
                break
            else:
                print("ERRO Opção inválida. Tente novamente.")

            input("\nPressione Enter para continuar...")

        # Fechar conexões
        self.db_hibrido.close()
        self.servicos.close()


def main():
    """Função principal"""
    try:
        cli = CLIHibrido()
        cli.executar()
    except KeyboardInterrupt:
        print("\nSistema encerrado pelo usuario.")
    except Exception as e:
        print(f"\nERRO CRITICO: {e}")


if __name__ == "__main__":
    main()
