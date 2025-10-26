"""
Database Connector para Frontend Streamlit
Integra com o sistema híbrido MySQL + MongoDB existente
"""

import logging
import os
import sys
from typing import Any, Dict

import pandas as pd

# Adicionar o diretório raiz ao path para importar módulos existentes
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from database_hibrido import DatabaseHibridoManager
from servicos_hibridos import ServicosHibridos

# Configurar logger
logger = logging.getLogger(__name__)


class StreamlitDatabaseConnector:
    """Conector de banco de dados para Streamlit"""

    def __init__(self):
        self.db_hibrido = None
        self.servicos = None
        self._initialize_connections()

    def _initialize_connections(self):
        """Inicializa conexões com os bancos"""
        try:
            self.db_hibrido = DatabaseHibridoManager()
            self.servicos = ServicosHibridos()
            logger.info("Conexões com bancos de dados estabelecidas")
        except Exception as e:
            logger.error(f"Erro ao conectar com bancos: {e}")
            raise

    # ========== MÉTODOS DE DASHBOARD ==========

    def get_dashboard_kpis(self) -> Dict[str, Any]:
        """Obtém KPIs principais para o dashboard"""
        try:
            # Total de clientes
            clientes = self.db_hibrido.listar_clientes()
            total_clientes = len(clientes)

            # Total de apólices ativas
            query_apolices = """
                SELECT COUNT(*) as total, COALESCE(SUM(valor_premio), 0) as receita_total
                FROM apolice WHERE status = 'Ativa'
            """
            result_apolices = self.db_hibrido.mysql_manager.execute_query(query_apolices)
            total_apolices_ativas = result_apolices[0]["total"] if result_apolices else 0
            receita_total = result_apolices[0]["receita_total"] if result_apolices else 0

            # Total de sinistros
            query_sinistros = """
                SELECT
                    COUNT(*) as total,
                    COALESCE(SUM(valor_prejuizo), 0) as valor_total
                FROM sinistro
            """
            result_sinistros = self.db_hibrido.mysql_manager.execute_query(query_sinistros)
            total_sinistros = result_sinistros[0]["total"] if result_sinistros else 0
            valor_total_sinistros = result_sinistros[0]["valor_total"] if result_sinistros else 0

            # Taxa de sinistralidade
            taxa_sinistralidade = (valor_total_sinistros / receita_total * 100) if receita_total > 0 else 0

            return {
                "total_clientes": total_clientes,
                "total_apolices_ativas": total_apolices_ativas,
                "total_sinistros": total_sinistros,
                "receita_total": receita_total or 0,
                "valor_total_sinistros": valor_total_sinistros or 0,
                "taxa_sinistralidade": round(taxa_sinistralidade, 2),
            }
        except Exception as e:
            logger.error(f"Erro ao obter KPIs: {e}")
            return {
                "total_clientes": 0,
                "total_apolices_ativas": 0,
                "total_sinistros": 0,
                "receita_total": 0,
                "valor_total_sinistros": 0,
                "taxa_sinistralidade": 0,
            }

    def get_receita_mensal_data(self, meses: int = 12) -> pd.DataFrame:
        """Obtém dados de receita mensal para gráfico"""
        try:
            query = """
                SELECT
                    DATE_FORMAT(data_emissao, '%Y-%m') as mes,
                    SUM(valor_premio) as receita
                FROM apolice
                WHERE data_emissao >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
                GROUP BY DATE_FORMAT(data_emissao, '%Y-%m')
                ORDER BY mes
            """
            result = self.db_hibrido.mysql_manager.execute_query(query, (meses,))
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados de receita mensal: {e}")
            return pd.DataFrame()

    def get_apolices_por_tipo_data(self) -> pd.DataFrame:
        """Obtém dados de apólices por tipo de seguro"""
        try:
            query = """
                SELECT
                    s.tipo_seguro,
                    COUNT(a.id_apolice) as quantidade,
                    SUM(a.valor_premio) as receita
                FROM seguro s
                LEFT JOIN apolice a ON s.id_seguro = a.id_seguro
                GROUP BY s.tipo_seguro
                ORDER BY quantidade DESC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query)
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados de apólices por tipo: {e}")
            return pd.DataFrame()

    def get_sinistros_por_status_data(self) -> pd.DataFrame:
        """Obtém dados de sinistros por status"""
        try:
            query = """
                SELECT
                    status,
                    COUNT(*) as quantidade,
                    SUM(valor_prejuizo) as valor_total
                FROM sinistro
                GROUP BY status
                ORDER BY quantidade DESC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query)
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados de sinistros por status: {e}")
            return pd.DataFrame()

    def get_top_clientes_data(self, limite: int = 10) -> pd.DataFrame:
        """Obtém dados dos top clientes"""
        try:
            query = """
                SELECT
                    c.nome,
                    c.cpf,
                    COUNT(a.id_apolice) as total_apolices,
                    SUM(a.valor_premio) as valor_total_premios
                FROM cliente c
                LEFT JOIN apolice a ON c.id_cliente = a.id_cliente
                GROUP BY c.id_cliente, c.nome, c.cpf
                ORDER BY valor_total_premios DESC
                LIMIT %s
            """
            result = self.db_hibrido.mysql_manager.execute_query(query, (limite,))
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados dos top clientes: {e}")
            return pd.DataFrame()

    # ========== MÉTODOS DE CLIENTES ==========

    def get_clientes_data(self) -> pd.DataFrame:
        """Obtém dados de todos os clientes"""
        try:
            clientes = self.db_hibrido.listar_clientes()
            return pd.DataFrame(clientes)
        except Exception as e:
            logger.error(f"Erro ao obter dados de clientes: {e}")
            return pd.DataFrame()

    def get_cliente_detalhes(self, cliente_id: int) -> Dict[str, Any]:
        """Obtém detalhes completos de um cliente"""
        try:
            relatorio = self.servicos.obter_relatorio_completo_cliente(cliente_id)
            return relatorio
        except Exception as e:
            logger.error(f"Erro ao obter detalhes do cliente {cliente_id}: {e}")
            return {"sucesso": False, "mensagem": str(e)}

    def criar_cliente(self, dados_cliente: Dict[str, Any], usuario_id: int = 1) -> Dict[str, Any]:
        """Cria um novo cliente"""
        try:
            cliente_id = self.db_hibrido.criar_cliente(dados_cliente, usuario_id)
            if cliente_id:
                return {"sucesso": True, "cliente_id": cliente_id, "mensagem": "Cliente criado com sucesso"}
            else:
                return {"sucesso": False, "mensagem": "Erro ao criar cliente"}
        except Exception as e:
            logger.error(f"Erro ao criar cliente: {e}")
            return {"sucesso": False, "mensagem": str(e)}

    # ========== MÉTODOS DE APÓLICES ==========

    def get_apolices_data(self) -> pd.DataFrame:
        """Obtém dados de todas as apólices"""
        try:
            query = """
                SELECT
                    a.id_apolice,
                    a.id_apolice as numero_apolice,
                    c.nome as cliente_nome,
                    s.tipo_seguro,
                    a.status,
                    a.valor_premio,
                    a.data_emissao,
                    a.data_vencimento,
                    a.forma_cobranca
                FROM apolice a
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro s ON a.id_seguro = s.id_seguro
                ORDER BY a.data_emissao DESC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query)
            if not result:
                logger.warning("Nenhuma apólice encontrada no banco")
                return pd.DataFrame()
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados de apólices: {e}")
            return pd.DataFrame()

    def get_apolices_vencendo_data(self, dias: int = 30) -> pd.DataFrame:
        """Obtém apólices vencendo nos próximos X dias"""
        try:
            query = """
                SELECT
                    a.id_apolice,
                    a.id_apolice as numero_apolice,
                    c.nome as cliente_nome,
                    s.tipo_seguro,
                    a.data_emissao,
                    a.data_vencimento,
                    a.valor_premio,
                    DATEDIFF(a.data_vencimento, CURDATE()) as dias_para_vencer
                FROM apolice a
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro s ON a.id_seguro = s.id_seguro
                WHERE a.data_vencimento BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL %s DAY)
                AND a.status = 'Ativa'
                ORDER BY a.data_vencimento ASC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query, (dias,))
            if not result:
                logger.warning(f"Nenhuma apólice vencendo nos próximos {dias} dias")
                return pd.DataFrame()
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter apólices vencendo: {e}")
            return pd.DataFrame()

    def emitir_apolice(self, dados_apolice: Dict[str, Any], usuario_id: int = 1) -> Dict[str, Any]:
        """Emite uma nova apólice"""
        try:
            resultado = self.servicos.emitir_apolice(
                cliente_id=dados_apolice["cliente_id"],
                seguro_id=dados_apolice["seguro_id"],
                valor_premio=dados_apolice["valor_premio"],
                forma_cobranca=dados_apolice.get("forma_cobranca", "Anual"),
                usuario_id=usuario_id,
            )
            return resultado
        except Exception as e:
            logger.error(f"Erro ao emitir apólice: {e}")
            return {"sucesso": False, "mensagem": str(e)}

    # ========== MÉTODOS DE SINISTROS ==========

    def get_sinistros_data(self) -> pd.DataFrame:
        """Obtém dados de todos os sinistros"""
        try:
            query = """
                SELECT
                    s.id_sinistro,
                    a.id_apolice as apolice_numero,
                    c.nome as cliente_nome,
                    s.data_ocorrencia,
                    s.status,
                    s.descricao,
                    s.valor_prejuizo,
                    seg.tipo_seguro
                FROM sinistro s
                JOIN apolice a ON s.id_apolice = a.id_apolice
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro seg ON a.id_seguro = seg.id_seguro
                ORDER BY s.data_ocorrencia DESC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query)
            if not result:
                logger.warning("Nenhum sinistro encontrado no banco")
                return pd.DataFrame()
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter dados de sinistros: {e}")
            return pd.DataFrame()

    def get_sinistros_pendentes_data(self) -> pd.DataFrame:
        """Obtém sinistros pendentes"""
        try:
            query = """
                SELECT
                    s.id_sinistro,
                    a.id_apolice as apolice_numero,
                    c.nome as cliente_nome,
                    s.data_ocorrencia,
                    s.status,
                    s.descricao,
                    s.valor_prejuizo,
                    seg.tipo_seguro,
                    DATEDIFF(CURDATE(), s.data_ocorrencia) as dias_pendente
                FROM sinistro s
                JOIN apolice a ON s.id_apolice = a.id_apolice
                JOIN cliente c ON a.id_cliente = c.id_cliente
                JOIN seguro seg ON a.id_seguro = seg.id_seguro
                WHERE s.status IN ('Aberto', 'Em an??lise')
                ORDER BY s.data_ocorrencia ASC
            """
            result = self.db_hibrido.mysql_manager.execute_query(query)
            if not result:
                logger.warning("Nenhum sinistro pendente encontrado")
                return pd.DataFrame()
            return pd.DataFrame(result)
        except Exception as e:
            logger.error(f"Erro ao obter sinistros pendentes: {e}")
            return pd.DataFrame()

    def atualizar_valores_estimados_sinistros(self):
        """Atualiza valores estimados de sinistros sem valor"""
        try:
            query = """
                UPDATE sinistro s
                JOIN apolice a ON s.id_apolice = a.id_apolice
                SET s.valor_prejuizo = CASE
                    WHEN s.status = 'Pago' THEN a.valor_premio * 0.40
                    WHEN s.status = 'Aprovado' THEN a.valor_premio * 0.35
                    WHEN s.status IN ('Aberto', 'Em análise') THEN a.valor_premio * 0.30
                    ELSE 0
                END
                WHERE s.valor_prejuizo = 0 OR s.valor_prejuizo IS NULL
            """
            self.db_hibrido.mysql_manager.execute_query(query)
            logger.info("Valores estimados atualizados com sucesso")
            return True
        except Exception as e:
            logger.error(f"Erro ao atualizar valores estimados: {e}")
            return False

    def registrar_sinistro(self, dados_sinistro: Dict[str, Any], usuario_id: int = 1) -> Dict[str, Any]:
        """Registra um novo sinistro"""
        try:
            resultado = self.servicos.registrar_sinistro(
                apolice_id=dados_sinistro["apolice_id"],
                data_ocorrencia=dados_sinistro["data_ocorrencia"],
                descricao=dados_sinistro["descricao"],
                valor_prejuizo=dados_sinistro.get("valor_prejuizo", 0),
                usuario_id=usuario_id,
            )
            return resultado
        except Exception as e:
            logger.error(f"Erro ao registrar sinistro: {e}")
            return {"sucesso": False, "mensagem": str(e)}

    # ========== MÉTODOS DE RELATÓRIOS ==========

    def get_relatorio_financeiro(self, ano: int = None) -> Dict[str, Any]:
        """Obtém relatório financeiro"""
        try:
            if not ano:
                ano = pd.Timestamp.now().year

            query = """
                SELECT
                    MONTH(data_emissao) as mes,
                    SUM(valor_premio) as receita,
                    COUNT(*) as total_apolices
                FROM apolice
                WHERE YEAR(data_emissao) = %s
                GROUP BY MONTH(data_emissao)
                ORDER BY mes
            """
            result = self.db_hibrido.mysql_manager.execute_query(query, (ano,))

            return {"sucesso": True, "dados": pd.DataFrame(result), "ano": ano}
        except Exception as e:
            logger.error(f"Erro ao obter relatório financeiro: {e}")
            return {"sucesso": False, "mensagem": str(e)}

    # ========== MÉTODOS DE AUDITORIA ==========

    def get_logs_auditoria(self, limite: int = 100) -> pd.DataFrame:
        """Obtém logs de auditoria do MongoDB"""
        try:
            logs = self.db_hibrido.obter_logs_auditoria(limite)
            return pd.DataFrame(logs)
        except Exception as e:
            logger.error(f"Erro ao obter logs de auditoria: {e}")
            return pd.DataFrame()

    def close(self):
        """Fecha conexões"""
        if self.db_hibrido:
            self.db_hibrido.close()
        if self.servicos:
            self.servicos.close()
