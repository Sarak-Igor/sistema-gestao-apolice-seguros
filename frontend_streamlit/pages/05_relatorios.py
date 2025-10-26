"""
Relatórios Detalhados
Página para geração e visualização de relatórios
"""

import io
import os
import sys
from datetime import datetime

import pandas as pd
import streamlit as st

# Adicionar diretório pai ao path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.charts import ChartComponents
from utils.session import session_manager


def show_relatorios():
    """Exibe página de relatórios"""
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

    st.title("📊 Relatórios Detalhados")
    st.markdown("Geração e visualização de relatórios do sistema")

    # Verificar permissão
    if not session_manager.has_permission("relatorios"):
        st.error("Você não tem permissão para acessar os relatórios.")
        return

    # Tabs para diferentes tipos de relatórios
    tab1, tab2, tab3, tab4 = st.tabs(["💰 Financeiro", "👥 Clientes", "🚨 Sinistros", "📈 Executivo"])

    with tab1:
        show_relatorio_financeiro()

    with tab2:
        show_relatorio_clientes()

    with tab3:
        show_relatorio_sinistros()

    with tab4:
        show_relatorio_executivo()


def show_relatorio_financeiro():
    """Exibe relatório financeiro"""
    st.subheader("💰 Relatório Financeiro")

    # Filtros
    col1, col2, col3 = st.columns(3)

    with col1:
        ano = st.selectbox(
            "Ano:",
            options=list(range(2020, datetime.now().year + 2)),
            index=datetime.now().year - 2020,
            key="rel_fin_ano",
        )

    with col2:
        tipo_relatorio = st.selectbox(
            "Tipo de Relatório:",
            ["Receita Mensal", "Receita por Tipo de Seguro", "Comparativo Anual"],
            key="rel_fin_tipo",
        )

    with col3:
        st.selectbox("Formato de Exportação:", ["CSV", "Excel", "PDF"], key="rel_fin_formato")

    # Gerar relatório
    if st.button("📊 Gerar Relatório", key="btn_gerar_financeiro"):
        with st.spinner("Gerando relatório financeiro..."):
            db_connector = st.session_state.db_connector

            if tipo_relatorio == "Receita Mensal":
                show_receita_mensal(ano, db_connector)
            elif tipo_relatorio == "Receita por Tipo de Seguro":
                show_receita_por_tipo(ano, db_connector)
            elif tipo_relatorio == "Comparativo Anual":
                show_comparativo_anual(ano, db_connector)


def show_receita_mensal(ano, db_connector):
    """Exibe relatório de receita mensal"""
    st.markdown("#### 📈 Receita Mensal")

    # Obter dados
    query = """
        SELECT
            MONTH(data_emissao) as mes,
            SUM(valor_premio) as receita,
            COUNT(*) as quantidade_apolices
        FROM apolice
        WHERE YEAR(data_emissao) = %s
        GROUP BY MONTH(data_emissao)
        ORDER BY mes
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query, (ano,))
    df = pd.DataFrame(result)

    if not df.empty:
        # Nomes dos meses
        meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
        df["mes_nome"] = df["mes"].apply(lambda x: meses[x - 1])

        # Métricas
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            receita_total = df["receita"].sum()
            st.metric("Receita Total", f"R$ {receita_total:,.2f}")

        with col2:
            receita_media = df["receita"].mean()
            st.metric("Receita Média", f"R$ {receita_media:,.2f}")

        with col3:
            melhor_mes = df.loc[df["receita"].idxmax(), "mes_nome"]
            st.metric("Melhor Mês", melhor_mes)

        with col4:
            total_apolices = df["quantidade_apolices"].sum()
            st.metric("Total Apólices", f"{total_apolices:,}")

        # Gráfico
        fig = ChartComponents.create_line_chart(df, x_col="mes_nome", y_col="receita", title=f"Receita Mensal - {ano}")
        st.plotly_chart(fig, use_container_width=True)

        # Tabela
        df_display = df.copy()
        df_display["receita"] = df_display["receita"].apply(lambda x: f"R$ {x:,.2f}")
        df_display = df_display[["mes_nome", "receita", "quantidade_apolices"]]
        df_display.columns = ["Mês", "Receita", "Qtd. Apólices"]

        st.dataframe(df_display, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_receita_mensal"):
            export_data(df, f"receita_mensal_{ano}")

    else:
        st.info(f"Nenhum dado de receita para o ano {ano}")


def show_receita_por_tipo(ano, db_connector):
    """Exibe receita por tipo de seguro"""
    st.markdown("#### 📊 Receita por Tipo de Seguro")

    query = """
        SELECT
            s.tipo_seguro,
            SUM(a.valor_premio) as receita,
            COUNT(a.id_apolice) as quantidade
        FROM apolice a
        JOIN seguro s ON a.id_seguro = s.id_seguro
        WHERE YEAR(a.data_emissao) = %s
        GROUP BY s.tipo_seguro
        ORDER BY receita DESC
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query, (ano,))
    df = pd.DataFrame(result)

    if not df.empty:
        # Gráfico de pizza
        fig = ChartComponents.create_pie_chart(
            df, names_col="tipo_seguro", values_col="receita", title=f"Distribuição da Receita por Tipo - {ano}"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Tabela
        df_display = df.copy()
        df_display["receita"] = df_display["receita"].apply(lambda x: f"R$ {x:,.2f}")
        df_display["percentual"] = (
            df_display["receita"].str.replace("R$ ", "").str.replace(",", "").astype(float)
            / df_display["receita"].str.replace("R$ ", "").str.replace(",", "").astype(float).sum()
            * 100
        ).round(1)
        df_display["percentual"] = df_display["percentual"].apply(lambda x: f"{x:.1f}%")

        df_display = df_display[["tipo_seguro", "receita", "quantidade", "percentual"]]
        df_display.columns = ["Tipo de Seguro", "Receita", "Quantidade", "Percentual"]

        st.dataframe(df_display, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_receita_tipo"):
            export_data(df, f"receita_por_tipo_{ano}")

    else:
        st.info(f"Nenhum dado de receita por tipo para o ano {ano}")


def show_comparativo_anual(ano, db_connector):
    """Exibe comparativo anual"""
    st.markdown("#### 📊 Comparativo Anual")

    # Obter dados dos últimos 3 anos
    anos = [ano - 2, ano - 1, ano]

    dados_comparativo = []
    for a in anos:
        query = """
            SELECT
                %s as ano,
                SUM(valor_premio) as receita,
                COUNT(*) as quantidade_apolices
            FROM apolice
            WHERE YEAR(data_emissao) = %s
        """

        result = db_connector.db_hibrido.mysql_manager.execute_query(query, (a, a))
        if result:
            dados_comparativo.append(result[0])

    if dados_comparativo:
        df = pd.DataFrame(dados_comparativo)

        # Gráfico comparativo
        fig = ChartComponents.create_bar_chart(df, x_col="ano", y_col="receita", title="Comparativo de Receita Anual")
        st.plotly_chart(fig, use_container_width=True)

        # Tabela comparativa
        df_display = df.copy()
        df_display["receita"] = df_display["receita"].apply(lambda x: f"R$ {x:,.2f}")
        df_display = df_display[["ano", "receita", "quantidade_apolices"]]
        df_display.columns = ["Ano", "Receita", "Qtd. Apólices"]

        st.dataframe(df_display, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_comparativo"):
            export_data(df, f"comparativo_anual_{ano}")

    else:
        st.info("Dados insuficientes para comparativo")


def show_relatorio_clientes():
    """Exibe relatório de clientes"""
    st.subheader("👥 Relatório de Clientes")

    # Filtros
    col1, col2 = st.columns(2)

    with col1:
        tipo_analise = st.selectbox(
            "Tipo de Análise:",
            ["Segmentação por Valor", "Análise Comportamental", "Churn e Retenção"],
            key="rel_cli_tipo",
        )

    with col2:
        st.selectbox("Formato de Exportação:", ["CSV", "Excel", "PDF"], key="rel_cli_formato")

    # Gerar relatório
    if st.button("📊 Gerar Relatório", key="btn_gerar_clientes"):
        with st.spinner("Gerando relatório de clientes..."):
            db_connector = st.session_state.db_connector

            if tipo_analise == "Segmentação por Valor":
                show_segmentacao_valor(db_connector)
            elif tipo_analise == "Análise Comportamental":
                show_analise_comportamental(db_connector)
            elif tipo_analise == "Churn e Retenção":
                show_churn_retencao(db_connector)


def show_segmentacao_valor(db_connector):
    """Exibe segmentação de clientes por valor"""
    st.markdown("#### 💎 Segmentação por Valor")

    # Obter dados de clientes com valores
    query = """
        SELECT
            c.nome,
            c.cpf,
            COUNT(a.id_apolice) as total_apolices,
            SUM(a.valor_premio) as valor_total_premios,
            AVG(a.valor_premio) as valor_medio_premio
        FROM cliente c
        LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
        GROUP BY c.id_cliente, c.nome, c.cpf
        HAVING valor_total_premios > 0
        ORDER BY valor_total_premios DESC
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query)
    df = pd.DataFrame(result)

    if not df.empty:
        # Criar segmentos
        df["segmento"] = pd.cut(
            df["valor_total_premios"],
            bins=[0, 1000, 5000, 10000, float("inf")],
            labels=["Bronze", "Prata", "Ouro", "Diamante"],
        )

        # Estatísticas por segmento
        segmento_stats = (
            df.groupby("segmento")
            .agg({"nome": "count", "valor_total_premios": ["sum", "mean"], "total_apolices": "mean"})
            .round(2)
        )

        segmento_stats.columns = ["Quantidade", "Receita Total", "Valor Médio", "Apólices Médias"]
        segmento_stats = segmento_stats.reset_index()

        # Gráfico de segmentação
        fig = ChartComponents.create_bar_chart(
            segmento_stats, x_col="segmento", y_col="Quantidade", title="Distribuição de Clientes por Segmento"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Tabela de segmentos
        st.dataframe(segmento_stats, use_container_width=True)

        # Top clientes por segmento
        st.markdown("#### 🏆 Top Clientes por Segmento")

        for segmento in ["Diamante", "Ouro", "Prata", "Bronze"]:
            segmento_df = df[df["segmento"] == segmento].head(5)
            if not segmento_df.empty:
                st.markdown(f"**{segmento}:**")
                display_df = segmento_df[["nome", "valor_total_premios", "total_apolices"]].copy()
                display_df["valor_total_premios"] = display_df["valor_total_premios"].apply(lambda x: f"R$ {x:,.2f}")
                display_df.columns = ["Cliente", "Valor Total", "Apólices"]
                st.dataframe(display_df, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_segmentacao"):
            export_data(df, "segmentacao_clientes")

    else:
        st.info("Nenhum dado de clientes disponível")


def show_analise_comportamental(db_connector):
    """Exibe análise comportamental dos clientes"""
    st.markdown("#### 🧠 Análise Comportamental")

    # Obter dados comportamentais
    query = """
        SELECT
            c.nome,
            c.cpf,
            COUNT(a.id_apolice) as total_apolices,
            COUNT(s.id_sinistro) as total_sinistros,
            SUM(a.valor_premio) as valor_total_premios,
            DATEDIFF(CURDATE(), MIN(a.data_emissao)) as dias_cliente,
            DATEDIFF(CURDATE(), MAX(a.data_emissao)) as dias_ultima_apolice
        FROM cliente c
        LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
        LEFT JOIN sinistro s ON a.id_apolice = s.id_apolice
        GROUP BY c.id_cliente, c.nome, c.cpf
        HAVING total_apolices > 0
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query)
    df = pd.DataFrame(result)

    if not df.empty:
        # Calcular métricas comportamentais
        df["taxa_sinistralidade"] = (df["total_sinistros"] / df["total_apolices"] * 100).round(2)
        df["frequencia_apolices"] = (df["total_apolices"] / (df["dias_cliente"] / 365)).round(2)
        df["tempo_inatividade"] = df["dias_ultima_apolice"]

        # Classificar comportamento
        df["perfil_comportamental"] = "Neutro"
        df.loc[df["taxa_sinistralidade"] > 50, "perfil_comportamental"] = "Alto Risco"
        df.loc[df["taxa_sinistralidade"] < 10, "perfil_comportamental"] = "Baixo Risco"
        df.loc[df["frequencia_apolices"] > 2, "perfil_comportamental"] = "Ativo"
        df.loc[df["tempo_inatividade"] > 365, "perfil_comportamental"] = "Inativo"

        # Estatísticas por perfil
        perfil_stats = (
            df.groupby("perfil_comportamental")
            .agg(
                {
                    "nome": "count",
                    "taxa_sinistralidade": "mean",
                    "frequencia_apolices": "mean",
                    "valor_total_premios": "sum",
                }
            )
            .round(2)
        )

        perfil_stats.columns = ["Quantidade", "Taxa Sinistralidade Média", "Frequência Média", "Receita Total"]
        perfil_stats = perfil_stats.reset_index()

        # Gráfico de perfis
        fig = ChartComponents.create_bar_chart(
            perfil_stats,
            x_col="perfil_comportamental",
            y_col="Quantidade",
            title="Distribuição por Perfil Comportamental",
        )
        st.plotly_chart(fig, use_container_width=True)

        # Tabela de perfis
        st.dataframe(perfil_stats, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_comportamental"):
            export_data(df, "analise_comportamental")

    else:
        st.info("Nenhum dado comportamental disponível")


def show_churn_retencao(db_connector):
    """Exibe análise de churn e retenção"""
    st.markdown("#### 📉 Análise de Churn e Retenção")

    # Obter dados de churn
    query = """
        SELECT
            c.nome,
            c.cpf,
            COUNT(a.id_apolice) as total_apolices,
            MAX(a.data_emissao) as ultima_apolice,
            DATEDIFF(CURDATE(), MAX(a.data_emissao)) as dias_ultima_apolice
        FROM cliente c
        LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
        GROUP BY c.id_cliente, c.nome, c.cpf
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query)
    df = pd.DataFrame(result)

    if not df.empty:
        # Classificar status
        df["status_cliente"] = "Ativo"
        df.loc[df["dias_ultima_apolice"] > 365, "status_cliente"] = "Churn"
        df.loc[df["dias_ultima_apolice"] > 180, "status_cliente"] = "Em Risco"
        df.loc[df["total_apolices"] == 0, "status_cliente"] = "Inativo"

        # Estatísticas de churn
        churn_stats = df["status_cliente"].value_counts()

        # Gráfico de churn
        fig = ChartComponents.create_pie_chart(
            churn_stats.reset_index(),
            names_col="status_cliente",
            values_col="count",
            title="Distribuição de Status dos Clientes",
        )
        st.plotly_chart(fig, use_container_width=True)

        # Métricas de churn
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_clientes = len(df)
            st.metric("Total Clientes", total_clientes)

        with col2:
            clientes_ativos = len(df[df["status_cliente"] == "Ativo"])
            st.metric("Clientes Ativos", clientes_ativos)

        with col3:
            clientes_churn = len(df[df["status_cliente"] == "Churn"])
            taxa_churn = (clientes_churn / total_clientes * 100) if total_clientes > 0 else 0
            st.metric("Taxa de Churn", f"{taxa_churn:.1f}%")

        with col4:
            clientes_risco = len(df[df["status_cliente"] == "Em Risco"])
            st.metric("Em Risco", clientes_risco)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_churn"):
            export_data(df, "analise_churn")

    else:
        st.info("Nenhum dado de churn disponível")


def show_relatorio_sinistros():
    """Exibe relatório de sinistros"""
    st.subheader("🚨 Relatório de Sinistros")

    # Filtros
    col1, col2 = st.columns(2)

    with col1:
        st.selectbox(
            "Período:", ["Últimos 30 dias", "Últimos 90 dias", "Últimos 6 meses", "Último ano"], key="rel_sin_periodo"
        )

    with col2:
        st.selectbox("Formato de Exportação:", ["CSV", "Excel", "PDF"], key="rel_sin_formato")

    # Gerar relatório
    if st.button("📊 Gerar Relatório", key="btn_gerar_sinistros"):
        with st.spinner("Gerando relatório de sinistros..."):
            show_analise_sinistros_detalhada()


def show_analise_sinistros_detalhada():
    """Exibe análise detalhada de sinistros"""
    st.markdown("#### 📊 Análise Detalhada de Sinistros")

    db_connector = st.session_state.db_connector

    # Obter dados de sinistros
    query = """
        SELECT
            s.id_sinistro,
            s.data_ocorrencia,
            s.status,
            s.valor_prejuizo,
            c.nome as cliente_nome,
            seg.tipo_seguro
        FROM sinistro s
        JOIN apolice a ON s.id_apolice = a.id_apolice
        JOIN cliente c ON a.id_cliente = c.id_cliente
        JOIN seguro seg ON a.id_seguro = seg.id_seguro
        ORDER BY s.data_ocorrencia DESC
    """

    result = db_connector.db_hibrido.mysql_manager.execute_query(query)
    df = pd.DataFrame(result)

    if not df.empty:
        # Converter data
        df["data_ocorrencia"] = pd.to_datetime(df["data_ocorrencia"])

        # Métricas gerais
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Sinistros", len(df))

        with col2:
            valor_total = df["valor_prejuizo"].sum()
            st.metric("Valor Total Prejuízo", f"R$ {valor_total:,.2f}")

        with col3:
            valor_medio = df["valor_prejuizo"].mean()
            st.metric("Valor Médio Prejuízo", f"R$ {valor_medio:,.2f}")

        with col4:
            sinistros_abertos = len(df[df["status"] == "Aberto"])
            st.metric("Sinistros Abertos", sinistros_abertos)

        # Análise por status
        st.markdown("#### 📊 Análise por Status")

        status_analysis = df.groupby("status").agg({"id_sinistro": "count", "valor_prejuizo": ["sum", "mean"]}).round(2)

        status_analysis.columns = ["Quantidade", "Valor Total", "Valor Médio"]
        status_analysis = status_analysis.reset_index()

        # Gráfico de status
        fig = ChartComponents.create_bar_chart(
            status_analysis, x_col="status", y_col="Quantidade", title="Sinistros por Status"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Análise por tipo de seguro
        st.markdown("#### 🛡️ Análise por Tipo de Seguro")

        tipo_analysis = (
            df.groupby("tipo_seguro").agg({"id_sinistro": "count", "valor_prejuizo": ["sum", "mean"]}).round(2)
        )

        tipo_analysis.columns = ["Quantidade", "Valor Total", "Valor Médio"]
        tipo_analysis = tipo_analysis.reset_index()

        # Gráfico de tipo
        fig = ChartComponents.create_pie_chart(
            tipo_analysis, names_col="tipo_seguro", values_col="Quantidade", title="Sinistros por Tipo de Seguro"
        )
        st.plotly_chart(fig, use_container_width=True)

        # Exportar
        if st.button("📥 Exportar Dados", key="export_sinistros"):
            export_data(df, "relatorio_sinistros")

    else:
        st.info("Nenhum sinistro registrado para análise")


def show_relatorio_executivo():
    """Exibe relatório executivo"""
    st.subheader("📈 Relatório Executivo")

    # Filtros
    col1, col2 = st.columns(2)

    with col1:
        st.selectbox(
            "Período:", ["Último mês", "Últimos 3 meses", "Últimos 6 meses", "Último ano"], key="rel_exec_periodo"
        )

    with col2:
        st.selectbox("Formato de Exportação:", ["CSV", "Excel", "PDF"], key="rel_exec_formato")

    # Gerar relatório
    if st.button("📊 Gerar Relatório", key="btn_gerar_executivo"):
        with st.spinner("Gerando relatório executivo..."):
            show_dashboard_executivo()


def show_dashboard_executivo():
    """Exibe dashboard executivo"""
    st.markdown("#### 📊 Dashboard Executivo")

    db_connector = st.session_state.db_connector

    # Obter KPIs
    kpis = db_connector.get_dashboard_kpis()

    # Métricas principais
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Total Clientes", f"{kpis['total_clientes']:,}")

    with col2:
        st.metric("Apólices Ativas", f"{kpis['total_apolices_ativas']:,}")

    with col3:
        st.metric("Total Sinistros", f"{kpis['total_sinistros']:,}")

    with col4:
        st.metric("Receita Total", f"R$ {kpis['receita_total']:,.2f}")

    with col5:
        st.metric("Taxa Sinistralidade", f"{kpis['taxa_sinistralidade']:.1f}%")

    # Gráficos executivos
    col1, col2 = st.columns(2)

    with col1:
        # Receita mensal
        receita_data = db_connector.get_receita_mensal_data(12)
        if not receita_data.empty:
            fig = ChartComponents.create_line_chart(
                receita_data, x_col="mes", y_col="receita", title="Evolução da Receita"
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Apólices por tipo
        apolices_data = db_connector.get_apolices_por_tipo_data()
        if not apolices_data.empty:
            fig = ChartComponents.create_pie_chart(
                apolices_data, names_col="tipo_seguro", values_col="quantidade", title="Distribuição de Apólices"
            )
            st.plotly_chart(fig, use_container_width=True)

    # Exportar relatório completo
    if st.button("📥 Exportar Relatório Executivo", key="export_executivo"):
        export_executive_report(kpis, db_connector)


def export_data(df, filename):
    """Exporta dados em diferentes formatos"""
    if df.empty:
        st.warning("Nenhum dado para exportar")
        return

    # CSV
    csv = df.to_csv(index=False, encoding="utf-8-sig")
    st.download_button(label="📄 Download CSV", data=csv, file_name=f"{filename}.csv", mime="text/csv")

    # Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Dados")
    excel_data = output.getvalue()

    st.download_button(
        label="📊 Download Excel",
        data=excel_data,
        file_name=f"{filename}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


def export_executive_report(kpis, db_connector):
    """Exporta relatório executivo completo"""
    # Criar relatório executivo
    report_data = {
        "Métrica": [
            "Total de Clientes",
            "Apólices Ativas",
            "Total de Sinistros",
            "Receita Total",
            "Valor Total Sinistros",
            "Taxa de Sinistralidade",
        ],
        "Valor": [
            f"{kpis['total_clientes']:,}",
            f"{kpis['total_apolices_ativas']:,}",
            f"{kpis['total_sinistros']:,}",
            f"R$ {kpis['receita_total']:,.2f}",
            f"R$ {kpis['valor_total_sinistros']:,.2f}",
            f"{kpis['taxa_sinistralidade']:.1f}%",
        ],
    }

    df_report = pd.DataFrame(report_data)
    export_data(df_report, "relatorio_executivo")


# Executar página de relatórios
if __name__ == "__main__":
    show_relatorios()
