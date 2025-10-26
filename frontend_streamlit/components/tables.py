"""
Componentes de Tabelas Interativas
Funções para criar tabelas com AgGrid e Streamlit
"""

import io
from typing import Any, Callable, Dict, Optional

import pandas as pd
import streamlit as st
from st_aggrid import AgGrid, DataReturnMode, GridOptionsBuilder, GridUpdateMode


class TableComponents:
    """Componentes de tabelas reutilizáveis"""

    @staticmethod
    def create_interactive_table(
        df: pd.DataFrame,
        key: str,
        height: int = 400,
        selection_mode: str = "single",
        enable_pagination: bool = True,
        page_size: int = 20,
        enable_filtering: bool = True,
        enable_sorting: bool = True,
        enable_grouping: bool = False,
        enable_export: bool = True,
        custom_columns: Optional[Dict] = None,
        on_selection_changed: Optional[Callable] = None,
    ) -> Dict[str, Any]:
        """
        Cria tabela interativa com AgGrid

        Args:
            df: DataFrame com dados
            key: Chave única para a tabela
            height: Altura da tabela em pixels
            selection_mode: Modo de seleção ('single', 'multiple', 'none')
            enable_pagination: Habilitar paginação
            page_size: Tamanho da página
            enable_filtering: Habilitar filtros
            enable_sorting: Habilitar ordenação
            enable_grouping: Habilitar agrupamento
            enable_export: Habilitar exportação
            custom_columns: Configurações customizadas das colunas
            on_selection_changed: Callback para mudança de seleção

        Returns:
            Dicionário com dados da tabela e seleção
        """
        if df.empty:
            st.warning("Nenhum dado disponível para exibir.")
            return {"data": df, "selected_rows": []}

        # Configurar opções da grade
        gb = GridOptionsBuilder.from_dataframe(df)

        # Configurações básicas
        gb.configure_default_column(
            groupable=enable_grouping,
            sortable=enable_sorting,
            filterable=enable_filtering,
            resizable=True,
            editable=False,
        )

        # Configurar seleção
        if selection_mode != "none":
            gb.configure_selection(
                selection_mode=selection_mode, use_checkbox=selection_mode == "multiple", pre_selected_rows=[]
            )

        # Configurar paginação
        if enable_pagination:
            gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=page_size)

        # Configurar exportação
        if enable_export:
            gb.configure_side_bar()

        # Aplicar configurações customizadas das colunas
        if custom_columns:
            for col, config in custom_columns.items():
                if col in df.columns:
                    gb.configure_column(col, **config)

        # Configurar colunas específicas
        TableComponents._configure_specific_columns(gb, df)

        grid_options = gb.build()

        # Renderizar tabela
        grid_response = AgGrid(
            df,
            gridOptions=grid_options,
            data_return_mode=DataReturnMode.FILTERED_AND_SORTED,
            update_mode=GridUpdateMode.MODEL_CHANGED,
            height=height,
            key=key,
            theme="streamlit",
        )

        # Processar seleção
        selected_rows = []
        if grid_response["selected_rows"]:
            selected_rows = grid_response["selected_rows"]
            if on_selection_changed:
                on_selection_changed(selected_rows)

        return {"data": grid_response["data"], "selected_rows": selected_rows, "grid_response": grid_response}

    @staticmethod
    def _configure_specific_columns(gb: GridOptionsBuilder, df: pd.DataFrame):
        """Configura colunas específicas com base no tipo de dados"""
        for col in df.columns:
            # Configurar colunas de data
            if "data" in col.lower() or "date" in col.lower():
                gb.configure_column(
                    col, type=["dateColumnFilter", "customDateTimeFormat"], custom_format_string="dd/MM/yyyy"
                )

            # Configurar colunas de moeda
            elif "valor" in col.lower() or "premio" in col.lower() or "prejuizo" in col.lower():
                gb.configure_column(
                    col,
                    type=["numericColumn"],
                    valueFormatter="function(params) { return 'R$ ' + params.value.toLocaleString('pt-BR', {minimumFractionDigits: 2}); }",
                )

            # Configurar colunas de CPF
            elif "cpf" in col.lower():
                gb.configure_column(
                    col,
                    valueFormatter=r"function(params) { return params.value.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4'); }",
                )

            # Configurar colunas de status
            elif "status" in col.lower():
                gb.configure_column(
                    col,
                    cellRenderer="function(params) { return '<span style=\"color: ' + (params.value === 'Ativa' ? 'green' : params.value === 'Aberto' ? 'orange' : 'red') + '\">' + params.value + '</span>'; }",
                )

    @staticmethod
    def create_summary_table(df: pd.DataFrame, title: str = "Resumo") -> None:
        """
        Cria tabela de resumo com estatísticas básicas

        Args:
            df: DataFrame com dados
            title: Título da tabela
        """
        if df.empty:
            st.warning("Nenhum dado disponível para resumo.")
            return

        st.subheader(title)

        # Estatísticas básicas
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total de Registros", len(df))

        with col2:
            numeric_cols = df.select_dtypes(include=["number"]).columns
            if len(numeric_cols) > 0:
                st.metric("Colunas Numéricas", len(numeric_cols))
            else:
                st.metric("Colunas Numéricas", 0)

        with col3:
            text_cols = df.select_dtypes(include=["object"]).columns
            st.metric("Colunas de Texto", len(text_cols))

        with col4:
            null_count = df.isnull().sum().sum()
            st.metric("Valores Nulos", null_count)

    @staticmethod
    def create_export_buttons(df: pd.DataFrame, filename: str = "dados") -> None:
        """
        Cria botões de exportação para diferentes formatos

        Args:
            df: DataFrame com dados
            filename: Nome base do arquivo
        """
        if df.empty:
            return

        st.subheader("📥 Exportar Dados")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            # CSV
            csv = df.to_csv(index=False, encoding="utf-8-sig")
            st.download_button(label="📄 CSV", data=csv, file_name=f"{filename}.csv", mime="text/csv")

        with col2:
            # Excel
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Dados")
            excel_data = output.getvalue()

            st.download_button(
                label="📊 Excel",
                data=excel_data,
                file_name=f"{filename}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

        with col3:
            # JSON
            json_data = df.to_json(orient="records", force_ascii=False, indent=2)
            st.download_button(label="📋 JSON", data=json_data, file_name=f"{filename}.json", mime="application/json")

        with col4:
            # Parquet
            parquet_data = df.to_parquet(index=False)
            st.download_button(
                label="🗜️ Parquet", data=parquet_data, file_name=f"{filename}.parquet", mime="application/octet-stream"
            )

    @staticmethod
    def create_filter_sidebar(df: pd.DataFrame, key_prefix: str = "") -> Dict[str, Any]:
        """
        Cria sidebar com filtros para a tabela

        Args:
            df: DataFrame com dados
            key_prefix: Prefixo para as chaves dos filtros

        Returns:
            Dicionário com filtros aplicados
        """
        st.sidebar.subheader("🔍 Filtros")

        filters = {}

        for col in df.columns:
            if df[col].dtype == "object":  # Colunas de texto
                unique_values = df[col].dropna().unique()
                if len(unique_values) <= 20:  # Apenas se tiver poucos valores únicos
                    selected_values = st.sidebar.multiselect(
                        f"Filtrar por {col}",
                        options=unique_values,
                        default=unique_values,
                        key=f"{key_prefix}_filter_{col}",
                    )
                    if selected_values:
                        filters[col] = selected_values

            elif df[col].dtype in ["int64", "float64"]:  # Colunas numéricas
                min_val = df[col].min()
                max_val = df[col].max()

                range_values = st.sidebar.slider(
                    f"Filtrar por {col}",
                    min_value=float(min_val),
                    max_value=float(max_val),
                    value=(float(min_val), float(max_val)),
                    key=f"{key_prefix}_range_{col}",
                )
                filters[col] = range_values

        return filters

    @staticmethod
    def apply_filters(df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
        """
        Aplica filtros ao DataFrame

        Args:
            df: DataFrame original
            filters: Dicionário com filtros

        Returns:
            DataFrame filtrado
        """
        filtered_df = df.copy()

        for col, filter_value in filters.items():
            if col not in filtered_df.columns:
                continue

            if isinstance(filter_value, list):  # Filtro de múltiplos valores
                filtered_df = filtered_df[filtered_df[col].isin(filter_value)]

            elif isinstance(filter_value, tuple):  # Filtro de range
                min_val, max_val = filter_value
                filtered_df = filtered_df[(filtered_df[col] >= min_val) & (filtered_df[col] <= max_val)]

        return filtered_df

    @staticmethod
    def create_search_box(df: pd.DataFrame, key: str = "search") -> str:
        """
        Cria caixa de busca para a tabela

        Args:
            df: DataFrame com dados
            key: Chave única para o componente

        Returns:
            Termo de busca
        """
        search_term = st.text_input("🔍 Buscar", placeholder="Digite para buscar em todas as colunas...", key=key)

        return search_term

    @staticmethod
    def apply_search(df: pd.DataFrame, search_term: str) -> pd.DataFrame:
        """
        Aplica busca textual ao DataFrame

        Args:
            df: DataFrame original
            search_term: Termo de busca

        Returns:
            DataFrame filtrado pela busca
        """
        if not search_term:
            return df

        # Converter tudo para string e buscar
        mask = df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)

        return df[mask]

    @staticmethod
    def highlight_rows(df: pd.DataFrame, condition: Callable, color: str = "yellow") -> pd.DataFrame:
        """
        Destaca linhas que atendem a uma condição

        Args:
            df: DataFrame original
            condition: Função que retorna True para linhas a destacar
            color: Cor de destaque

        Returns:
            DataFrame com formatação aplicada
        """

        def highlight(row):
            if condition(row):
                return [f"background-color: {color}"] * len(row)
            return [""] * len(row)

        return df.style.apply(highlight, axis=1)
