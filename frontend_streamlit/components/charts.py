"""
Componentes de Gráficos Reutilizáveis
Funções para criar gráficos padronizados com Plotly
"""

from typing import Any, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class ChartComponents:
    """Componentes de gráficos reutilizáveis"""

    # Cores padrão do sistema
    COLORS = {
        "primary": "#1f77b4",
        "secondary": "#ff7f0e",
        "success": "#2ca02c",
        "danger": "#d62728",
        "warning": "#ff7f0e",
        "info": "#17a2b8",
        "light": "#f8f9fa",
        "dark": "#343a40",
    }

    COLOR_PALETTE = [
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#d62728",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#7f7f7f",
        "#bcbd22",
        "#17becf",
    ]

    @staticmethod
    def create_kpi_card(
        title: str, value: Any, delta: Optional[float] = None, delta_label: str = "vs período anterior"
    ) -> go.Figure:
        """
        Cria um card de KPI

        Args:
            title: Título do KPI
            value: Valor principal
            delta: Variação percentual (opcional)
            delta_label: Label da variação

        Returns:
            Figura do Plotly
        """
        fig = go.Figure()

        # Adicionar texto principal
        fig.add_annotation(
            text=f"<b>{value}</b>",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.7,
            showarrow=False,
            font={"size": 32, "color": ChartComponents.COLORS["primary"]},
        )

        # Adicionar título
        fig.add_annotation(
            text=title,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.4,
            showarrow=False,
            font={"size": 16, "color": ChartComponents.COLORS["dark"]},
        )

        # Adicionar delta se fornecido
        if delta is not None:
            color = ChartComponents.COLORS["success"] if delta >= 0 else ChartComponents.COLORS["danger"]
            symbol = "↗" if delta >= 0 else "↘"

            fig.add_annotation(
                text=f"{symbol} {abs(delta):.1f}% {delta_label}",
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.2,
                showarrow=False,
                font={"size": 12, "color": color},
            )

        fig.update_layout(
            height=150,
            margin={"l": 20, "r": 20, "t": 20, "b": 20},
            showlegend=False,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )

        return fig

    @staticmethod
    def create_line_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str = "", color: str = None) -> go.Figure:
        """
        Cria gráfico de linha

        Args:
            df: DataFrame com dados
            x_col: Coluna do eixo X
            y_col: Coluna do eixo Y
            title: Título do gráfico
            color: Cor da linha

        Returns:
            Figura do Plotly
        """
        fig = px.line(
            df, x=x_col, y=y_col, title=title, color_discrete_sequence=[color or ChartComponents.COLORS["primary"]]
        )

        fig.update_layout(height=400, showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_bar_chart(
        df: pd.DataFrame, x_col: str, y_col: str, title: str = "", orientation: str = "v"
    ) -> go.Figure:
        """
        Cria gráfico de barras

        Args:
            df: DataFrame com dados
            x_col: Coluna do eixo X
            y_col: Coluna do eixo Y
            title: Título do gráfico
            orientation: Orientação ('v' para vertical, 'h' para horizontal)

        Returns:
            Figura do Plotly
        """
        if orientation == "h":
            fig = px.bar(
                df,
                x=y_col,
                y=x_col,
                title=title,
                color_discrete_sequence=ChartComponents.COLOR_PALETTE,
                orientation="h",
            )
        else:
            fig = px.bar(df, x=x_col, y=y_col, title=title, color_discrete_sequence=ChartComponents.COLOR_PALETTE)

        fig.update_layout(height=400, showlegend=False, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_pie_chart(df: pd.DataFrame, names_col: str, values_col: str, title: str = "") -> go.Figure:
        """
        Cria gráfico de pizza

        Args:
            df: DataFrame com dados
            names_col: Coluna com nomes das categorias
            values_col: Coluna com valores
            title: Título do gráfico

        Returns:
            Figura do Plotly
        """
        fig = px.pie(
            df, names=names_col, values=values_col, title=title, color_discrete_sequence=ChartComponents.COLOR_PALETTE
        )

        fig.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_donut_chart(
        df: pd.DataFrame, names_col: str, values_col: str, title: str = "", hole: float = 0.4
    ) -> go.Figure:
        """
        Cria gráfico de rosca

        Args:
            df: DataFrame com dados
            names_col: Coluna com nomes das categorias
            values_col: Coluna com valores
            title: Título do gráfico
            hole: Tamanho do buraco central (0-1)

        Returns:
            Figura do Plotly
        """
        fig = px.pie(
            df,
            names=names_col,
            values=values_col,
            title=title,
            hole=hole,
            color_discrete_sequence=ChartComponents.COLOR_PALETTE,
        )

        fig.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_funnel_chart(df: pd.DataFrame, x_col: str, y_col: str, title: str = "") -> go.Figure:
        """
        Cria gráfico de funil

        Args:
            df: DataFrame com dados
            x_col: Coluna com etapas
            y_col: Coluna com valores
            title: Título do gráfico

        Returns:
            Figura do Plotly
        """
        fig = go.Figure(
            go.Funnel(
                y=df[x_col],
                x=df[y_col],
                textinfo="value+percent initial",
                marker={"color": ChartComponents.COLOR_PALETTE},
            )
        )

        fig.update_layout(title=title, height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_dual_axis_chart(
        df: pd.DataFrame, x_col: str, y1_col: str, y2_col: str, y1_title: str = "", y2_title: str = "", title: str = ""
    ) -> go.Figure:
        """
        Cria gráfico com dois eixos Y

        Args:
            df: DataFrame com dados
            x_col: Coluna do eixo X
            y1_col: Coluna do primeiro eixo Y
            y2_col: Coluna do segundo eixo Y
            y1_title: Título do primeiro eixo Y
            y2_title: Título do segundo eixo Y
            title: Título do gráfico

        Returns:
            Figura do Plotly
        """
        fig = make_subplots(specs=[[{"secondary_y": True}]])

        # Adicionar primeira série
        fig.add_trace(
            go.Scatter(x=df[x_col], y=df[y1_col], name=y1_title),
            secondary_y=False,
        )

        # Adicionar segunda série
        fig.add_trace(
            go.Scatter(x=df[x_col], y=df[y2_col], name=y2_title),
            secondary_y=True,
        )

        # Configurar eixos
        fig.update_xaxes(title_text=x_col)
        fig.update_yaxes(title_text=y1_title, secondary_y=False)
        fig.update_yaxes(title_text=y2_title, secondary_y=True)

        fig.update_layout(title=title, height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_heatmap(df: pd.DataFrame, x_col: str, y_col: str, values_col: str, title: str = "") -> go.Figure:
        """
        Cria mapa de calor

        Args:
            df: DataFrame com dados
            x_col: Coluna do eixo X
            y_col: Coluna do eixo Y
            values_col: Coluna com valores
            title: Título do gráfico

        Returns:
            Figura do Plotly
        """
        fig = px.density_heatmap(df, x=x_col, y=y_col, z=values_col, title=title, color_continuous_scale="Blues")

        fig.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def create_gauge_chart(value: float, max_value: float, title: str = "", color: str = None) -> go.Figure:
        """
        Cria gráfico de medidor (gauge)

        Args:
            value: Valor atual
            max_value: Valor máximo
            title: Título do gráfico
            color: Cor do medidor

        Returns:
            Figura do Plotly
        """
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number+delta",
                value=value,
                domain={"x": [0, 1], "y": [0, 1]},
                title={"text": title},
                delta={"reference": max_value * 0.8},
                gauge={
                    "axis": {"range": [None, max_value]},
                    "bar": {"color": color or ChartComponents.COLORS["primary"]},
                    "steps": [
                        {"range": [0, max_value * 0.5], "color": "lightgray"},
                        {"range": [max_value * 0.5, max_value * 0.8], "color": "gray"},
                    ],
                    "threshold": {"line": {"color": "red", "width": 4}, "thickness": 0.75, "value": max_value * 0.9},
                },
            )
        )

        fig.update_layout(height=300, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")

        return fig

    @staticmethod
    def format_currency(value: float) -> str:
        """Formata valor como moeda brasileira"""
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    @staticmethod
    def format_percentage(value: float) -> str:
        """Formata valor como percentual"""
        return f"{value:.1f}%"
