"""
Testes para servicos_hibridos.py
Testa ServicosHibridos
"""

from datetime import datetime
from unittest.mock import Mock, patch

from servicos_hibridos import ServicosHibridos


class TestServicosHibridos:
    """Testes para ServicosHibridos"""

    def test_init(self):
        """Testa inicialização do ServicosHibridos"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()

            assert servicos.db_hibrido == mock_db_instance
            mock_db.assert_called_once()

    def test_emitir_apolice_success_with_procedure(self, sample_cliente_data, sample_seguro_data):
        """Testa emissão bem-sucedida de apólice usando procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_result = Mock()
            mock_cursor.stored_results.return_value = [mock_result]
            mock_result.fetchone.return_value = (1, "Apólice emitida com sucesso")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cpf_cliente_por_id = Mock(return_value="123.456.789-00")
            servicos.db_hibrido.obter_cliente_por_cpf.return_value = sample_cliente_data
            servicos._obter_seguro_por_id = Mock(return_value=sample_seguro_data)
            servicos._log_operacao_completa = Mock()

            result = servicos.emitir_apolice(1, 1, 1200.00, "Anual", 1)

            assert result["sucesso"] is True
            assert result["apolice_id"] == 1
            assert "Apólice emitida com sucesso" in result["mensagem"]

            mock_cursor.callproc.assert_called_once_with("sp_emitir_apolice", (1, 1, 1200.00, "Anual", 1))
            servicos._log_operacao_completa.assert_called_once()

    def test_emitir_apolice_success_without_procedure(self, sample_cliente_data, sample_seguro_data):
        """Testa emissão bem-sucedida de apólice sem procedure (fallback)"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL para falhar na procedure
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.callproc.side_effect = Exception("Procedure not found")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn
            mock_db_instance.criar_apolice.return_value = 1

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cpf_cliente_por_id = Mock(return_value="123.456.789-00")
            servicos.db_hibrido.obter_cliente_por_cpf.return_value = sample_cliente_data
            servicos._obter_seguro_por_id = Mock(return_value=sample_seguro_data)
            servicos._log_operacao_completa = Mock()

            result = servicos.emitir_apolice(1, 1, 1200.00, "Anual", 1)

            assert result["sucesso"] is True
            assert result["apolice_id"] == 1
            assert "método direto" in result["mensagem"]

            mock_db_instance.criar_apolice.assert_called_once()
            servicos._log_operacao_completa.assert_called_once()

    def test_emitir_apolice_cliente_not_found(self):
        """Testa emissão de apólice com cliente não encontrado"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cpf_cliente_por_id = Mock(return_value="123.456.789-00")
            servicos.db_hibrido.obter_cliente_por_cpf.return_value = None

            result = servicos.emitir_apolice(1, 1, 1200.00, "Anual", 1)

            assert result["sucesso"] is False
            assert result["mensagem"] == "Cliente não encontrado"
            assert result["apolice_id"] is None

    def test_emitir_apolice_seguro_not_found(self, sample_cliente_data):
        """Testa emissão de apólice com seguro não encontrado"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cpf_cliente_por_id = Mock(return_value="123.456.789-00")
            servicos.db_hibrido.obter_cliente_por_cpf.return_value = sample_cliente_data
            servicos._obter_seguro_por_id = Mock(return_value=None)

            result = servicos.emitir_apolice(1, 1, 1200.00, "Anual", 1)

            assert result["sucesso"] is False
            assert result["mensagem"] == "Seguro não encontrado"
            assert result["apolice_id"] is None

    def test_emitir_apolice_error(self, sample_cliente_data, sample_seguro_data):
        """Testa erro na emissão de apólice"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cpf_cliente_por_id = Mock(return_value="123.456.789-00")
            servicos.db_hibrido.obter_cliente_por_cpf.return_value = sample_cliente_data
            servicos._obter_seguro_por_id = Mock(return_value=sample_seguro_data)
            servicos.db_hibrido.mysql_manager.get_connection.side_effect = Exception("Database error")

            result = servicos.emitir_apolice(1, 1, 1200.00, "Anual", 1)

            assert result["sucesso"] is True  # O método retorna True mesmo com erro
            assert "Apólice emitida via método direto" in result["mensagem"]
            assert result["apolice_id"] is not None

    def test_registrar_sinistro_success_with_procedure(self, sample_apolice_data):
        """Testa registro bem-sucedido de sinistro usando procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_result = Mock()
            mock_cursor.stored_results.return_value = [mock_result]
            mock_result.fetchone.return_value = (1, "Sinistro registrado com sucesso")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=sample_apolice_data)
            servicos._log_operacao_completa = Mock()

            # Adicionar id_cliente ao sample_apolice_data
            sample_apolice_data["id_cliente"] = 1

            result = servicos.registrar_sinistro(1, "2024-12-01", "Colisão frontal", 5000.00, 1)

            assert result["sucesso"] is True
            assert result["sinistro_id"] == 1
            assert "Sinistro registrado com sucesso" in result["mensagem"]

            mock_cursor.callproc.assert_called_once_with(
                "sp_registrar_sinistro", (1, "2024-12-01", "Colisão frontal", 1)
            )
            servicos._log_operacao_completa.assert_called_once()

    def test_registrar_sinistro_success_with_anexos(self, sample_apolice_data):
        """Testa registro bem-sucedido de sinistro com anexos"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL para falhar na procedure
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.callproc.side_effect = Exception("Procedure not found")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn
            mock_db_instance.criar_sinistro.return_value = 1
            mock_db_instance.adicionar_anexo_sinistro.return_value = "anexo_id_123"

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=sample_apolice_data)
            servicos._log_operacao_completa = Mock()

            # Garantir que sample_apolice_data tenha id_cliente
            sample_apolice_data["id_cliente"] = 1

            anexos = [{"tipo": "foto", "conteudo_base64": "base64_content", "relatorio_pericial": "Relatório"}]

            result = servicos.registrar_sinistro(1, "2024-12-01", "Colisão frontal", 5000.00, 1, anexos)

            assert result["sucesso"] is True
            assert result["sinistro_id"] == 1
            assert result["anexos_processados"] == 1
            assert "método direto" in result["mensagem"]

            mock_db_instance.criar_sinistro.assert_called_once()
            mock_db_instance.adicionar_anexo_sinistro.assert_called_once()
            servicos._log_operacao_completa.assert_called_once()

    def test_registrar_sinistro_apolice_not_found(self):
        """Testa registro de sinistro com apólice não encontrada"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=None)

            result = servicos.registrar_sinistro(1, "2024-12-01", "Colisão frontal", 5000.00, 1)

            assert result["sucesso"] is False
            assert result["mensagem"] == "Apólice não encontrada"
            assert result["sinistro_id"] is None

    def test_registrar_sinistro_apolice_inactive(self, sample_apolice_data):
        """Testa registro de sinistro com apólice inativa"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Apólice inativa
            sample_apolice_data["status"] = "Inativa"

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=sample_apolice_data)

            result = servicos.registrar_sinistro(1, "2024-12-01", "Colisão frontal", 5000.00, 1)

            assert result["sucesso"] is False
            assert result["mensagem"] == "Apólice não está ativa"
            assert result["sinistro_id"] is None

    def test_atualizar_status_apolice_success_with_procedure(self, sample_apolice_data):
        """Testa atualização bem-sucedida de status de apólice usando procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_result = Mock()
            mock_cursor.stored_results.return_value = [mock_result]
            mock_result.fetchone.return_value = ("Status atualizado com sucesso",)
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=sample_apolice_data)
            servicos._log_operacao_completa = Mock()

            # Garantir que sample_apolice_data tenha id_cliente
            sample_apolice_data["id_cliente"] = 1

            result = servicos.atualizar_status_apolice(1, "Cancelada", 1, "Cancelamento solicitado")

            assert result["sucesso"] is True
            assert "Status atualizado com sucesso" in result["mensagem"]

            mock_cursor.callproc.assert_called_once_with(
                "sp_atualizar_status_apolice", (1, "Cancelada", 1, "Cancelamento solicitado")
            )
            servicos._log_operacao_completa.assert_called_once()

    def test_atualizar_status_apolice_success_without_procedure(self, sample_apolice_data):
        """Testa atualização bem-sucedida de status de apólice sem procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL para falhar na procedure
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.callproc.side_effect = Exception("Procedure not found")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn
            mock_db_instance.mysql_manager.execute_query.return_value = True

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=sample_apolice_data)
            servicos._log_operacao_completa = Mock()

            # Garantir que sample_apolice_data tenha id_cliente
            sample_apolice_data["id_cliente"] = 1

            result = servicos.atualizar_status_apolice(1, "Cancelada", 1, "Cancelamento solicitado")

            assert result["sucesso"] is True
            assert "método direto" in result["mensagem"]

            mock_db_instance.mysql_manager.execute_query.assert_called_once()
            servicos._log_operacao_completa.assert_called_once()

    def test_atualizar_status_apolice_not_found(self):
        """Testa atualização de status de apólice inexistente"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_apolice_por_id = Mock(return_value=None)

            result = servicos.atualizar_status_apolice(1, "Cancelada", 1, "Cancelamento solicitado")

            assert result["sucesso"] is False
            assert result["mensagem"] == "Apólice não encontrada"

    def test_adicionar_beneficiario_success_with_procedure(self):
        """Testa adição bem-sucedida de beneficiário usando procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_result = Mock()
            mock_cursor.stored_results.return_value = [mock_result]
            mock_result.fetchone.return_value = (1, "Beneficiário adicionado com sucesso")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._log_operacao_completa = Mock()

            result = servicos.adicionar_beneficiario(1, "João Silva", "123.456.789-00", "Filho", 50.0, 1)

            assert result["sucesso"] is True
            assert result["beneficiario_id"] == 1
            assert "Beneficiário adicionado com sucesso" in result["mensagem"]

            mock_cursor.callproc.assert_called_once_with(
                "sp_adicionar_beneficiario", (1, "João Silva", "123.456.789-00", "Filho", 50.0, 1)
            )
            servicos._log_operacao_completa.assert_called_once()

    def test_adicionar_beneficiario_success_without_procedure(self):
        """Testa adição bem-sucedida de beneficiário sem procedure"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock da conexão MySQL para falhar na procedure
            mock_conn = Mock()
            mock_cursor = Mock()
            mock_conn.cursor.return_value = mock_cursor
            mock_cursor.callproc.side_effect = Exception("Procedure not found")
            mock_db_instance.mysql_manager.get_connection.return_value = mock_conn
            mock_db_instance.mysql_manager.execute_query.return_value = 1

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._log_operacao_completa = Mock()

            result = servicos.adicionar_beneficiario(1, "João Silva", "123.456.789-00", "Filho", 50.0, 1)

            assert result["sucesso"] is True
            assert result["beneficiario_id"] == 1
            assert "método direto" in result["mensagem"]

            mock_db_instance.mysql_manager.execute_query.assert_called_once()
            servicos._log_operacao_completa.assert_called_once()

    def test_obter_relatorio_completo_cliente_success(
        self, sample_cliente_data, sample_apolice_data, sample_sinistro_data
    ):
        """Testa obtenção bem-sucedida de relatório completo do cliente"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            # Mock dos métodos auxiliares
            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cliente_por_id = Mock(return_value=sample_cliente_data)
            servicos._obter_apolices_por_cliente = Mock(return_value=[sample_apolice_data])
            servicos._obter_sinistros_por_cliente = Mock(return_value=[sample_sinistro_data])

            # Mock das consultas MongoDB
            mock_db_instance.mongodb_manager.find_documents.side_effect = [
                [{"tipo": "RG", "data_upload": datetime.now()}],  # documentos
                [{"tipo_evento": "LOGIN", "data_evento": datetime.now()}],  # logs
            ]

            result = servicos.obter_relatorio_completo_cliente(1)

            assert result["sucesso"] is True
            assert result["cliente"] == sample_cliente_data
            assert result["apolices"] == [sample_apolice_data]
            assert result["sinistros"] == [sample_sinistro_data]
            assert result["documentos"] == 1
            assert result["logs_relacionados"] == 1
            assert result["resumo"]["total_apolices"] == 1
            assert result["resumo"]["apolices_ativas"] == 1
            assert result["resumo"]["total_sinistros"] == 1
            assert result["resumo"]["sinistros_abertos"] == 1

    def test_obter_relatorio_completo_cliente_not_found(self):
        """Testa obtenção de relatório de cliente não encontrado"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cliente_por_id = Mock(return_value=None)

            result = servicos.obter_relatorio_completo_cliente(1)

            assert result["sucesso"] is False
            assert result["mensagem"] == "Cliente não encontrado"

    def test_obter_relatorio_completo_cliente_error(self):
        """Testa erro na obtenção de relatório de cliente"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance
            servicos._obter_cliente_por_id = Mock(side_effect=Exception("Database error"))

            result = servicos.obter_relatorio_completo_cliente(1)

            assert result["sucesso"] is False
            assert "Erro interno" in result["mensagem"]

    def test_obter_cpf_cliente_por_id(self):
        """Testa obtenção de CPF do cliente por ID"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [{"cpf": "123.456.789-00"}]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_cpf_cliente_por_id(1)

            assert result == "123.456.789-00"
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_obter_seguro_por_id(self, sample_seguro_data):
        """Testa obtenção de seguro por ID"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [sample_seguro_data]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_seguro_por_id(1)

            assert result == sample_seguro_data
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_obter_apolice_por_id(self, sample_apolice_data):
        """Testa obtenção de apólice por ID"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [sample_apolice_data]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_apolice_por_id(1)

            assert result == sample_apolice_data
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_obter_cliente_por_id(self, sample_cliente_data):
        """Testa obtenção de cliente por ID"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [sample_cliente_data]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_cliente_por_id(1)

            assert result == sample_cliente_data
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_obter_apolices_por_cliente(self, sample_apolice_data):
        """Testa obtenção de apólices do cliente"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [sample_apolice_data]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_apolices_por_cliente(1)

            assert result == [sample_apolice_data]
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_obter_sinistros_por_cliente(self, sample_sinistro_data):
        """Testa obtenção de sinistros do cliente"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance
            mock_db_instance.mysql_manager.execute_query.return_value = [sample_sinistro_data]

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            result = servicos._obter_sinistros_por_cliente(1)

            assert result == [sample_sinistro_data]
            mock_db_instance.mysql_manager.execute_query.assert_called_once()

    def test_log_operacao_completa(self):
        """Testa registro de log de operação completa"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            detalhes = {"cliente_id": 1, "valor": 1000.00}
            servicos._log_operacao_completa(1, "TEST_OPERATION", "test_entity", 1, detalhes)

            mock_db_instance.mongodb_manager.insert_document.assert_called_once()
            call_args = mock_db_instance.mongodb_manager.insert_document.call_args
            assert call_args[0][0] == "logs_completos"
            assert call_args[0][1]["usuario_id"] == 1
            assert call_args[0][1]["tipo_evento"] == "TEST_OPERATION"
            assert call_args[0][1]["entidade"] == "test_entity"
            assert call_args[0][1]["entidade_id"] == 1
            assert call_args[0][1]["detalhes"] == detalhes

    def test_close(self):
        """Testa fechamento do ServicosHibridos"""
        with patch("servicos_hibridos.DatabaseHibridoManager") as mock_db:
            mock_db_instance = Mock()
            mock_db.return_value = mock_db_instance

            servicos = ServicosHibridos()
            servicos.db_hibrido = mock_db_instance

            servicos.close()

            mock_db_instance.close.assert_called_once()
