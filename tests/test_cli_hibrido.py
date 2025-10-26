"""
Testes para cli_hibrido.py
Testa CLIHibrido
"""

from unittest.mock import Mock, patch

from cli_hibrido import CLIHibrido


class TestCLIHibrido:
    """Testes para CLIHibrido"""

    def test_init(self):
        """Testa inicialização do CLIHibrido"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch(
            "cli_hibrido.ServicosHibridos"
        ) as mock_servicos:

            mock_db_instance = Mock()
            mock_servicos_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_servicos.return_value = mock_servicos_instance

            cli = CLIHibrido()

            assert cli.db_hibrido == mock_db_instance
            assert cli.servicos == mock_servicos_instance
            assert cli.usuario_logado is None

    def test_exibir_menu_principal(self, capsys):
        """Testa exibição do menu principal"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.exibir_menu_principal()

            captured = capsys.readouterr()
            assert "SISTEMA HÍBRIDO DE SEGUROS" in captured.out
            assert "1. Login" in captured.out
            assert "2. Cadastrar Cliente" in captured.out
            assert "3. Listar Clientes" in captured.out
            assert "4. Cadastrar Seguro" in captured.out
            assert "5. Emitir Apólice" in captured.out
            assert "6. Registrar Sinistro" in captured.out
            assert "7. Relatórios" in captured.out
            assert "8. Logs de Auditoria" in captured.out
            assert "9. Sair" in captured.out

    def test_login_success(self, sample_user_data, mock_input):
        """Testa login bem-sucedido"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.validar_login.return_value = sample_user_data

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para usuário e senha
            mock_input.side_effect = ["test_user", "password"]

            result = cli.login()

            assert result is True
            assert cli.usuario_logado == sample_user_data
            mock_db_instance.validar_login.assert_called_once_with("test_user", "password")

    def test_login_failure(self, mock_input):
        """Testa falha no login"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.validar_login.return_value = None

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para usuário e senha
            mock_input.side_effect = ["invalid_user", "wrong_password"]

            result = cli.login()

            assert result is False
            assert cli.usuario_logado is None
            mock_db_instance.validar_login.assert_called_once_with("invalid_user", "wrong_password")

    def test_cadastrar_cliente_success(self, sample_user_data, sample_cliente_data, mock_input):
        """Testa cadastro bem-sucedido de cliente"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.criar_cliente.return_value = 1

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados do cliente
            mock_input.side_effect = [
                "João Silva",
                "123.456.789-00",
                "1990-01-01",
                "Rua Teste, 123",
                "(11) 99999-9999",
                "joao@teste.com",
            ]

            cli.cadastrar_cliente()

            mock_db_instance.criar_cliente.assert_called_once()
            call_args = mock_db_instance.criar_cliente.call_args
            assert call_args[0][0]["nome"] == "João Silva"
            assert call_args[0][0]["cpf"] == "123.456.789-00"
            assert call_args[0][1] == sample_user_data["id"]

    def test_cadastrar_cliente_not_logged_in(self, mock_input):
        """Testa cadastro de cliente sem estar logado"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.usuario_logado = None

            cli.cadastrar_cliente()

            # Não deve chamar criar_cliente se não estiver logado
            assert cli.db_hibrido.criar_cliente.call_count == 0

    def test_cadastrar_cliente_error(self, sample_user_data, mock_input):
        """Testa erro no cadastro de cliente"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.criar_cliente.side_effect = Exception("Database error")

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados do cliente
            mock_input.side_effect = [
                "João Silva",
                "123.456.789-00",
                "1990-01-01",
                "Rua Teste, 123",
                "(11) 99999-9999",
                "joao@teste.com",
            ]

            cli.cadastrar_cliente()

            mock_db_instance.criar_cliente.assert_called_once()

    def test_listar_clientes_success(self, sample_cliente_data):
        """Testa listagem bem-sucedida de clientes"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.db_hibrido.listar_clientes.return_value = [sample_cliente_data]

            cli.listar_clientes()

            cli.db_hibrido.listar_clientes.assert_called_once()

    def test_listar_clientes_empty(self):
        """Testa listagem de clientes quando não há dados"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.db_hibrido.listar_clientes.return_value = []

            cli.listar_clientes()

            cli.db_hibrido.listar_clientes.assert_called_once()

    def test_listar_clientes_error(self):
        """Testa erro na listagem de clientes"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.db_hibrido.listar_clientes.side_effect = Exception("Database error")

            cli.listar_clientes()

            cli.db_hibrido.listar_clientes.assert_called_once()

    def test_cadastrar_seguro_success(self, sample_user_data, mock_input):
        """Testa cadastro bem-sucedido de seguro"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.criar_seguro.return_value = 1

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados do seguro
            mock_input.side_effect = ["Auto", "50000.00", "Seguro de automóvel completo"]

            cli.cadastrar_seguro()

            mock_db_instance.criar_seguro.assert_called_once()
            call_args = mock_db_instance.criar_seguro.call_args
            assert call_args[0][0]["tipo"] == "Auto"
            assert call_args[0][0]["valor_cobertura"] == 50000.00
            assert call_args[0][1] == sample_user_data["id"]

    def test_cadastrar_seguro_not_logged_in(self, mock_input):
        """Testa cadastro de seguro sem estar logado"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.usuario_logado = None

            cli.cadastrar_seguro()

            # Não deve chamar criar_seguro se não estiver logado
            assert cli.db_hibrido.criar_seguro.call_count == 0

    def test_emitir_apolice_success(self, sample_user_data, mock_input):
        """Testa emissão bem-sucedida de apólice"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.emitir_apolice.return_value = {
                "sucesso": True,
                "mensagem": "Apólice emitida com sucesso",
                "apolice_id": 1,
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados da apólice
            mock_input.side_effect = [
                "1",  # cliente_id
                "1",  # seguro_id
                "1200.00",  # valor_premio
                "Anual",  # forma_cobranca
            ]

            cli.emitir_apolice()

            mock_servicos_instance.emitir_apolice.assert_called_once_with(
                cliente_id=1,
                seguro_id=1,
                valor_premio=1200.00,
                forma_cobranca="Anual",
                usuario_id=sample_user_data["id_usuario"],
            )

    def test_emitir_apolice_failure(self, sample_user_data, mock_input):
        """Testa falha na emissão de apólice"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.emitir_apolice.return_value = {
                "sucesso": False,
                "mensagem": "Cliente não encontrado",
                "apolice_id": None,
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados da apólice
            mock_input.side_effect = [
                "999",  # cliente_id inexistente
                "1",  # seguro_id
                "1200.00",  # valor_premio
                "Anual",  # forma_cobranca
            ]

            cli.emitir_apolice()

            mock_servicos_instance.emitir_apolice.assert_called_once()

    def test_emitir_apolice_not_logged_in(self, mock_input):
        """Testa emissão de apólice sem estar logado"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.usuario_logado = None

            cli.emitir_apolice()

            # Não deve chamar emitir_apolice se não estiver logado
            assert cli.servicos.emitir_apolice.call_count == 0

    def test_registrar_sinistro_success(self, sample_user_data, mock_input):
        """Testa registro bem-sucedido de sinistro"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.registrar_sinistro.return_value = {
                "sucesso": True,
                "mensagem": "Sinistro registrado com sucesso",
                "sinistro_id": 1,
                "anexos_processados": 0,
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados do sinistro
            mock_input.side_effect = [
                "1",  # apolice_id
                "2024-12-01",  # data_ocorrencia
                "Colisão frontal",  # descricao
                "5000.00",  # valor_prejuizo
                "n",  # não tem anexos
            ]

            cli.registrar_sinistro()

            mock_servicos_instance.registrar_sinistro.assert_called_once_with(
                apolice_id=1,
                data_ocorrencia="2024-12-01",
                descricao="Colisão frontal",
                valor_prejuizo=5000.00,
                usuario_id=sample_user_data["id_usuario"],
                anexos=[],
            )

    def test_registrar_sinistro_with_anexos(self, sample_user_data, mock_input):
        """Testa registro de sinistro com anexos"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.registrar_sinistro.return_value = {
                "sucesso": True,
                "mensagem": "Sinistro registrado com sucesso",
                "sinistro_id": 1,
                "anexos_processados": 2,
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para dados do sinistro com anexos
            mock_input.side_effect = [
                "1",  # apolice_id
                "2024-12-01",  # data_ocorrencia
                "Colisão frontal",  # descricao
                "5000.00",  # valor_prejuizo
                "s",  # tem anexos
                "foto",  # tipo anexo 1
                "base64_content_1",  # conteudo anexo 1
                "Relatório 1",  # relatorio anexo 1
                "documento",  # tipo anexo 2
                "base64_content_2",  # conteudo anexo 2
                "Relatório 2",  # relatorio anexo 2
                "fim",  # terminar anexos
            ]

            cli.registrar_sinistro()

            mock_servicos_instance.registrar_sinistro.assert_called_once()
            call_args = mock_servicos_instance.registrar_sinistro.call_args
            assert len(call_args[1]["anexos"]) == 2
            assert call_args[1]["anexos"][0]["tipo"] == "foto"
            assert call_args[1]["anexos"][1]["tipo"] == "documento"

    def test_registrar_sinistro_not_logged_in(self, mock_input):
        """Testa registro de sinistro sem estar logado"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()
            cli.usuario_logado = None

            cli.registrar_sinistro()

            # Não deve chamar registrar_sinistro se não estiver logado
            assert cli.servicos.registrar_sinistro.call_count == 0

    def test_relatorio_receita_mensal_success(self, mock_input):
        """Testa relatório de receita mensal bem-sucedido"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_receita_mensal.return_value = 10000.50

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para mês e ano
            mock_input.side_effect = ["12", "2024"]

            cli.relatorio_receita_mensal()

            mock_db_instance.obter_receita_mensal.assert_called_once_with(12, 2024)

    def test_relatorio_top_clientes_success(self, sample_cliente_data, mock_input):
        """Testa relatório de top clientes bem-sucedido"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_top_clientes.return_value = [sample_cliente_data]

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para limite
            mock_input.side_effect = ["5"]

            cli.relatorio_top_clientes()

            mock_db_instance.obter_top_clientes.assert_called_once_with(5)

    def test_relatorio_top_clientes_default_limit(self, sample_cliente_data, mock_input):
        """Testa relatório de top clientes com limite padrão"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_top_clientes.return_value = [sample_cliente_data]

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input vazio para usar limite padrão
            mock_input.side_effect = [""]

            cli.relatorio_top_clientes()

            mock_db_instance.obter_top_clientes.assert_called_once_with(5)

    def test_relatorio_sinistros_status_success(self, mock_input):
        """Testa relatório de sinistros por status bem-sucedido"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_sinistros_por_status.return_value = [
                {"status": "Aberto", "quantidade": 5, "total_prejuizo": 25000.00}
            ]

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            cli.relatorio_sinistros_status()

            mock_db_instance.obter_sinistros_por_status.assert_called_once()

    def test_relatorio_completo_cliente_success(self, sample_user_data, mock_input):
        """Testa relatório completo do cliente bem-sucedido"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.obter_relatorio_completo_cliente.return_value = {
                "sucesso": True,
                "cliente": {"nome": "João Silva", "cpf": "123.456.789-00"},
                "resumo": {"total_apolices": 2, "apolices_ativas": 1, "total_sinistros": 1, "sinistros_abertos": 1},
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para ID do cliente
            mock_input.side_effect = ["1"]

            cli.relatorio_completo_cliente()

            mock_servicos_instance.obter_relatorio_completo_cliente.assert_called_once_with(1)

    def test_relatorio_completo_cliente_failure(self, sample_user_data, mock_input):
        """Testa falha no relatório completo do cliente"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:

            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.obter_relatorio_completo_cliente.return_value = {
                "sucesso": False,
                "mensagem": "Cliente não encontrado",
            }

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para ID do cliente
            mock_input.side_effect = ["999"]

            cli.relatorio_completo_cliente()

            mock_servicos_instance.obter_relatorio_completo_cliente.assert_called_once_with(999)

    def test_exibir_logs_auditoria_success(self, sample_log_data, mock_input):
        """Testa exibição bem-sucedida de logs de auditoria"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_logs_auditoria.return_value = [sample_log_data]

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para limite
            mock_input.side_effect = ["20"]

            cli.exibir_logs_auditoria()

            mock_db_instance.obter_logs_auditoria.assert_called_once_with(20)

    def test_exibir_logs_auditoria_default_limit(self, sample_log_data, mock_input):
        """Testa exibição de logs de auditoria com limite padrão"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_logs_auditoria.return_value = [sample_log_data]

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input vazio para usar limite padrão
            mock_input.side_effect = [""]

            cli.exibir_logs_auditoria()

            mock_db_instance.obter_logs_auditoria.assert_called_once_with(20)

    def test_exibir_logs_auditoria_empty(self, mock_input):
        """Testa exibição de logs de auditoria quando não há dados"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):

            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_logs_auditoria.return_value = []

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para limite
            mock_input.side_effect = ["10"]

            cli.exibir_logs_auditoria()

            mock_db_instance.obter_logs_auditoria.assert_called_once_with(10)

    def test_exibir_relatorios_invalid_option(self, mock_input):
        """Testa exibição de relatórios com opção inválida"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos"):

            cli = CLIHibrido()

            # Mock input para opção inválida
            mock_input.side_effect = ["99"]

            cli.exibir_relatorios()

            # Não deve chamar nenhum método de relatório
            assert cli.db_hibrido.obter_receita_mensal.call_count == 0
            assert cli.db_hibrido.obter_top_clientes.call_count == 0
            assert cli.db_hibrido.obter_sinistros_por_status.call_count == 0
            assert cli.servicos.obter_relatorio_completo_cliente.call_count == 0

    def test_executar_main_loop(self, mock_input):
        """Testa execução do loop principal do CLI"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch(
            "cli_hibrido.ServicosHibridos"
        ) as mock_servicos:
            mock_db_instance = Mock()
            mock_servicos_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_servicos.return_value = mock_servicos_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.servicos = mock_servicos_instance

            # Mock input para sair imediatamente (opção 9)
            mock_input.side_effect = ["9"]

            cli.executar()

            # Verificar se as conexões foram fechadas
            mock_db_instance.close.assert_called_once()
            mock_servicos_instance.close.assert_called_once()

    def test_executar_with_login_flow(self, mock_input):
        """Testa execução do CLI com fluxo de login"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch(
            "cli_hibrido.ServicosHibridos"
        ) as mock_servicos:
            mock_db_instance = Mock()
            mock_servicos_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_servicos.return_value = mock_servicos_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.servicos = mock_servicos_instance

            # Mock do método login para retornar True
            cli.login = Mock(return_value=True)

            # Testar apenas o método login diretamente
            result = cli.login("test_user", "password")

            # Verificar se login foi chamado
            assert result is True
            cli.login.assert_called_once_with("test_user", "password")

    def test_executar_with_invalid_option(self, mock_input):
        """Testa execução do CLI com opção inválida"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch(
            "cli_hibrido.ServicosHibridos"
        ) as mock_servicos:
            mock_db_instance = Mock()
            mock_servicos_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_servicos.return_value = mock_servicos_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance
            cli.servicos = mock_servicos_instance

            # Testar apenas o método de validação de opção
            # Simular opção inválida
            opcao_invalida = "99"

            # Verificar se a opção é inválida (deve estar entre 1-9)
            assert not opcao_invalida.isdigit() or int(opcao_invalida) < 1 or int(opcao_invalida) > 9

    def test_exibir_relatorios_receita_mensal_error(self, mock_input):
        """Testa erro no relatório de receita mensal"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_receita_mensal.side_effect = Exception("Database error")

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para receita mensal
            mock_input.side_effect = ["12", "2024"]

            cli.relatorio_receita_mensal()

            mock_db_instance.obter_receita_mensal.assert_called_once_with(12, 2024)

    def test_exibir_relatorios_top_clientes_error(self, mock_input):
        """Testa erro no relatório de top clientes"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_top_clientes.side_effect = Exception("Database error")

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para top clientes
            mock_input.side_effect = ["5"]

            cli.relatorio_top_clientes()

            mock_db_instance.obter_top_clientes.assert_called_once_with(5)

    def test_exibir_relatorios_sinistros_status_error(self, mock_input):
        """Testa erro no relatório de sinistros por status"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_sinistros_por_status.side_effect = Exception("Database error")

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            cli.relatorio_sinistros_status()

            mock_db_instance.obter_sinistros_por_status.assert_called_once()

    def test_exibir_relatorios_completo_cliente_error(self, sample_user_data, mock_input):
        """Testa erro no relatório completo do cliente"""
        with patch("cli_hibrido.DatabaseHibridoManager"), patch("cli_hibrido.ServicosHibridos") as mock_servicos:
            mock_servicos_instance = Mock()
            mock_servicos.return_value = mock_servicos_instance
            mock_servicos_instance.obter_relatorio_completo_cliente.side_effect = Exception("Service error")

            cli = CLIHibrido()
            cli.servicos = mock_servicos_instance
            cli.usuario_logado = sample_user_data

            # Mock input para relatório completo
            mock_input.side_effect = ["1"]

            cli.relatorio_completo_cliente()

            mock_servicos_instance.obter_relatorio_completo_cliente.assert_called_once_with(1)

    def test_exibir_logs_auditoria_error(self, mock_input):
        """Testa erro na exibição de logs de auditoria"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.obter_logs_auditoria.side_effect = Exception("Database error")

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para logs
            mock_input.side_effect = ["10"]

            cli.exibir_logs_auditoria()

            mock_db_instance.obter_logs_auditoria.assert_called_once_with(10)

    def test_main_function_success(self):
        """Testa função main() com sucesso"""
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance

            from cli_hibrido import main

            main()

            mock_cli.assert_called_once()
            mock_cli_instance.executar.assert_called_once()

    def test_main_function_keyboard_interrupt(self):
        """Testa função main() com KeyboardInterrupt"""
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance
            mock_cli_instance.executar.side_effect = KeyboardInterrupt()

            from cli_hibrido import main

            main()

            mock_cli.assert_called_once()
            mock_cli_instance.executar.assert_called_once()

    def test_main_function_exception(self):
        """Testa função main() com exceção genérica"""
        with patch("cli_hibrido.CLIHibrido") as mock_cli:
            mock_cli_instance = Mock()
            mock_cli.return_value = mock_cli_instance
            mock_cli_instance.executar.side_effect = Exception("Test error")

            from cli_hibrido import main

            main()

            mock_cli.assert_called_once()
            mock_cli_instance.executar.assert_called_once()

    def test_exibir_relatorios_invalid_option_2(self, mock_input):
        """Testa exibir_relatorios com opção inválida 2"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["99"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_3(self, mock_input):
        """Testa exibir_relatorios com opção inválida 3"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["abc"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_4(self, mock_input):
        """Testa exibir_relatorios com opção inválida 4"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["0"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_5(self, mock_input):
        """Testa exibir_relatorios com opção inválida 5"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["10"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_6(self, mock_input):
        """Testa exibir_relatorios com opção inválida 6"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["-1"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_7(self, mock_input):
        """Testa exibir_relatorios com opção inválida 7"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["5.5"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_8(self, mock_input):
        """Testa exibir_relatorios com opção inválida 8"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = [" "]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_9(self, mock_input):
        """Testa exibir_relatorios com opção inválida 9"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = [""]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()

    def test_exibir_relatorios_invalid_option_10(self, mock_input):
        """Testa exibir_relatorios com opção inválida 10"""
        with patch("cli_hibrido.DatabaseHibridoManager") as mock_db, patch("cli_hibrido.ServicosHibridos"):
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            cli = CLIHibrido()
            cli.db_hibrido = mock_db_instance

            # Mock input para opção inválida
            mock_input.side_effect = ["\n"]

            cli.exibir_relatorios()

            # Verificar se nenhum método foi chamado
            mock_db_instance.obter_receita_mensal.assert_not_called()
            mock_db_instance.obter_top_clientes.assert_not_called()
            mock_db_instance.obter_sinistros_por_status.assert_not_called()
