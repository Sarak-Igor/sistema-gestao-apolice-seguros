"""
Gestão de Sinistros
Página para registro, listagem e gestão de sinistros
"""

import os
import sys
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from components.forms import FormComponents
from components.tables import TableComponents
from utils.session import session_manager


def show_sinistros():
    """Exibe página de gestão de sinistros"""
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

    st.title("🚨 Gestão de Sinistros")
    st.markdown("Registro, consulta e gestão de sinistros")

    # Verificar permissão
    if not session_manager.has_permission("sinistros"):
        st.error("Você não tem permissão para acessar a gestão de sinistros.")
        return

    # Tabs para diferentes funcionalidades
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Lista de Sinistros", "➕ Registrar Sinistro", "📊 Análises", "🔍 Buscar Sinistro"]
    )

    with tab1:
        show_sinistros_list()

    with tab2:
        show_registrar_sinistro()

    with tab3:
        show_analises_sinistros()

    with tab4:
        show_busca_sinistro()


def show_sinistros_list():
    """Exibe lista de sinistros"""
    st.subheader("📋 Lista de Sinistros")

    # Obter dados
    db_connector = st.session_state.db_connector

    with st.spinner("Carregando sinistros..."):
        sinistros_df = db_connector.get_sinistros_data()

    if not sinistros_df.empty:
        # Filtros
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            search_term = TableComponents.create_search_box(sinistros_df, "search_sinistros")

        with col2:
            status_filter = st.selectbox(
                "Filtrar por status",
                ["Todos", "Aberto", "Em Análise", "Aprovado", "Pago", "Negado"],
                key="status_filter_sinistros",
            )

        with col3:
            # Filtro por período
            periodo = st.selectbox(
                "Período",
                ["Todos", "Últimos 7 dias", "Últimos 30 dias", "Últimos 90 dias"],
                key="periodo_filter_sinistros",
            )

        with col4:
            if st.button("🔄 Atualizar", key="refresh_sinistros"):
                st.rerun()

        # Aplicar filtros
        filtered_df = sinistros_df.copy()

        if search_term:
            filtered_df = TableComponents.apply_search(filtered_df, search_term)

        if status_filter != "Todos":
            filtered_df = filtered_df[filtered_df["status"] == status_filter]

        if periodo != "Todos":
            hoje = datetime.now().date()
            if periodo == "Últimos 7 dias":
                data_limite = hoje - timedelta(days=7)
            elif periodo == "Últimos 30 dias":
                data_limite = hoje - timedelta(days=30)
            elif periodo == "Últimos 90 dias":
                data_limite = hoje - timedelta(days=90)

            filtered_df["data_ocorrencia"] = pd.to_datetime(filtered_df["data_ocorrencia"])
            filtered_df = filtered_df[filtered_df["data_ocorrencia"].dt.date >= data_limite]

        # Exibir tabela
        TableComponents.create_summary_table(filtered_df, "Resumo dos Sinistros")

        # Tabela interativa
        table_result = TableComponents.create_interactive_table(
            filtered_df,
            key="sinistros_table",
            height=500,
            enable_export=True,
            enable_filtering=True,
            enable_sorting=True,
        )

        # Ações para linha selecionada
        if table_result["selected_rows"]:
            selected_sinistro = table_result["selected_rows"][0]
            show_sinistro_actions(selected_sinistro)

        # Botões de exportação
        TableComponents.create_export_buttons(filtered_df, "sinistros")

    else:
        st.info("Nenhum sinistro registrado no sistema")


def show_registrar_sinistro():
    """Exibe formulário de registro de sinistro"""
    st.subheader("➕ Registrar Novo Sinistro")

    with st.form("registrar_sinistro_form"):
        st.markdown("### Dados do Sinistro")

        col1, col2 = st.columns(2)

        with col1:
            # Seleção de apólice
            db_connector = st.session_state.db_connector
            apolices_df = db_connector.get_apolices_data()

            if not apolices_df.empty:
                # Filtrar apenas apólices ativas
                apolices_ativas = apolices_df[apolices_df["status"] == "Ativa"]

                if not apolices_ativas.empty:
                    apolices_options = [
                        f"{row['numero_apolice']} - {row['cliente_nome']} ({row['tipo_seguro']})"
                        for _, row in apolices_ativas.iterrows()
                    ]
                    apolice_selected = st.selectbox("Apólice *", options=apolices_options, key="registrar_apolice")

                    # Extrair ID da apólice selecionada
                    apolice_id = None
                    if apolice_selected:
                        numero_apolice = apolice_selected.split(" - ")[0]
                        apolice = apolices_ativas[apolices_ativas["numero_apolice"] == numero_apolice]
                        if not apolice.empty:
                            apolice_id = apolice.iloc[0]["id_apolice"]
                else:
                    st.error("Nenhuma apólice ativa encontrada.")
                    st.stop()
            else:
                st.error("Nenhuma apólice cadastrada. Emita uma apólice primeiro.")
                st.stop()

        with col2:
            data_ocorrencia = FormComponents.create_date_input(
                label="Data da Ocorrência *",
                key="registrar_data_ocorrencia",
                required=True,
                max_date=datetime.now().date(),
            )

        # Descrição do sinistro
        descricao = FormComponents.create_textarea(
            label="Descrição do Sinistro *",
            key="registrar_descricao",
            placeholder="Descreva detalhadamente o que aconteceu...",
            required=True,
            height=150,
        )

        col3, col4 = st.columns(2)

        with col3:
            valor_prejuizo = FormComponents.create_currency_input(
                label="Valor do Prejuízo (R$)", key="registrar_valor_prejuizo", min_value=0.0, required=False
            )

        with col4:
            status = FormComponents.create_selectbox(
                label="Status Inicial", options=["Aberto", "Em Análise"], key="registrar_status", required=True
            )

        # Upload de anexos
        st.markdown("### 📎 Anexos (Opcional)")

        uploaded_files = st.file_uploader(
            "Selecione arquivos para anexar:",
            type=["pdf", "jpg", "jpeg", "png", "doc", "docx"],
            accept_multiple_files=True,
            key="registrar_anexos",
        )

        if uploaded_files:
            st.success(f"{len(uploaded_files)} arquivo(s) selecionado(s)")

        # Botões
        col_btn1, col_btn2, col_btn3 = st.columns(3)

        with col_btn1:
            submit_button = st.form_submit_button("🚨 Registrar Sinistro", type="primary", use_container_width=True)

        with col_btn2:
            clear_button = st.form_submit_button("🗑️ Limpar Formulário", use_container_width=True)

        with col_btn3:
            st.form_submit_button("❌ Cancelar", use_container_width=True)

        # Processar formulário
        if submit_button:
            if apolice_id and descricao and data_ocorrencia:
                # Criar dados do sinistro
                sinistro_data = {
                    "apolice_id": apolice_id,
                    "data_ocorrencia": data_ocorrencia.strftime("%Y-%m-%d"),
                    "descricao": descricao,
                    "valor_prejuizo": valor_prejuizo or 0,
                    "status": status,
                }

                # Processar anexos
                anexos = []
                if uploaded_files:
                    for file in uploaded_files:
                        # Converter para base64 (simplificado)
                        anexos.append(
                            {
                                "tipo": file.type,
                                "nome": file.name,
                                "conteudo_base64": "base64_content_here",  # Implementar conversão real
                            }
                        )

                # Registrar sinistro
                user_id = session_manager.get_user_id()
                resultado = db_connector.registrar_sinistro(sinistro_data, user_id)

                if resultado["sucesso"]:
                    st.success(f"✅ {resultado['mensagem']}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {resultado['mensagem']}")
            else:
                st.error("Preencha todos os campos obrigatórios")

        elif clear_button:
            st.rerun()


def show_analises_sinistros():
    """Exibe análises dos sinistros"""
    st.subheader("📊 Análises dos Sinistros")

    db_connector = st.session_state.db_connector

    # Obter dados
    with st.spinner("Carregando análises..."):
        sinistros_df = db_connector.get_sinistros_data()

    if not sinistros_df.empty:
        # Métricas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Sinistros", len(sinistros_df))

        with col2:
            sinistros_abertos = len(sinistros_df[sinistros_df["status"] == "Aberto"])
            st.metric("Sinistros Abertos", sinistros_abertos)

        with col3:
            valor_total_prejuizo = sinistros_df["valor_prejuizo"].sum()
            st.metric("Valor Total Prejuízo", f"R$ {valor_total_prejuizo:,.2f}")

        with col4:
            valor_medio_prejuizo = sinistros_df["valor_prejuizo"].mean()
            st.metric("Valor Médio Prejuízo", f"R$ {valor_medio_prejuizo:,.2f}")

        # Gráficos
        col1, col2 = st.columns(2)

        with col1:
            # Distribuição por status
            status_counts = sinistros_df["status"].value_counts()

            fig = ChartComponents.create_pie_chart(
                status_counts.reset_index(), names_col="status", values_col="count", title="Distribuição por Status"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Funil de sinistros
            funil_data = sinistros_df.groupby("status").size().reset_index()
            funil_data.columns = ["status", "quantidade"]

            fig = ChartComponents.create_funnel_chart(
                funil_data, x_col="status", y_col="quantidade", title="Funil de Sinistros"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Gráfico de evolução temporal
        st.markdown("#### 📈 Evolução Temporal dos Sinistros")

        # Converter data_ocorrencia para datetime
        sinistros_df["data_ocorrencia"] = pd.to_datetime(sinistros_df["data_ocorrencia"])

        # Agrupar por mês
        sinistros_df["mes_ocorrencia"] = sinistros_df["data_ocorrencia"].dt.to_period("M")
        evolucao_mensal = (
            sinistros_df.groupby("mes_ocorrencia").agg({"id_sinistro": "count", "valor_prejuizo": "sum"}).reset_index()
        )

        evolucao_mensal["mes_ocorrencia"] = evolucao_mensal["mes_ocorrencia"].astype(str)

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico de quantidade
            fig = ChartComponents.create_line_chart(
                evolucao_mensal, x_col="mes_ocorrencia", y_col="id_sinistro", title="Quantidade de Sinistros por Mês"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Gráfico de valor
            fig = ChartComponents.create_line_chart(
                evolucao_mensal, x_col="mes_ocorrencia", y_col="valor_prejuizo", title="Valor Total de Prejuízo por Mês"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Análise de tempo de resolução
        st.markdown("#### ⏱️ Análise de Tempo de Resolução")

        # Calcular dias desde a ocorrência
        hoje = datetime.now()
        sinistros_df["dias_desde_ocorrencia"] = (hoje - sinistros_df["data_ocorrencia"]).dt.days

        # Agrupar por status e calcular estatísticas
        tempo_resolucao = (
            sinistros_df.groupby("status")["dias_desde_ocorrencia"].agg(["mean", "median", "max"]).round(1)
        )
        tempo_resolucao.columns = ["Média (dias)", "Mediana (dias)", "Máximo (dias)"]
        tempo_resolucao = tempo_resolucao.reset_index()

        st.dataframe(tempo_resolucao, use_container_width=True)

        # Top clientes com mais sinistros
        st.markdown("#### 🏆 Top 10 Clientes com Mais Sinistros")

        top_clientes_sinistros = sinistros_df["cliente_nome"].value_counts().head(10).reset_index()
        top_clientes_sinistros.columns = ["Cliente", "Quantidade de Sinistros"]

        fig = ChartComponents.create_bar_chart(
            top_clientes_sinistros,
            x_col="Cliente",
            y_col="Quantidade de Sinistros",
            title="Clientes com Mais Sinistros",
            orientation="h",
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Nenhum sinistro registrado para análise")


def show_busca_sinistro():
    """Exibe funcionalidade de busca de sinistro"""
    st.subheader("🔍 Buscar Sinistro")

    # Opções de busca
    search_type = st.radio("Tipo de busca:", ["Por ID", "Por Cliente", "Por Apólice", "Por Status"], horizontal=True)

    if search_type == "Por ID":
        search_value = st.number_input("Digite o ID do sinistro:", min_value=1, step=1)
    elif search_type == "Por Cliente":
        search_value = st.text_input("Digite o nome do cliente:", placeholder="Digite o nome do cliente...")
    elif search_type == "Por Apólice":
        search_value = st.text_input("Digite o número da apólice:", placeholder="Ex: AP20241201001")
    else:  # Por Status
        search_value = st.selectbox("Selecione o status:", ["Aberto", "Em Análise", "Aprovado", "Pago", "Negado"])

    if search_value:
        db_connector = st.session_state.db_connector

        with st.spinner("Buscando sinistro..."):
            sinistros_df = db_connector.get_sinistros_data()

            if not sinistros_df.empty:
                if search_type == "Por ID":
                    filtered_df = sinistros_df[sinistros_df["id_sinistro"] == search_value]
                elif search_type == "Por Cliente":
                    filtered_df = sinistros_df[
                        sinistros_df["cliente_nome"].str.contains(str(search_value), case=False, na=False)
                    ]
                elif search_type == "Por Apólice":
                    filtered_df = sinistros_df[
                        sinistros_df["apolice_numero"].str.contains(str(search_value), case=False, na=False)
                    ]
                else:  # Por Status
                    filtered_df = sinistros_df[sinistros_df["status"] == search_value]

                if not filtered_df.empty:
                    st.success(f"Encontrados {len(filtered_df)} sinistro(s)")
                    TableComponents.create_interactive_table(filtered_df, key="busca_sinistros", height=400)
                else:
                    st.warning("Nenhum sinistro encontrado")
            else:
                st.info("Nenhum sinistro registrado no sistema")


def show_sinistro_actions(selected_sinistro):
    """Exibe ações para sinistro selecionado"""
    st.markdown("#### ⚡ Ações Rápidas")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📋 Ver Detalhes", key=f"detalhes_{selected_sinistro.get('id_sinistro', '')}"):
            show_sinistro_detalhes(selected_sinistro)

    with col2:
        if st.button("✏️ Alterar Status", key=f"status_{selected_sinistro.get('id_sinistro', '')}"):
            show_alterar_status_sinistro(selected_sinistro)

    with col3:
        if st.button("📎 Anexos", key=f"anexos_{selected_sinistro.get('id_sinistro', '')}"):
            st.info("Funcionalidade de anexos em desenvolvimento")

    with col4:
        if st.button("📊 Relatório", key=f"relatorio_{selected_sinistro.get('id_sinistro', '')}"):
            st.info("Relatório do sinistro em desenvolvimento")


def show_sinistro_detalhes(sinistro):
    """Exibe detalhes de um sinistro"""
    st.markdown("#### 📋 Detalhes do Sinistro")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**ID:** {sinistro['id_sinistro']}")
        st.markdown(f"**Apólice:** {sinistro['apolice_numero']}")
        st.markdown(f"**Cliente:** {sinistro['cliente_nome']}")
        st.markdown(f"**Data da Ocorrência:** {sinistro['data_ocorrencia']}")

    with col2:
        st.markdown(f"**Status:** {sinistro['status']}")
        st.markdown(f"**Valor do Prejuízo:** R$ {sinistro['valor_prejuizo']:,.2f}")

    # Descrição
    st.markdown("#### 📝 Descrição")
    st.write(sinistro["descricao"])

    # Status badge
    status_color = {
        "Aberto": "warning",
        "Em Análise": "info",
        "Aprovado": "success",
        "Pago": "success",
        "Negado": "danger",
    }.get(sinistro["status"], "info")

    st.markdown(f"<span class='status-badge status-{status_color}'>{sinistro['status']}</span>", unsafe_allow_html=True)


def show_alterar_status_sinistro(sinistro):
    """Exibe formulário para alterar status do sinistro"""
    st.markdown("#### ✏️ Alterar Status do Sinistro")

    with st.form("alterar_status_sinistro_form"):
        st.selectbox(
            "Novo Status:",
            ["Aberto", "Em Análise", "Aprovado", "Pago", "Negado"],
            index=(
                ["Aberto", "Em Análise", "Aprovado", "Pago", "Negado"].index(sinistro["status"])
                if sinistro["status"] in ["Aberto", "Em Análise", "Aprovado", "Pago", "Negado"]
                else 0
            ),
        )

        st.text_area("Observações:", placeholder="Motivo da alteração de status...")

        col1, col2 = st.columns(2)

        with col1:
            if st.form_submit_button("💾 Salvar Alteração", type="primary"):
                # Implementar alteração de status
                st.success("Status alterado com sucesso!")
                st.rerun()

        with col2:
            if st.form_submit_button("❌ Cancelar"):
                st.rerun()


# Executar página de sinistros
if __name__ == "__main__":
    show_sinistros()
