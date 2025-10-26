"""
Auditoria e Logs
Página para visualização de logs e auditoria do sistema
"""

import os
import sys
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from components.tables import TableComponents
from utils.session import session_manager


def show_auditoria():
    """Exibe página de auditoria"""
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

    st.title("🔍 Auditoria e Logs")
    st.markdown("Visualização de logs de auditoria e atividade do sistema")

    # Verificar permissão
    if not session_manager.has_permission("auditoria"):
        st.error("Você não tem permissão para acessar a auditoria.")
        return

    # Tabs para diferentes funcionalidades
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Timeline de Eventos", "👥 Atividade por Usuário", "📊 Estatísticas", "🔍 Busca Avançada"]
    )

    with tab1:
        show_timeline_eventos()

    with tab2:
        show_atividade_usuario()

    with tab3:
        show_estatisticas_auditoria()

    with tab4:
        show_busca_avancada()


def show_timeline_eventos():
    """Exibe timeline de eventos"""
    st.subheader("📋 Timeline de Eventos")

    # Filtros
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        limite = st.number_input(
            "Limite de registros:", min_value=10, max_value=1000, value=100, step=10, key="timeline_limite"
        )

    with col2:
        tipo_evento = st.selectbox(
            "Tipo de evento:", ["Todos", "CREATE", "UPDATE", "DELETE", "LOGIN", "LOGOUT"], key="timeline_tipo"
        )

    with col3:
        entidade = st.selectbox(
            "Entidade:", ["Todas", "cliente", "apolice", "sinistro", "usuario"], key="timeline_entidade"
        )

    with col4:
        if st.button("🔄 Atualizar", key="refresh_timeline"):
            st.rerun()

    # Obter logs
    db_connector = st.session_state.db_connector

    with st.spinner("Carregando logs de auditoria..."):
        logs_df = db_connector.get_logs_auditoria(limite)

    if not logs_df.empty:
        # Aplicar filtros
        filtered_df = logs_df.copy()

        if tipo_evento != "Todos":
            filtered_df = filtered_df[filtered_df["tipo_evento"] == tipo_evento]

        if entidade != "Todas":
            filtered_df = filtered_df[filtered_df["entidade"] == entidade]

        # Converter data
        filtered_df["data_evento"] = pd.to_datetime(filtered_df["data_evento"])
        filtered_df = filtered_df.sort_values("data_evento", ascending=False)

        # Exibir timeline
        st.markdown(f"#### 📅 Últimos {len(filtered_df)} Eventos")

        # Tabela de eventos
        table_result = TableComponents.create_interactive_table(
            filtered_df,
            key="timeline_table",
            height=600,
            enable_export=True,
            enable_filtering=True,
            enable_sorting=True,
        )

        # Detalhes do evento selecionado
        if table_result["selected_rows"]:
            selected_event = table_result["selected_rows"][0]
            show_detalhes_evento(selected_event)

        # Botões de exportação
        try:
            # Limpar dados antes de exportar para evitar erros de encoding
            filtered_df_clean = filtered_df.copy()
            for col in filtered_df_clean.columns:
                if filtered_df_clean[col].dtype == "object":
                    filtered_df_clean[col] = (
                        filtered_df_clean[col]
                        .astype(str)
                        .apply(lambda x: x.encode("utf-8", "ignore").decode("utf-8") if isinstance(x, str) else x)
                    )
            TableComponents.create_export_buttons(filtered_df_clean, "timeline_auditoria")
        except Exception as e:
            st.warning(f"Erro ao preparar exportação: {e}")
            # Fallback: exportar sem limpeza
            TableComponents.create_export_buttons(filtered_df, "timeline_auditoria")

    else:
        st.info("Nenhum log de auditoria encontrado")


def show_detalhes_evento(evento):
    """Exibe detalhes de um evento"""
    st.markdown("#### 📋 Detalhes do Evento")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Data/Hora:** {evento['data_evento']}")
        st.markdown(f"**Usuário ID:** {evento['usuario_id']}")
        st.markdown(f"**Tipo de Evento:** {evento['tipo_evento']}")
        st.markdown(f"**Entidade:** {evento['entidade']}")

    with col2:
        st.markdown(f"**IP de Origem:** {evento.get('ip_origem', 'N/A')}")
        st.markdown(f"**User Agent:** {evento.get('user_agent', 'N/A')}")
        st.markdown(f"**Timestamp:** {evento.get('timestamp', 'N/A')}")

    # Descrição
    st.markdown("#### 📝 Descrição")
    st.write(evento["descricao"])

    # Detalhes adicionais
    if "detalhes" in evento and evento["detalhes"]:
        st.markdown("#### 🔍 Detalhes Adicionais")
        st.json(evento["detalhes"])


def show_atividade_usuario():
    """Exibe atividade por usuário"""
    st.subheader("👥 Atividade por Usuário")

    # Obter logs
    db_connector = st.session_state.db_connector

    with st.spinner("Carregando atividade por usuário..."):
        logs_df = db_connector.get_logs_auditoria(1000)  # Mais registros para análise

    if not logs_df.empty:
        # Análise por usuário
        atividade_usuario = (
            logs_df.groupby("usuario_id")
            .agg({"tipo_evento": "count", "entidade": lambda x: x.nunique(), "data_evento": ["min", "max"]})
            .round(2)
        )

        atividade_usuario.columns = ["Total Eventos", "Entidades Afetadas", "Primeira Atividade", "Última Atividade"]
        atividade_usuario = atividade_usuario.reset_index()

        # Ordenar por total de eventos
        atividade_usuario = atividade_usuario.sort_values("Total Eventos", ascending=False)

        # Métricas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_usuarios = len(atividade_usuario)
            st.metric("Usuários Ativos", total_usuarios)

        with col2:
            total_eventos = atividade_usuario["Total Eventos"].sum()
            st.metric("Total de Eventos", total_eventos)

        with col3:
            evento_medio = atividade_usuario["Total Eventos"].mean()
            st.metric("Eventos por Usuário", f"{evento_medio:.1f}")

        with col4:
            usuario_mais_ativo = atividade_usuario.iloc[0]["usuario_id"]
            st.metric("Usuário Mais Ativo", f"ID: {usuario_mais_ativo}")

        # Gráfico de atividade por usuário
        st.markdown("#### 📊 Atividade por Usuário")

        fig = ChartComponents.create_bar_chart(
            atividade_usuario.head(10), x_col="usuario_id", y_col="Total Eventos", title="Top 10 Usuários Mais Ativos"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Tabela de atividade
        st.markdown("#### 📋 Detalhes da Atividade")

        # Formatar datas
        atividade_display = atividade_usuario.copy()
        atividade_display["Primeira Atividade"] = pd.to_datetime(atividade_display["Primeira Atividade"]).dt.strftime(
            "%d/%m/%Y %H:%M"
        )
        atividade_display["Última Atividade"] = pd.to_datetime(atividade_display["Última Atividade"]).dt.strftime(
            "%d/%m/%Y %H:%M"
        )

        TableComponents.create_interactive_table(
            atividade_display, key="atividade_usuario_table", height=400, enable_export=True
        )

        # Análise de tipos de operação por usuário
        st.markdown("#### 🔍 Tipos de Operação por Usuário")

        operacoes_usuario = logs_df.groupby(["usuario_id", "tipo_evento"]).size().reset_index(name="quantidade")
        operacoes_pivot = operacoes_usuario.pivot(
            index="usuario_id", columns="tipo_evento", values="quantidade"
        ).fillna(0)

        if not operacoes_pivot.empty:
            st.dataframe(operacoes_pivot, use_container_width=True)

        # Exportar
        TableComponents.create_export_buttons(atividade_usuario, "atividade_usuario")

    else:
        st.info("Nenhum log de auditoria encontrado para análise")


def show_estatisticas_auditoria():
    """Exibe estatísticas de auditoria"""
    st.subheader("📊 Estatísticas de Auditoria")

    # Filtros de período
    col1, col2 = st.columns(2)

    with col1:
        periodo = st.selectbox(
            "Período:", ["Últimos 7 dias", "Últimos 30 dias", "Últimos 90 dias", "Último ano"], key="stats_periodo"
        )

    with col2:
        if st.button("📊 Gerar Estatísticas", key="btn_gerar_stats"):
            generate_audit_stats(periodo)


def generate_audit_stats(periodo):
    """Gera estatísticas de auditoria"""
    db_connector = st.session_state.db_connector

    with st.spinner("Gerando estatísticas..."):
        # Obter logs
        logs_df = db_connector.get_logs_auditoria(5000)  # Mais registros para estatísticas

        if not logs_df.empty:
            # Converter data
            logs_df["data_evento"] = pd.to_datetime(logs_df["data_evento"])

            # Aplicar filtro de período
            hoje = datetime.now()
            if periodo == "Últimos 7 dias":
                data_limite = hoje - timedelta(days=7)
            elif periodo == "Últimos 30 dias":
                data_limite = hoje - timedelta(days=30)
            elif periodo == "Últimos 90 dias":
                data_limite = hoje - timedelta(days=90)
            elif periodo == "Último ano":
                data_limite = hoje - timedelta(days=365)

            logs_filtrados = logs_df[logs_df["data_evento"] >= data_limite]

            if not logs_filtrados.empty:
                # Estatísticas gerais
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    total_eventos = len(logs_filtrados)
                    st.metric("Total de Eventos", total_eventos)

                with col2:
                    usuarios_unicos = logs_filtrados["usuario_id"].nunique()
                    st.metric("Usuários Únicos", usuarios_unicos)

                with col3:
                    entidades_afetadas = logs_filtrados["entidade"].nunique()
                    st.metric("Entidades Afetadas", entidades_afetadas)

                with col4:
                    tipos_evento = logs_filtrados["tipo_evento"].nunique()
                    st.metric("Tipos de Evento", tipos_evento)

                # Gráficos
                col1, col2 = st.columns(2)

                with col1:
                    # Eventos por tipo
                    eventos_tipo = logs_filtrados["tipo_evento"].value_counts()

                    fig = ChartComponents.create_bar_chart(
                        eventos_tipo.reset_index(), x_col="tipo_evento", y_col="count", title="Eventos por Tipo"
                    )
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    # Eventos por entidade
                    eventos_entidade = logs_filtrados["entidade"].value_counts()

                    fig = ChartComponents.create_pie_chart(
                        eventos_entidade.reset_index(),
                        names_col="entidade",
                        values_col="count",
                        title="Eventos por Entidade",
                    )
                    st.plotly_chart(fig, use_container_width=True)

                # Evolução temporal
                st.markdown("#### 📈 Evolução Temporal")

                # Agrupar por dia
                logs_filtrados["dia"] = logs_filtrados["data_evento"].dt.date
                evolucao_diaria = logs_filtrados.groupby("dia").size().reset_index(name="eventos")

                fig = ChartComponents.create_line_chart(
                    evolucao_diaria, x_col="dia", y_col="eventos", title="Eventos por Dia"
                )
                st.plotly_chart(fig, use_container_width=True)

                # Top usuários
                st.markdown("#### 🏆 Top Usuários Mais Ativos")

                top_usuarios = logs_filtrados["usuario_id"].value_counts().head(10).reset_index()
                top_usuarios.columns = ["Usuário ID", "Eventos"]

                fig = ChartComponents.create_bar_chart(
                    top_usuarios,
                    x_col="Usuário ID",
                    y_col="Eventos",
                    title="Top 10 Usuários Mais Ativos",
                    orientation="h",
                )
                st.plotly_chart(fig, use_container_width=True)

                # Tabela de resumo
                st.markdown("#### 📋 Resumo Estatístico")

                resumo_stats = {
                    "Métrica": [
                        "Total de Eventos",
                        "Usuários Únicos",
                        "Entidades Afetadas",
                        "Tipos de Evento",
                        "Eventos por Dia (Média)",
                        "Usuário Mais Ativo",
                        "Entidade Mais Afetada",
                        "Tipo de Evento Mais Comum",
                    ],
                    "Valor": [
                        total_eventos,
                        usuarios_unicos,
                        entidades_afetadas,
                        tipos_evento,
                        f"{total_eventos / len(evolucao_diaria):.1f}",
                        top_usuarios.iloc[0]["Usuário ID"] if not top_usuarios.empty else "N/A",
                        eventos_entidade.index[0] if not eventos_entidade.empty else "N/A",
                        eventos_tipo.index[0] if not eventos_tipo.empty else "N/A",
                    ],
                }

                resumo_df = pd.DataFrame(resumo_stats)
                st.dataframe(resumo_df, use_container_width=True)

                # Exportar estatísticas
                if st.button("📥 Exportar Estatísticas", key="export_stats"):
                    TableComponents.create_export_buttons(resumo_df, f"estatisticas_auditoria_{periodo}")

            else:
                st.info(f"Nenhum evento encontrado para o período: {periodo}")

        else:
            st.info("Nenhum log de auditoria disponível")


def show_busca_avancada():
    """Exibe busca avançada de logs"""
    st.subheader("🔍 Busca Avançada")

    with st.form("busca_avancada_form"):
        col1, col2 = st.columns(2)

        with col1:
            usuario_id = st.number_input("ID do Usuário:", min_value=1, step=1, key="busca_usuario_id")

            tipo_evento = st.text_input(
                "Tipo de Evento:", placeholder="Ex: CREATE, UPDATE, DELETE", key="busca_tipo_evento"
            )

        with col2:
            entidade = st.text_input("Entidade:", placeholder="Ex: cliente, apolice, sinistro", key="busca_entidade")

            descricao = st.text_input(
                "Descrição (contém):", placeholder="Palavra-chave na descrição", key="busca_descricao"
            )

        # Filtros de data
        st.markdown("#### 📅 Filtros de Data")

        col3, col4 = st.columns(2)

        with col3:
            data_inicio = st.date_input(
                "Data de Início:", value=datetime.now().date() - timedelta(days=30), key="busca_data_inicio"
            )

        with col4:
            data_fim = st.date_input("Data de Fim:", value=datetime.now().date(), key="busca_data_fim")

        # Botões
        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.form_submit_button("🔍 Buscar", type="primary"):
                perform_advanced_search(usuario_id, tipo_evento, entidade, descricao, data_inicio, data_fim)

        with col_btn2:
            if st.form_submit_button("🗑️ Limpar Filtros"):
                st.rerun()


def perform_advanced_search(usuario_id, tipo_evento, entidade, descricao, data_inicio, data_fim):
    """Executa busca avançada"""
    db_connector = st.session_state.db_connector

    with st.spinner("Executando busca..."):
        # Obter logs
        logs_df = db_connector.get_logs_auditoria(10000)  # Busca em mais registros

        if not logs_df.empty:
            # Aplicar filtros
            filtered_df = logs_df.copy()

            # Converter data
            filtered_df["data_evento"] = pd.to_datetime(filtered_df["data_evento"])
            filtered_df["data_evento_date"] = filtered_df["data_evento"].dt.date

            # Filtro por usuário
            if usuario_id:
                filtered_df = filtered_df[filtered_df["usuario_id"] == usuario_id]

            # Filtro por tipo de evento
            if tipo_evento:
                filtered_df = filtered_df[filtered_df["tipo_evento"].str.contains(tipo_evento, case=False, na=False)]

            # Filtro por entidade
            if entidade:
                filtered_df = filtered_df[filtered_df["entidade"].str.contains(entidade, case=False, na=False)]

            # Filtro por descrição
            if descricao:
                filtered_df = filtered_df[filtered_df["descricao"].str.contains(descricao, case=False, na=False)]

            # Filtro por data
            filtered_df = filtered_df[
                (filtered_df["data_evento_date"] >= data_inicio) & (filtered_df["data_evento_date"] <= data_fim)
            ]

            # Exibir resultados
            if not filtered_df.empty:
                st.success(f"Encontrados {len(filtered_df)} registro(s)")

                # Tabela de resultados
                TableComponents.create_interactive_table(
                    filtered_df,
                    key="busca_avancada_table",
                    height=500,
                    enable_export=True,
                    enable_filtering=True,
                    enable_sorting=True,
                )

                # Estatísticas da busca
                st.markdown("#### 📊 Estatísticas da Busca")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Registros Encontrados", len(filtered_df))

                with col2:
                    usuarios_unicos = filtered_df["usuario_id"].nunique()
                    st.metric("Usuários Únicos", usuarios_unicos)

                with col3:
                    tipos_unicos = filtered_df["tipo_evento"].nunique()
                    st.metric("Tipos de Evento", tipos_unicos)

                with col4:
                    entidades_unicas = filtered_df["entidade"].nunique()
                    st.metric("Entidades", entidades_unicas)

                # Exportar resultados
                TableComponents.create_export_buttons(filtered_df, "busca_avancada")

            else:
                st.warning("Nenhum registro encontrado com os filtros aplicados")

        else:
            st.info("Nenhum log de auditoria disponível para busca")


# Executar página de auditoria
if __name__ == "__main__":
    show_auditoria()
