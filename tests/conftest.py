"""
Fixtures compartilhadas para testes do Sistema Híbrido de Seguros
"""

import contextlib
import os
import tempfile
from datetime import date, datetime
from unittest.mock import Mock, patch

import pytest


# Mock de dados de teste
@pytest.fixture
def mock_mysql_config():
    """Configuração mock do MySQL"""
    return {
        "host": "localhost",
        "port": 3306,
        "user": "test_user",
        "password": "test_password",
        "database": "test_db",
        "charset": "utf8mb4",
        "autocommit": True,
        "raise_on_warnings": True,
    }


@pytest.fixture
def mock_mongodb_config():
    """Configuração mock do MongoDB"""
    return {
        "host": "localhost",
        "port": 27017,
        "database": "test_somposeguros_mongo",
        "username": "",
        "password": "",
        "auth_source": "admin",
    }


@pytest.fixture
def mock_mysql_connection():
    """Mock da conexão MySQL"""
    mock_conn = Mock()
    mock_cursor = Mock()
    mock_conn.cursor.return_value = mock_cursor
    mock_conn.is_connected.return_value = True
    mock_conn.close.return_value = None
    return mock_conn


@pytest.fixture
def mock_mongodb_client():
    """Mock do cliente MongoDB"""
    mock_client = Mock()
    mock_db = Mock()
    mock_collection = Mock()

    # Configurar __getitem__ corretamente
    mock_client.__getitem__ = Mock(return_value=mock_db)
    mock_db.__getitem__ = Mock(return_value=mock_collection)
    mock_client.admin.command.return_value = {"ok": 1}
    mock_client.close.return_value = None

    return mock_client


@pytest.fixture
def sample_user_data():
    """Dados de exemplo para usuário"""
    return {
        "id_usuario": 1,
        "id": 1,  # Campo necessário para CLI
        "nome_usuario": "test_user",
        "nome_completo": "Test User",
        "perfil": "usuario",
        "perfil_acesso": "admin",  # Campo necessário para database
        "senha_hash": "hashed_password",  # Campo necessário para auth
        "email": "test@example.com",  # Campo necessário para auth
        "ativo": True,
    }


@pytest.fixture
def sample_cliente_data():
    """Dados de exemplo para cliente"""
    return {
        "id_cliente": 1,
        "nome": "João Silva",
        "cpf": "123.456.789-00",
        "data_nascimento": "1990-01-01",
        "endereco": "Rua Teste, 123",
        "telefone": "(11) 99999-9999",
        "email": "joao@teste.com",
    }


@pytest.fixture
def sample_seguro_data():
    """Dados de exemplo para seguro"""
    return {
        "id_seguro": 1,
        "tipo_seguro": "Auto",
        "valor_segurado": 50000.00,
        "detalhes_especificos": "Seguro de automóvel completo",
    }


@pytest.fixture
def sample_apolice_data():
    """Dados de exemplo para apólice"""
    return {
        "id_apolice": 1,
        "numero": "AP20241201001",
        "cliente_id": 1,
        "id_cliente": 1,  # Campo necessário para serviços
        "seguro_id": 1,
        "status": "Ativa",
        "premio": 1200.00,
        "data_emissao": date.today(),
    }


@pytest.fixture
def sample_sinistro_data():
    """Dados de exemplo para sinistro"""
    return {
        "id_sinistro": 1,
        "apolice_id": 1,
        "data_ocorrencia": "2024-12-01",
        "descricao": "Colisão frontal",
        "status": "Aberto",
        "valor_prejuizo": 5000.00,
    }


@pytest.fixture
def sample_log_data():
    """Dados de exemplo para log de auditoria"""
    return {
        "usuario_id": 1,
        "data_evento": datetime.now(),
        "tipo_evento": "LOGIN",
        "descricao": "Login realizado",
        "entidade": "usuario",
        "detalhes": {"ip": "127.0.0.1"},
        "ip_origem": "127.0.0.1",
        "user_agent": "Sistema Híbrido",
        "timestamp": datetime.now().isoformat(),
    }


@pytest.fixture
def mock_database_hibrido():
    """Mock do DatabaseHibridoManager"""
    with patch("database_hibrido.DatabaseHibridoManager") as mock:
        mock_instance = Mock()
        mock.return_value = mock_instance

        # Configurar métodos de retorno
        mock_instance.validar_login.return_value = sample_user_data()
        mock_instance.criar_cliente.return_value = 1
        mock_instance.listar_clientes.return_value = [sample_cliente_data()]
        mock_instance.obter_cliente_por_cpf.return_value = sample_cliente_data()
        mock_instance.criar_seguro.return_value = 1
        mock_instance.criar_apolice.return_value = 1
        mock_instance.criar_sinistro.return_value = 1
        mock_instance.obter_logs_auditoria.return_value = [sample_log_data()]
        mock_instance.obter_receita_mensal.return_value = 10000.00
        mock_instance.obter_top_clientes.return_value = [sample_cliente_data()]
        mock_instance.obter_sinistros_por_status.return_value = [
            {"status": "Aberto", "quantidade": 5, "total_prejuizo": 25000.00}
        ]

        yield mock_instance


@pytest.fixture
def mock_auth_manager():
    """Mock do AuthManager"""
    with patch("auth_hibrido.AuthManager") as mock:
        mock_instance = Mock()
        mock.return_value = mock_instance

        # Configurar métodos de retorno
        mock_instance.validar_login.return_value = sample_user_data()
        mock_instance.criar_usuario.return_value = True
        mock_instance.listar_usuarios.return_value = [sample_user_data()]
        mock_instance.desativar_usuario.return_value = True
        mock_instance.hash_password.return_value = "hashed_password"

        yield mock_instance


@pytest.fixture
def mock_servicos_hibridos():
    """Mock do ServicosHibridos"""
    with patch("servicos_hibridos.ServicosHibridos") as mock:
        mock_instance = Mock()
        mock.return_value = mock_instance

        # Configurar métodos de retorno
        mock_instance.emitir_apolice.return_value = {
            "sucesso": True,
            "mensagem": "Apólice emitida com sucesso",
            "apolice_id": 1,
        }
        mock_instance.registrar_sinistro.return_value = {
            "sucesso": True,
            "mensagem": "Sinistro registrado com sucesso",
            "sinistro_id": 1,
        }
        mock_instance.atualizar_status_apolice.return_value = {
            "sucesso": True,
            "mensagem": "Status atualizado com sucesso",
        }
        mock_instance.adicionar_beneficiario.return_value = {
            "sucesso": True,
            "mensagem": "Beneficiário adicionado com sucesso",
            "beneficiario_id": 1,
        }
        mock_instance.obter_relatorio_completo_cliente.return_value = {
            "sucesso": True,
            "cliente": sample_cliente_data(),
            "resumo": {"total_apolices": 2, "apolices_ativas": 1, "total_sinistros": 1, "sinistros_abertos": 1},
        }

        yield mock_instance


@pytest.fixture
def temp_config_file():
    """Arquivo de configuração temporário"""
    config_content = """
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=test_user
MYSQL_PASSWORD=test_password
MYSQL_DATABASE=test_db

MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=test_somposeguros_mongo
MONGODB_USERNAME=
MONGODB_PASSWORD=
MONGODB_AUTH_SOURCE=admin
"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as f:
        f.write(config_content)
        temp_file = f.name

    yield temp_file

    # Cleanup
    with contextlib.suppress(OSError):
        os.unlink(temp_file)


@pytest.fixture
def mock_tkinter():
    """Mock do tkinter para testes de interface"""
    with patch("tkinter.Tk") as mock_tk, patch("tkinter.ttk"), patch("tkinter.messagebox"), patch(
        "ttkthemes.ThemedTk"
    ) as mock_themed_tk:

        # Configurar mocks para evitar recursão
        mock_tk.return_value = Mock()
        mock_themed_tk.return_value = Mock()

        yield


@pytest.fixture
def mock_input():
    """Mock do input() para testes CLI"""
    with patch("builtins.input") as mock:
        mock.return_value = "test_input"
        yield mock


@pytest.fixture
def mock_print():
    """Mock do print() para testes CLI"""
    with patch("builtins.print") as mock:
        yield mock


# Fixtures para Streamlit
@pytest.fixture
def mock_streamlit():
    """Mock do Streamlit para testes do frontend"""
    with patch("streamlit.session_state") as mock_session, patch("streamlit.write") as mock_write, patch(
        "streamlit.selectbox"
    ) as mock_selectbox, patch("streamlit.text_input") as mock_text_input, patch(
        "streamlit.button"
    ) as mock_button, patch(
        "streamlit.success"
    ) as mock_success, patch(
        "streamlit.error"
    ) as mock_error, patch(
        "streamlit.dataframe"
    ) as mock_dataframe, patch(
        "streamlit.plotly_chart"
    ) as mock_plotly, patch(
        "streamlit.sidebar"
    ) as mock_sidebar, patch(
        "streamlit.markdown"
    ) as mock_markdown, patch(
        "streamlit.title"
    ) as mock_title, patch(
        "streamlit.metric"
    ) as mock_metric:

        # Configurar session_state como um dicionário
        mock_session.authenticated = False
        mock_session.user_info = None
        mock_session.login_attempts = 0
        mock_session.last_activity = None

        yield {
            "session_state": mock_session,
            "write": mock_write,
            "selectbox": mock_selectbox,
            "text_input": mock_text_input,
            "button": mock_button,
            "success": mock_success,
            "error": mock_error,
            "dataframe": mock_dataframe,
            "plotly_chart": mock_plotly,
            "sidebar": mock_sidebar,
            "markdown": mock_markdown,
            "title": mock_title,
            "metric": mock_metric,
        }


@pytest.fixture
def mock_streamlit_session():
    """Mock específico do session_state do Streamlit"""
    with patch("streamlit.session_state") as mock_session:
        # Configurar valores padrão
        mock_session.authenticated = False
        mock_session.user_info = None
        mock_session.login_attempts = 0
        mock_session.last_activity = None
        mock_session.db_connector = None
        mock_session.current_page = "dashboard"
        mock_session.filters = {}
        mock_session.selected_client = None
        mock_session.selected_apolice = None
        mock_session.selected_sinistro = None

        yield mock_session


@pytest.fixture
def mock_pandas():
    """Mock do pandas para testes"""
    with patch("pandas.DataFrame") as mock_df, patch("pandas.read_sql") as mock_read_sql, patch(
        "pandas.to_datetime"
    ) as mock_to_datetime, patch("pandas.Series") as mock_series:

        yield {
            "DataFrame": mock_df,
            "read_sql": mock_read_sql,
            "to_datetime": mock_to_datetime,
            "Series": mock_series,
        }


@pytest.fixture
def mock_plotly():
    """Mock do plotly para testes"""
    with patch("plotly.express.bar") as mock_bar, patch("plotly.express.line") as mock_line, patch(
        "plotly.express.pie"
    ) as mock_pie, patch("plotly.express.scatter") as mock_scatter, patch(
        "plotly.graph_objects.Figure"
    ) as mock_figure, patch(
        "plotly.graph_objects.Bar"
    ) as mock_bar_obj, patch(
        "plotly.graph_objects.Line"
    ) as mock_line_obj, patch(
        "plotly.graph_objects.Pie"
    ) as mock_pie_obj, patch(
        "plotly.graph_objects.Scatter"
    ) as mock_scatter_obj:

        yield {
            "bar": mock_bar,
            "line": mock_line,
            "pie": mock_pie,
            "scatter": mock_scatter,
            "Figure": mock_figure,
            "Bar": mock_bar_obj,
            "Line": mock_line_obj,
            "Pie": mock_pie_obj,
            "Scatter": mock_scatter_obj,
        }


@pytest.fixture
def mock_datetime():
    """Mock do datetime para testes"""
    with patch("datetime.datetime") as mock_dt, patch("datetime.date") as mock_date, patch(
        "datetime.time"
    ) as mock_time, patch("datetime.timedelta") as mock_timedelta:

        # Configurar valores padrão
        mock_dt.now.return_value = datetime(2024, 12, 1, 10, 30, 0)
        mock_dt.today.return_value = date(2024, 12, 1)
        mock_dt.strptime.return_value = datetime(2024, 12, 1, 10, 30, 0)
        mock_dt.strftime.return_value = "2024-12-01 10:30:00"

        yield {
            "datetime": mock_dt,
            "date": mock_date,
            "time": mock_time,
            "timedelta": mock_timedelta,
        }
