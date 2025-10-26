"""
Gestão de Clientes
Página para cadastro, listagem e gestão de clientes
"""

import os
import sys
from datetime import datetime

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from components.forms import FormComponents
from components.tables import TableComponents
from utils.session import session_manager


def show_clientes():
    """Exibe página de gestão de clientes"""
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

    st.title("👥 Gestão de Clientes")
    st.markdown("Cadastro, consulta e gestão de clientes do sistema")

    # Verificar permissão
    if not session_manager.has_permission("clientes"):
        st.error("Você não tem permissão para acessar a gestão de clientes.")
        return

    # Tabs para diferentes funcionalidades
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📋 Lista de Clientes", "➕ Cadastrar Cliente", "📊 Análises", "🔍 Buscar Cliente"]
    )

    with tab1:
        show_clientes_list()

    with tab2:
        show_cadastro_cliente()

    with tab3:
        show_analises_clientes()

    with tab4:
        show_busca_cliente()


def show_clientes_list():
    """Exibe lista de clientes"""
    st.subheader("📋 Lista de Clientes")

    # Obter dados
    db_connector = st.session_state.db_connector

    with st.spinner("Carregando clientes..."):
        clientes_df = db_connector.get_clientes_data()

    if not clientes_df.empty:
        # Filtros
        col1, col2, col3 = st.columns(3)

        with col1:
            search_term = TableComponents.create_search_box(clientes_df, "search_clientes")

        with col2:
            st.selectbox("Filtrar por status", ["Todos", "Ativos", "Inativos"], key="status_filter_clientes")

        with col3:
            if st.button("🔄 Atualizar", key="refresh_clientes"):
                st.rerun()

        # Aplicar filtros
        filtered_df = clientes_df.copy()

        if search_term:
            filtered_df = TableComponents.apply_search(filtered_df, search_term)

        # Exibir tabela
        TableComponents.create_summary_table(filtered_df, "Resumo dos Clientes")

        # Tabela interativa
        table_result = TableComponents.create_interactive_table(
            filtered_df,
            key="clientes_table",
            height=500,
            enable_export=True,
            enable_filtering=True,
            enable_sorting=True,
        )

        # Ações para linha selecionada
        if table_result["selected_rows"]:
            selected_client = table_result["selected_rows"][0]
            show_cliente_actions(selected_client)

        # Botões de exportação
        TableComponents.create_export_buttons(filtered_df, "clientes")

    else:
        st.info("Nenhum cliente cadastrado no sistema")

        if st.button("➕ Cadastrar Primeiro Cliente"):
            st.switch_page("pages/02_clientes.py")


def show_cadastro_cliente():
    """Exibe formulário de cadastro de cliente"""
    st.subheader("➕ Cadastrar Novo Cliente")

    with st.form("cadastro_cliente_form"):
        st.markdown("### Dados Pessoais")

        col1, col2 = st.columns(2)

        with col1:
            nome = FormComponents.create_text_input(
                label="Nome Completo", key="cadastro_nome", placeholder="Digite o nome completo", required=True
            )

            cpf = FormComponents.create_cpf_input(label="CPF", key="cadastro_cpf", required=True)

            data_nascimento = FormComponents.create_date_input(
                label="Data de Nascimento", key="cadastro_data_nasc", required=True, max_date=datetime.now().date()
            )

        with col2:
            email = FormComponents.create_email_input(label="Email", key="cadastro_email", required=True)

            telefone = FormComponents.create_phone_input(label="Telefone", key="cadastro_telefone", required=False)

        st.markdown("### Endereço")

        endereco = FormComponents.create_text_input(
            label="Endereço Completo",
            key="cadastro_endereco",
            placeholder="Rua, número, bairro, cidade, estado",
            required=True,
        )

        # Botões
        col_btn1, col_btn2, col_btn3 = st.columns(3)

        with col_btn1:
            submit_button = st.form_submit_button("💾 Cadastrar Cliente", type="primary", use_container_width=True)

        with col_btn2:
            clear_button = st.form_submit_button("🗑️ Limpar Formulário", use_container_width=True)

        with col_btn3:
            st.form_submit_button("❌ Cancelar", use_container_width=True)

        # Processar formulário
        if submit_button:
            # Validar dados
            form_data = {
                "nome": nome,
                "cpf": cpf,
                "email": email,
                "telefone": telefone,
                "endereco": endereco,
                "data_nascimento": data_nascimento.strftime("%Y-%m-%d") if data_nascimento else None,
            }

            required_fields = ["nome", "cpf", "email", "endereco", "data_nascimento"]
            validation = FormComponents.validate_form(form_data, required_fields)

            if validation["valid"]:
                # Cadastrar cliente
                db_connector = st.session_state.db_connector
                user_id = session_manager.get_user_id()

                resultado = db_connector.criar_cliente(form_data, user_id)

                if resultado["sucesso"]:
                    st.success(f"✅ {resultado['mensagem']}")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ {resultado['mensagem']}")
            else:
                for error in validation["errors"]:
                    st.error(error)
                for warning in validation["warnings"]:
                    st.warning(warning)

        elif clear_button:
            st.rerun()


def show_analises_clientes():
    """Exibe análises dos clientes"""
    st.subheader("📊 Análises dos Clientes")

    db_connector = st.session_state.db_connector

    # Obter dados
    with st.spinner("Carregando análises..."):
        clientes_df = db_connector.get_clientes_data()

    if not clientes_df.empty:
        # Métricas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Clientes", len(clientes_df))

        with col2:
            clientes_com_email = clientes_df["email"].notna().sum()
            st.metric("Com Email", clientes_com_email)

        with col3:
            clientes_com_telefone = clientes_df["telefone"].notna().sum()
            st.metric("Com Telefone", clientes_com_telefone)

        with col4:
            clientes_completos = clientes_df.dropna(subset=["email", "telefone"]).shape[0]
            st.metric("Dados Completos", clientes_completos)

        # Gráficos
        col1, col2 = st.columns(2)

        with col1:
            # Distribuição por idade (se tiver data de nascimento)
            if "data_nasc" in clientes_df.columns:
                clientes_df["idade"] = pd.to_datetime(clientes_df["data_nasc"]).apply(
                    lambda x: (datetime.now() - x).days // 365
                )

                # Criar faixas etárias
                faixas = ["0-18", "19-30", "31-45", "46-60", "60+"]
                clientes_df["faixa_etaria"] = pd.cut(clientes_df["idade"], bins=[0, 18, 30, 45, 60, 100], labels=faixas)

                faixa_counts = clientes_df["faixa_etaria"].value_counts()

                if not faixa_counts.empty:
                    fig = ChartComponents.create_bar_chart(
                        faixa_counts.reset_index(),
                        x_col="faixa_etaria",
                        y_col="count",
                        title="Distribuição por Faixa Etária",
                    )
                    st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Top clientes por valor (se tiver dados de apólices)
            try:
                top_clientes = db_connector.get_top_clientes_data(10)
                if not top_clientes.empty:
                    fig = ChartComponents.create_bar_chart(
                        top_clientes,
                        x_col="nome",
                        y_col="valor_total_premios",
                        title="Top 10 Clientes por Valor",
                        orientation="h",
                    )
                    st.plotly_chart(fig, use_container_width=True)
            except Exception:
                st.info("Dados de apólices não disponíveis")

        # Tabela de estatísticas
        st.markdown("#### Estatísticas Detalhadas")

        stats_data = {
            "Métrica": [
                "Total de Clientes",
                "Clientes com Email",
                "Clientes com Telefone",
                "Dados Completos",
                "Clientes Ativos",
                "Clientes Inativos",
            ],
            "Valor": [
                len(clientes_df),
                clientes_df["email"].notna().sum(),
                clientes_df["telefone"].notna().sum(),
                clientes_df.dropna(subset=["email", "telefone"]).shape[0],
                len(clientes_df),  # Assumindo que todos estão ativos
                0,  # Assumindo que não há campo de status
            ],
            "Percentual": [
                "100%",
                f"{(clientes_df['email'].notna().sum() / len(clientes_df) * 100):.1f}%",
                f"{(clientes_df['telefone'].notna().sum() / len(clientes_df) * 100):.1f}%",
                f"{(clientes_df.dropna(subset=['email', 'telefone']).shape[0] / len(clientes_df) * 100):.1f}%",
                "100%",
                "0%",
            ],
        }

        stats_df = pd.DataFrame(stats_data)
        st.dataframe(stats_df, use_container_width=True)

    else:
        st.info("Nenhum cliente cadastrado para análise")


def show_busca_cliente():
    """Exibe funcionalidade de busca de cliente"""
    st.subheader("🔍 Buscar Cliente")

    # Opções de busca
    search_type = st.radio("Tipo de busca:", ["Por CPF", "Por Nome", "Por Email"], horizontal=True)

    search_value = st.text_input(
        f"Digite o {search_type.lower().replace('por ', '')}:", placeholder="Digite para buscar..."
    )

    if search_value:
        db_connector = st.session_state.db_connector

        with st.spinner("Buscando cliente..."):
            if search_type == "Por CPF":
                # Buscar por CPF
                try:
                    cliente = db_connector.db_hibrido.obter_cliente_por_cpf(search_value)
                    if cliente:
                        show_cliente_detalhes(cliente)
                    else:
                        st.warning("Cliente não encontrado")
                except Exception as e:
                    st.error(f"Erro na busca: {e}")

            elif search_type == "Por Nome":
                # Buscar por nome
                clientes_df = db_connector.get_clientes_data()
                if not clientes_df.empty:
                    filtered_df = clientes_df[clientes_df["nome"].str.contains(search_value, case=False, na=False)]

                    if not filtered_df.empty:
                        st.success(f"Encontrados {len(filtered_df)} cliente(s)")
                        TableComponents.create_interactive_table(filtered_df, key="busca_clientes", height=300)
                    else:
                        st.warning("Nenhum cliente encontrado")

            elif search_type == "Por Email":
                # Buscar por email
                clientes_df = db_connector.get_clientes_data()
                if not clientes_df.empty:
                    filtered_df = clientes_df[clientes_df["email"].str.contains(search_value, case=False, na=False)]

                    if not filtered_df.empty:
                        st.success(f"Encontrados {len(filtered_df)} cliente(s)")
                        TableComponents.create_interactive_table(filtered_df, key="busca_clientes_email", height=300)
                    else:
                        st.warning("Nenhum cliente encontrado")


def show_cliente_detalhes(cliente):
    """Exibe detalhes de um cliente"""
    st.markdown("#### 📋 Detalhes do Cliente")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Nome:** {cliente['nome']}")
        st.markdown(f"**CPF:** {FormComponents.format_cpf(cliente['cpf'])}")
        st.markdown(f"**Email:** {cliente['email']}")
        st.markdown(
            f"**Telefone:** {FormComponents.format_phone(cliente['telefone']) if cliente['telefone'] else 'Não informado'}"
        )

    with col2:
        st.markdown(f"**Data de Nascimento:** {cliente['data_nasc']}")
        st.markdown(f"**Endereço:** {cliente['endereco']}")

    # Botões de ação
    col_btn1, col_btn2, col_btn3 = st.columns(3)

    with col_btn1:
        if st.button("📊 Ver Relatório Completo", key=f"relatorio_{cliente['id_cliente']}"):
            show_relatorio_completo_cliente(cliente["id_cliente"])

    with col_btn2:
        if st.button("✏️ Editar Cliente", key=f"editar_{cliente['id_cliente']}"):
            st.info("Funcionalidade de edição em desenvolvimento")

    with col_btn3:
        if st.button("📄 Ver Apólices", key=f"apolices_{cliente['id_cliente']}"):
            st.info("Redirecionando para apólices do cliente...")


def show_cliente_actions(selected_client):
    """Exibe ações para cliente selecionado"""
    st.markdown("#### ⚡ Ações Rápidas")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Ver Detalhes", key=f"detalhes_{selected_client.get('id_cliente', '')}"):
            show_cliente_detalhes(selected_client)

    with col2:
        if st.button("📄 Ver Apólices", key=f"apolices_{selected_client.get('id_cliente', '')}"):
            st.info("Redirecionando para apólices...")

    with col3:
        if st.button("📊 Relatório", key=f"relatorio_{selected_client.get('id_cliente', '')}"):
            show_relatorio_completo_cliente(selected_client.get("id_cliente"))


def show_relatorio_completo_cliente(cliente_id):
    """Exibe relatório completo do cliente"""
    st.markdown("#### 📊 Relatório Completo do Cliente")

    db_connector = st.session_state.db_connector

    with st.spinner("Gerando relatório..."):
        relatorio = db_connector.get_cliente_detalhes(cliente_id)

    if relatorio["sucesso"]:
        cliente = relatorio["cliente"]
        resumo = relatorio["resumo"]

        # Informações do cliente
        st.markdown("##### 👤 Informações Pessoais")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"**Nome:** {cliente['nome']}")
            st.markdown(f"**CPF:** {FormComponents.format_cpf(cliente['cpf'])}")
            st.markdown(f"**Email:** {cliente['email']}")

        with col2:
            st.markdown(
                f"**Telefone:** {FormComponents.format_phone(cliente['telefone']) if cliente['telefone'] else 'Não informado'}"
            )
            st.markdown(f"**Endereço:** {cliente['endereco']}")

        # Resumo estatístico
        st.markdown("##### 📊 Resumo Estatístico")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Apólices", resumo["total_apolices"])

        with col2:
            st.metric("Apólices Ativas", resumo["apolices_ativas"])

        with col3:
            st.metric("Total de Sinistros", resumo["total_sinistros"])

        with col4:
            st.metric("Sinistros Abertos", resumo["sinistros_abertos"])


# Executar página de clientes
if __name__ == "__main__":
    show_clientes()
