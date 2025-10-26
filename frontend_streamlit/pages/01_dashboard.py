"""
Dashboard Executivo
Página principal com KPIs e visualizações
"""

import os
import sys

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from components.tables import TableComponents
from utils.session import session_manager


def show_dashboard():
    """Exibe dashboard executivo"""
    # Verificar autenticação
    if not session_manager.is_authenticated():
        st.warning("Você precisa fazer login primeiro!")
        st.switch_page("app.py")
        st.stop()

    # Verificar timeout
    if not session_manager.check_session_timeout():
        st.error("Sessão expirada. Faça login novamente.")
        session_manager.logout()
        st.switch_page("app.py")
        st.stop()

    # Atualizar atividade
    session_manager.update_activity()

    st.title("🏠 Dashboard Executivo")
    st.markdown("Visão geral do sistema de gerenciamento de apólices")

    # Verificar permissão
    if not session_manager.has_permission("dashboard"):
        st.error("Você não tem permissão para acessar o dashboard.")
        return

    # Obter dados
    db_connector = st.session_state.db_connector

    # KPIs principais
    with st.spinner("Carregando dados..."):
        kpis = db_connector.get_dashboard_kpis()

    # Exibir KPIs
    show_kpi_cards(kpis)

    # Gráficos principais
    col1, col2 = st.columns(2)

    with col1:
        show_receita_chart(db_connector)

    with col2:
        show_apolices_tipo_chart(db_connector)

    # Gráficos secundários
    col3, col4 = st.columns(2)

    with col3:
        show_sinistros_status_chart(db_connector)

    with col4:
        show_top_clientes_chart(db_connector)

    # Tabelas de resumo
    st.markdown("---")
    show_summary_tables(db_connector)


def show_kpi_cards(kpis):
    """Exibe cards de KPIs"""
    st.subheader("📊 Indicadores Principais")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(label="👥 Total Clientes", value=f"{kpis['total_clientes']:,}", delta=None)

    with col2:
        st.metric(label="📄 Apólices Ativas", value=f"{kpis['total_apolices_ativas']:,}", delta=None)

    with col3:
        st.metric(label="🚨 Total Sinistros", value=f"{kpis['total_sinistros']:,}", delta=None)

    with col4:
        st.metric(label="💰 Receita Total", value=f"R$ {kpis['receita_total']:,.2f}", delta=None)

    with col5:
        st.metric(label="📈 Taxa Sinistralidade", value=f"{kpis['taxa_sinistralidade']:.1f}%", delta=None)


def show_receita_chart(db_connector):
    """Exibe gráfico de receita mensal"""
    st.subheader("📈 Receita Mensal")

    # Obter dados
    receita_data = db_connector.get_receita_mensal_data(12)

    if not receita_data.empty:
        # Criar gráfico
        fig = ChartComponents.create_line_chart(
            receita_data, x_col="mes", y_col="receita", title="Receita por Mês", color=ChartComponents.COLORS["primary"]
        )

        # Formatar eixos
        fig.update_layout(xaxis_title="Mês", yaxis_title="Receita (R$)", yaxis_tickformat=".2f")

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum dado de receita disponível")


def show_apolices_tipo_chart(db_connector):
    """Exibe gráfico de apólices por tipo"""
    st.subheader("📊 Apólices por Tipo")

    # Obter dados
    apolices_data = db_connector.get_apolices_por_tipo_data()

    if not apolices_data.empty:
        # Criar gráfico de pizza
        fig = ChartComponents.create_pie_chart(
            apolices_data, names_col="tipo_seguro", values_col="quantidade", title="Distribuição por Tipo"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum dado de apólices disponível")


def show_sinistros_status_chart(db_connector):
    """Exibe gráfico de sinistros por status"""
    st.subheader("🚨 Sinistros por Status")

    # Obter dados
    sinistros_data = db_connector.get_sinistros_por_status_data()

    if not sinistros_data.empty:
        # Criar gráfico de barras
        fig = ChartComponents.create_bar_chart(
            sinistros_data, x_col="status", y_col="quantidade", title="Sinistros por Status"
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum dado de sinistros disponível")


def show_top_clientes_chart(db_connector):
    """Exibe gráfico dos top clientes"""
    st.subheader("🏆 Top 10 Clientes")

    # Obter dados
    clientes_data = db_connector.get_top_clientes_data(10)

    if not clientes_data.empty:
        # Criar gráfico de barras horizontais
        fig = ChartComponents.create_bar_chart(
            clientes_data,
            x_col="nome",
            y_col="valor_total_premios",
            title="Clientes por Valor de Prêmios",
            orientation="h",
        )

        # Limitar nomes para melhor visualização
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=400)

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum dado de clientes disponível")


def show_summary_tables(db_connector):
    """Exibe tabelas de resumo"""
    st.subheader("📋 Resumos Detalhados")

    # Tabs para diferentes resumos
    tab1, tab2, tab3 = st.tabs(["📄 Apólices Vencendo", "🚨 Sinistros Pendentes", "📊 Atividade Recente"])

    with tab1:
        show_apolices_vencendo_table(db_connector)

    with tab2:
        show_sinistros_pendentes_table(db_connector)

    with tab3:
        show_atividade_recente_table(db_connector)


def show_apolices_vencendo_table(db_connector):
    """Exibe tabela de apólices vencendo"""
    st.markdown("#### Apólices Vencendo nos Próximos 30 Dias")

    # Obter dados (implementar método no database_connector)
    try:
        query = """
            SELECT
                a.id_apolice as apolice,
                c.nome as cliente,
                s.tipo_seguro,
                a.data_emissao,
                a.valor_premio,
                DATEDIFF(a.data_vencimento, CURDATE()) as dias_para_vencer
            FROM apolice a
            JOIN cliente c ON a.id_cliente = c.id_cliente
            JOIN seguro s ON a.id_seguro = s.id_seguro
            WHERE a.status = 'Ativa'
            AND a.data_vencimento BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 30 DAY)
            ORDER BY a.data_vencimento ASC
            LIMIT 20
        """

        result = db_connector.db_hibrido.mysql_manager.execute_query(query)
        df = pd.DataFrame(result)

        if not df.empty:
            # Formatar colunas
            df["data_emissao"] = pd.to_datetime(df["data_emissao"]).dt.strftime("%d/%m/%Y")
            df["valor_premio"] = df["valor_premio"].apply(lambda x: f"R$ {x:,.2f}")
            df["dias_para_vencer"] = df["dias_para_vencer"].apply(lambda x: f"{x} dias")

            # Exibir tabela
            TableComponents.create_interactive_table(df, key="apolices_vencendo", height=300)
        else:
            st.info("Nenhuma apólice vencendo nos próximos 30 dias")

    except Exception as e:
        st.error(f"Erro ao carregar apólices vencendo: {e}")


def show_sinistros_pendentes_table(db_connector):
    """Exibe tabela de sinistros pendentes"""
    st.markdown("#### Sinistros Pendentes")

    try:
        query = """
            SELECT
                s.id_sinistro,
                a.numero as apolice,
                c.nome as cliente,
                s.data_ocorrencia,
                s.status,
                s.descricao,
                DATEDIFF(CURDATE(), s.data_ocorrencia) as dias_pendente
            FROM sinistro s
            JOIN apolice a ON s.id_apolice = a.id_apolice
            JOIN cliente c ON a.id_cliente = c.id_cliente
            WHERE s.status IN ('Aberto', 'Em Análise')
            ORDER BY s.data_ocorrencia ASC
            LIMIT 20
        """

        result = db_connector.db_hibrido.mysql_manager.execute_query(query)
        df = pd.DataFrame(result)

        if not df.empty:
            # Formatar colunas
            df["data_ocorrencia"] = pd.to_datetime(df["data_ocorrencia"]).dt.strftime("%d/%m/%Y")
            df["descricao"] = df["descricao"].str[:50] + "..."  # Truncar descrição

            # Exibir tabela
            TableComponents.create_interactive_table(df, key="sinistros_pendentes", height=300)
        else:
            st.info("Nenhum sinistro pendente")

    except Exception as e:
        st.error(f"Erro ao carregar sinistros pendentes: {e}")


def show_atividade_recente_table(db_connector):
    """Exibe tabela de atividade recente"""
    st.markdown("#### Atividade Recente do Sistema")

    try:
        # Obter logs recentes do MongoDB
        logs = db_connector.get_logs_auditoria(20)

        if not logs.empty:
            # Formatar dados
            logs["data_evento"] = pd.to_datetime(logs["data_evento"]).dt.strftime("%d/%m/%Y %H:%M")
            logs["descricao"] = logs["descricao"].str[:60] + "..."  # Truncar descrição

            # Selecionar colunas relevantes
            display_cols = ["data_evento", "tipo_evento", "entidade", "descricao"]
            logs_display = logs[display_cols].copy()

            # Exibir tabela
            TableComponents.create_interactive_table(logs_display, key="atividade_recente", height=300)
        else:
            st.info("Nenhuma atividade recente registrada")

    except Exception as e:
        st.error(f"Erro ao carregar atividade recente: {e}")


# Função para atualizar dados
@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_dashboard_data():
    """Obtém dados do dashboard com cache"""
    db_connector = st.session_state.db_connector
    return {
        "kpis": db_connector.get_dashboard_kpis(),
        "receita": db_connector.get_receita_mensal_data(12),
        "apolices_tipo": db_connector.get_apolices_por_tipo_data(),
        "sinistros_status": db_connector.get_sinistros_por_status_data(),
        "top_clientes": db_connector.get_top_clientes_data(10),
    }


# Executar dashboard
if __name__ == "__main__":
    show_dashboard()
