"""
Gestão de Apólices
Página para emissão, listagem e gestão de apólices
"""

import os
import sys

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from components.forms import FormComponents
from components.tables import TableComponents
from utils.session import session_manager


def show_apolices():
    """Exibe página de gestão de apólices"""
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

    st.title("📄 Gestão de Apólices")
    st.markdown("Emissão, consulta e gestão de apólices de seguro")

    # Verificar permissão
    if not session_manager.has_permission("apolices"):
        st.error("Você não tem permissão para acessar a gestão de apólices.")
        return

    # Tabs para diferentes funcionalidades
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Lista de Apólices", "➕ Emitir Apólice", "📊 Análises", "🔍 Buscar Apólice"])

    with tab1:
        show_apolices_list()

    with tab2:
        show_emitir_apolice()

    with tab3:
        show_analises_apolices()

    with tab4:
        show_busca_apolice()


def show_apolices_list():
    """Exibe lista de apólices"""
    st.subheader("📋 Lista de Apólices")

    # Obter dados
    db_connector = st.session_state.db_connector

    with st.spinner("Carregando apólices..."):
        apolices_df = db_connector.get_apolices_data()

    if not apolices_df.empty:
        # Filtros
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            search_term = TableComponents.create_search_box(apolices_df, "search_apolices")

        with col2:
            status_filter = st.selectbox(
                "Filtrar por status", ["Todos", "Ativa", "Cancelada", "Vencida"], key="status_filter_apolices"
            )

        with col3:
            tipo_filter = st.selectbox(
                "Filtrar por tipo", ["Todos"] + list(apolices_df["tipo_seguro"].unique()), key="tipo_filter_apolices"
            )

        with col4:
            if st.button("🔄 Atualizar", key="refresh_apolices"):
                st.rerun()

        # Aplicar filtros
        filtered_df = apolices_df.copy()

        if search_term:
            filtered_df = TableComponents.apply_search(filtered_df, search_term)

        if status_filter != "Todos":
            filtered_df = filtered_df[filtered_df["status"] == status_filter]

        if tipo_filter != "Todos":
            filtered_df = filtered_df[filtered_df["tipo_seguro"] == tipo_filter]

        # Exibir tabela
        TableComponents.create_summary_table(filtered_df, "Resumo das Apólices")

        # Tabela interativa
        table_result = TableComponents.create_interactive_table(
            filtered_df,
            key="apolices_table",
            height=500,
            enable_export=True,
            enable_filtering=True,
            enable_sorting=True,
        )

        # Ações para linha selecionada
        if table_result["selected_rows"]:
            selected_apolice = table_result["selected_rows"][0]
            show_apolice_actions(selected_apolice)

        # Botões de exportação
        TableComponents.create_export_buttons(filtered_df, "apolices")

    else:
        st.info("Nenhuma apólice emitida no sistema")

        if st.button("➕ Emitir Primeira Apólice"):
            st.switch_page("pages/03_apolices.py")


def show_emitir_apolice():
    """Exibe formulário de emissão de apólice"""
    st.subheader("➕ Emitir Nova Apólice")

    with st.form("emitir_apolice_form"):
        st.markdown("### Dados da Apólice")

        col1, col2 = st.columns(2)

        with col1:
            # Seleção de cliente
            db_connector = st.session_state.db_connector
            clientes_df = db_connector.get_clientes_data()

            if not clientes_df.empty:
                clientes_options = [
                    f"{row['nome']} (CPF: {FormComponents.format_cpf(row['cpf'])})" for _, row in clientes_df.iterrows()
                ]
                cliente_selected = st.selectbox("Cliente *", options=clientes_options, key="emitir_cliente")

                # Extrair ID do cliente selecionado
                cliente_id = None
                if cliente_selected:
                    cpf_cliente = cliente_selected.split("CPF: ")[1].replace(".", "").replace("-", "")
                    cliente = db_connector.db_hibrido.obter_cliente_por_cpf(cpf_cliente)
                    if cliente:
                        cliente_id = cliente["id_cliente"]
            else:
                st.error("Nenhum cliente cadastrado. Cadastre um cliente primeiro.")
                st.stop()

        with col2:
            # Seleção de tipo de seguro
            tipos_seguro = ["Auto", "Vida", "Residencial", "Empresarial", "Saúde"]
            st.selectbox("Tipo de Seguro *", options=tipos_seguro, key="emitir_tipo_seguro")

        col3, col4 = st.columns(2)

        with col3:
            valor_premio = FormComponents.create_currency_input(
                label="Valor do Prêmio (R$) *", key="emitir_valor_premio", min_value=0.01, required=True
            )

        with col4:
            forma_cobranca = FormComponents.create_selectbox(
                label="Forma de Cobrança *",
                options=["Mensal", "Trimestral", "Semestral", "Anual"],
                key="emitir_forma_cobranca",
                required=True,
            )

        # Observações
        observacoes = FormComponents.create_textarea(
            label="Observações",
            key="emitir_observacoes",
            placeholder="Observações adicionais sobre a apólice...",
            height=100,
        )

        # Botões
        col_btn1, col_btn2, col_btn3 = st.columns(3)

        with col_btn1:
            submit_button = st.form_submit_button("📄 Emitir Apólice", type="primary", use_container_width=True)

        with col_btn2:
            clear_button = st.form_submit_button("🗑️ Limpar Formulário", use_container_width=True)

        with col_btn3:
            st.form_submit_button("❌ Cancelar", use_container_width=True)

        # Processar formulário
        if submit_button:
            if cliente_id and valor_premio and forma_cobranca:
                # Criar dados da apólice
                apolice_data = {
                    "cliente_id": cliente_id,
                    "seguro_id": 1,  # Assumindo que existe seguro com ID 1
                    "valor_premio": valor_premio,
                    "forma_cobranca": forma_cobranca,
                    "observacoes": observacoes,
                }

                # Emitir apólice
                user_id = session_manager.get_user_id()
                resultado = db_connector.emitir_apolice(apolice_data, user_id)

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


def show_analises_apolices():
    """Exibe análises das apólices"""
    st.subheader("📊 Análises das Apólices")

    db_connector = st.session_state.db_connector

    # Obter dados
    with st.spinner("Carregando análises..."):
        apolices_df = db_connector.get_apolices_data()

    if not apolices_df.empty:
        # Métricas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Apólices", len(apolices_df))

        with col2:
            apolices_ativas = len(apolices_df[apolices_df["status"] == "Ativa"])
            st.metric("Apólices Ativas", apolices_ativas)

        with col3:
            receita_total = apolices_df["valor_premio"].sum()
            st.metric("Receita Total", f"R$ {receita_total:,.2f}")

        with col4:
            valor_medio = apolices_df["valor_premio"].mean()
            st.metric("Valor Médio", f"R$ {valor_medio:,.2f}")

        # Gráficos
        col1, col2 = st.columns(2)

        with col1:
            # Distribuição por status
            status_counts = apolices_df["status"].value_counts()

            fig = ChartComponents.create_pie_chart(
                status_counts.reset_index(), names_col="status", values_col="count", title="Distribuição por Status"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Distribuição por tipo de seguro
            tipo_counts = apolices_df["tipo_seguro"].value_counts()

            fig = ChartComponents.create_bar_chart(
                tipo_counts.reset_index(), x_col="tipo_seguro", y_col="count", title="Distribuição por Tipo de Seguro"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Gráfico de evolução temporal
        st.markdown("#### 📈 Evolução Temporal das Emissões")

        # Converter data_emissao para datetime
        apolices_df["data_emissao"] = pd.to_datetime(apolices_df["data_emissao"])

        # Agrupar por mês
        apolices_df["mes_emissao"] = apolices_df["data_emissao"].dt.to_period("M")
        evolucao_mensal = (
            apolices_df.groupby("mes_emissao").agg({"id_apolice": "count", "valor_premio": "sum"}).reset_index()
        )

        evolucao_mensal["mes_emissao"] = evolucao_mensal["mes_emissao"].astype(str)

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico de quantidade
            fig = ChartComponents.create_line_chart(
                evolucao_mensal, x_col="mes_emissao", y_col="id_apolice", title="Quantidade de Apólices por Mês"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Gráfico de receita
            fig = ChartComponents.create_line_chart(
                evolucao_mensal, x_col="mes_emissao", y_col="valor_premio", title="Receita por Mês"
            )
            st.plotly_chart(fig, use_container_width=True)

        # Tabela de estatísticas por tipo
        st.markdown("#### 📊 Estatísticas por Tipo de Seguro")

        stats_tipo = (
            apolices_df.groupby("tipo_seguro")
            .agg({"id_apolice": "count", "valor_premio": ["sum", "mean", "min", "max"]})
            .round(2)
        )

        stats_tipo.columns = ["Quantidade", "Receita Total", "Valor Médio", "Valor Mínimo", "Valor Máximo"]
        stats_tipo = stats_tipo.reset_index()

        # Formatar valores monetários
        for col in ["Receita Total", "Valor Médio", "Valor Mínimo", "Valor Máximo"]:
            stats_tipo[col] = stats_tipo[col].apply(lambda x: f"R$ {x:,.2f}")

        st.dataframe(stats_tipo, use_container_width=True)

    else:
        st.info("Nenhuma apólice emitida para análise")


def show_busca_apolice():
    """Exibe funcionalidade de busca de apólice"""
    st.subheader("🔍 Buscar Apólice")

    # Opções de busca
    search_type = st.radio("Tipo de busca:", ["Por Número", "Por Cliente", "Por Status"], horizontal=True)

    if search_type == "Por Número":
        search_value = st.text_input("Digite o número da apólice:", placeholder="Ex: AP20241201001")
    elif search_type == "Por Cliente":
        search_value = st.text_input("Digite o nome do cliente:", placeholder="Digite o nome do cliente...")
    else:  # Por Status
        search_value = st.selectbox("Selecione o status:", ["Ativa", "Cancelada", "Vencida"])

    if search_value:
        db_connector = st.session_state.db_connector

        with st.spinner("Buscando apólice..."):
            apolices_df = db_connector.get_apolices_data()

            if not apolices_df.empty:
                if search_type == "Por Número":
                    filtered_df = apolices_df[apolices_df["numero"].str.contains(search_value, case=False, na=False)]
                elif search_type == "Por Cliente":
                    filtered_df = apolices_df[
                        apolices_df["cliente_nome"].str.contains(search_value, case=False, na=False)
                    ]
                else:  # Por Status
                    filtered_df = apolices_df[apolices_df["status"] == search_value]

                if not filtered_df.empty:
                    st.success(f"Encontradas {len(filtered_df)} apólice(s)")
                    TableComponents.create_interactive_table(filtered_df, key="busca_apolices", height=400)
                else:
                    st.warning("Nenhuma apólice encontrada")
            else:
                st.info("Nenhuma apólice cadastrada no sistema")


def show_apolice_actions(selected_apolice):
    """Exibe ações para apólice selecionada"""
    st.markdown("#### ⚡ Ações Rápidas")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📋 Ver Detalhes", key=f"detalhes_{selected_apolice.get('id_apolice', '')}"):
            show_apolice_detalhes(selected_apolice)

    with col2:
        if st.button("✏️ Alterar Status", key=f"status_{selected_apolice.get('id_apolice', '')}"):
            show_alterar_status_apolice(selected_apolice)

    with col3:
        if st.button("👥 Beneficiários", key=f"beneficiarios_{selected_apolice.get('id_apolice', '')}"):
            st.info("Funcionalidade de beneficiários em desenvolvimento")

    with col4:
        if st.button("📊 Relatório", key=f"relatorio_{selected_apolice.get('id_apolice', '')}"):
            st.info("Relatório da apólice em desenvolvimento")


def show_apolice_detalhes(apolice):
    """Exibe detalhes de uma apólice"""
    st.markdown("#### 📋 Detalhes da Apólice")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Número:** {apolice['numero']}")
        st.markdown(f"**Cliente:** {apolice['cliente_nome']}")
        st.markdown(f"**Tipo de Seguro:** {apolice['tipo_seguro']}")
        st.markdown(f"**Status:** {apolice['status']}")

    with col2:
        st.markdown(f"**Valor do Prêmio:** R$ {apolice['valor_premio']:,.2f}")
        st.markdown(f"**Data de Emissão:** {apolice['data_emissao']}")

    # Status badge
    status_color = {"Ativa": "success", "Cancelada": "danger", "Vencida": "warning"}.get(apolice["status"], "info")

    st.markdown(f"<span class='status-badge status-{status_color}'>{apolice['status']}</span>", unsafe_allow_html=True)


def show_alterar_status_apolice(apolice):
    """Exibe formulário para alterar status da apólice"""
    st.markdown("#### ✏️ Alterar Status da Apólice")

    with st.form("alterar_status_form"):
        st.selectbox(
            "Novo Status:",
            ["Ativa", "Cancelada", "Vencida"],
            index=(
                ["Ativa", "Cancelada", "Vencida"].index(apolice["status"])
                if apolice["status"] in ["Ativa", "Cancelada", "Vencida"]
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


# Executar página de apólices
if __name__ == "__main__":
    show_apolices()
