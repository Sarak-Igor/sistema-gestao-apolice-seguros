"""
Camada de Serviços Híbridos
Orquestra operações transacionais entre MySQL e MongoDB
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from database_hibrido import DatabaseHibridoManager

# Configurar logger
logger = logging.getLogger(__name__)


class ServicosHibridos:
    """Camada de serviços que orquestra operações híbridas"""

    def __init__(self):
        self.db_hibrido = DatabaseHibridoManager()

    def emitir_apolice(
        self, cliente_id: int, seguro_id: int, valor_premio: float, forma_cobranca: str = "Anual", usuario_id: int = 1
    ) -> Dict[str, Any]:
        """
        Emite uma nova apólice usando procedure MySQL e log no MongoDB

        Args:
            cliente_id: ID do cliente
            seguro_id: ID do seguro
            valor_premio: Valor do prêmio
            forma_cobranca: Forma de cobrança (Mensal, Trimestral, Semestral, Anual)
            usuario_id: ID do usuário que está emitindo

        Returns:
            Dict com resultado da operação
        """
        try:
            logger.info(f"Iniciando emissão de apólice para cliente {cliente_id}")

            # Verificar se cliente existe
            cliente = self.db_hibrido.obter_cliente_por_cpf(self._obter_cpf_cliente_por_id(cliente_id))
            if not cliente:
                return {"sucesso": False, "mensagem": "Cliente não encontrado", "apolice_id": None}

            # Verificar se seguro existe
            seguro = self._obter_seguro_por_id(seguro_id)
            if not seguro:
                return {"sucesso": False, "mensagem": "Seguro não encontrado", "apolice_id": None}

            # Usar procedure MySQL se disponível
            try:
                # Tentar usar procedure MySQL
                cursor = self.db_hibrido.mysql_manager.get_connection().cursor()
                cursor.callproc("sp_emitir_apolice", (cliente_id, seguro_id, valor_premio, forma_cobranca, usuario_id))

                # Buscar resultado
                for result in cursor.stored_results():
                    resultado = result.fetchone()
                    apolice_id = resultado[0] if resultado else None
                    mensagem = resultado[1] if resultado and len(resultado) > 1 else "Apólice emitida"

                cursor.close()

            except Exception as e:
                logger.warning(f"Procedure não disponível, usando método direto: {e}")
                # Fallback para método direto
                apolice_data = {
                    "numero": f"AP{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "cliente_id": cliente_id,
                    "seguro_id": seguro_id,
                    "status": "Ativa",
                    "premio": valor_premio,
                    "valor_segurado": seguro["valor_segurado"],
                }
                apolice_id = self.db_hibrido.criar_apolice(apolice_data, usuario_id)
                mensagem = "Apólice emitida via método direto"

            if apolice_id:
                # Log detalhado no MongoDB
                self._log_operacao_completa(
                    usuario_id=usuario_id,
                    operacao="EMITIR_APOLICE",
                    entidade="apolice",
                    entidade_id=apolice_id,
                    detalhes={
                        "cliente_id": cliente_id,
                        "seguro_id": seguro_id,
                        "valor_premio": valor_premio,
                        "forma_cobranca": forma_cobranca,
                        "cliente_nome": cliente["nome"],
                        "seguro_tipo": seguro["tipo_seguro"],
                    },
                )

                logger.info(f"Apólice {apolice_id} emitida com sucesso")
                return {"sucesso": True, "mensagem": mensagem, "apolice_id": apolice_id}
            else:
                return {"sucesso": False, "mensagem": "Erro ao emitir apólice", "apolice_id": None}

        except Exception as e:
            logger.error(f"Erro ao emitir apólice: {e}")
            return {"sucesso": False, "mensagem": f"Erro interno: {str(e)}", "apolice_id": None}

    def registrar_sinistro(
        self,
        apolice_id: int,
        data_ocorrencia: str,
        descricao: str,
        valor_prejuizo: float = 0.0,
        usuario_id: int = 1,
        anexos: List[Dict] = None,
    ) -> Dict[str, Any]:
        """
        Registra um novo sinistro usando procedure MySQL e anexos no MongoDB

        Args:
            apolice_id: ID da apólice
            data_ocorrencia: Data da ocorrência
            descricao: Descrição do sinistro
            valor_prejuizo: Valor do prejuízo
            usuario_id: ID do usuário
            anexos: Lista de anexos (opcional)

        Returns:
            Dict com resultado da operação
        """
        try:
            logger.info(f"Iniciando registro de sinistro para apólice {apolice_id}")

            # Verificar se apólice existe e está ativa
            apolice = self._obter_apolice_por_id(apolice_id)
            if not apolice:
                return {"sucesso": False, "mensagem": "Apólice não encontrada", "sinistro_id": None}

            if apolice["status"] != "Ativa":
                return {"sucesso": False, "mensagem": "Apólice não está ativa", "sinistro_id": None}

            # Usar procedure MySQL se disponível
            try:
                cursor = self.db_hibrido.mysql_manager.get_connection().cursor()
                cursor.callproc("sp_registrar_sinistro", (apolice_id, data_ocorrencia, descricao, usuario_id))

                # Buscar resultado
                for result in cursor.stored_results():
                    resultado = result.fetchone()
                    sinistro_id = resultado[0] if resultado else None
                    mensagem = resultado[1] if resultado and len(resultado) > 1 else "Sinistro registrado"

                cursor.close()

            except Exception as e:
                logger.warning(f"Procedure não disponível, usando método direto: {e}")
                # Fallback para método direto
                sinistro_data = {
                    "apolice_id": apolice_id,
                    "data_ocorrencia": data_ocorrencia,
                    "descricao": descricao,
                    "status": "Aberto",
                    "valor_prejuizo": valor_prejuizo,
                }
                sinistro_id = self.db_hibrido.criar_sinistro(sinistro_data, usuario_id)
                mensagem = "Sinistro registrado via método direto"

            if sinistro_id:
                # Processar anexos no MongoDB
                anexos_processados = []
                if anexos:
                    for anexo in anexos:
                        anexo_id = self.db_hibrido.adicionar_anexo_sinistro(
                            sinistro_id=sinistro_id,
                            tipo_anexo=anexo.get("tipo", "documento"),
                            conteudo_base64=anexo.get("conteudo_base64", ""),
                            relatorio_pericial=anexo.get("relatorio_pericial", ""),
                        )
                        if anexo_id:
                            anexos_processados.append(anexo_id)

                # Log detalhado no MongoDB
                self._log_operacao_completa(
                    usuario_id=usuario_id,
                    operacao="REGISTRAR_SINISTRO",
                    entidade="sinistro",
                    entidade_id=sinistro_id,
                    detalhes={
                        "apolice_id": apolice_id,
                        "data_ocorrencia": data_ocorrencia,
                        "valor_prejuizo": valor_prejuizo,
                        "anexos_processados": len(anexos_processados),
                        "cliente_id": apolice["id_cliente"],
                    },
                )

                logger.info(f"Sinistro {sinistro_id} registrado com sucesso")
                return {
                    "sucesso": True,
                    "mensagem": mensagem,
                    "sinistro_id": sinistro_id,
                    "anexos_processados": len(anexos_processados),
                }
            else:
                return {"sucesso": False, "mensagem": "Erro ao registrar sinistro", "sinistro_id": None}

        except Exception as e:
            logger.error(f"Erro ao registrar sinistro: {e}")
            return {"sucesso": False, "mensagem": f"Erro interno: {str(e)}", "sinistro_id": None}

    def atualizar_status_apolice(
        self, apolice_id: int, novo_status: str, usuario_id: int = 1, observacoes: str = ""
    ) -> Dict[str, Any]:
        """
        Atualiza status da apólice usando procedure MySQL e log no MongoDB

        Args:
            apolice_id: ID da apólice
            novo_status: Novo status
            usuario_id: ID do usuário
            observacoes: Observações da mudança

        Returns:
            Dict com resultado da operação
        """
        try:
            logger.info(f"Atualizando status da apólice {apolice_id} para {novo_status}")

            # Verificar se apólice existe
            apolice = self._obter_apolice_por_id(apolice_id)
            if not apolice:
                return {"sucesso": False, "mensagem": "Apólice não encontrada"}

            # Usar procedure MySQL se disponível
            try:
                cursor = self.db_hibrido.mysql_manager.get_connection().cursor()
                cursor.callproc("sp_atualizar_status_apolice", (apolice_id, novo_status, usuario_id, observacoes))

                # Buscar resultado
                for result in cursor.stored_results():
                    resultado = result.fetchone()
                    mensagem = resultado[0] if resultado else "Status atualizado"

                cursor.close()

            except Exception as e:
                logger.warning(f"Procedure não disponível, usando método direto: {e}")
                # Fallback para método direto
                query = """
                    UPDATE apolice
                    SET status = %s
                    WHERE id_apolice = %s
                """
                self.db_hibrido.mysql_manager.execute_query(query, (novo_status, apolice_id), fetch=False)
                mensagem = "Status atualizado via método direto"

            # Log detalhado no MongoDB
            self._log_operacao_completa(
                usuario_id=usuario_id,
                operacao="ATUALIZAR_STATUS_APOLICE",
                entidade="apolice",
                entidade_id=apolice_id,
                detalhes={
                    "status_anterior": apolice["status"],
                    "status_novo": novo_status,
                    "observacoes": observacoes,
                    "cliente_id": apolice["id_cliente"],
                },
            )

            logger.info(f"Status da apólice {apolice_id} atualizado para {novo_status}")
            return {"sucesso": True, "mensagem": mensagem}

        except Exception as e:
            logger.error(f"Erro ao atualizar status da apólice: {e}")
            return {"sucesso": False, "mensagem": f"Erro interno: {str(e)}"}

    def adicionar_beneficiario(
        self, apolice_id: int, nome: str, cpf: str, grau_parentesco: str, percentual: float, usuario_id: int = 1
    ) -> Dict[str, Any]:
        """
        Adiciona beneficiário usando procedure MySQL e log no MongoDB

        Args:
            apolice_id: ID da apólice
            nome: Nome do beneficiário
            cpf: CPF do beneficiário
            grau_parentesco: Grau de parentesco
            percentual: Percentual do beneficiário
            usuario_id: ID do usuário

        Returns:
            Dict com resultado da operação
        """
        try:
            logger.info(f"Adicionando beneficiário {nome} à apólice {apolice_id}")

            # Usar procedure MySQL se disponível
            try:
                cursor = self.db_hibrido.mysql_manager.get_connection().cursor()
                cursor.callproc(
                    "sp_adicionar_beneficiario", (apolice_id, nome, cpf, grau_parentesco, percentual, usuario_id)
                )

                # Buscar resultado
                for result in cursor.stored_results():
                    resultado = result.fetchone()
                    beneficiario_id = resultado[0] if resultado else None
                    mensagem = resultado[1] if resultado and len(resultado) > 1 else "Beneficiário adicionado"

                cursor.close()

            except Exception as e:
                logger.warning(f"Procedure não disponível, usando método direto: {e}")
                # Fallback para método direto
                query = """
                    INSERT INTO beneficiario (nome, cpf, grau_parentesco, percentual, id_apolice)
                    VALUES (%s, %s, %s, %s, %s)
                """
                beneficiario_id = self.db_hibrido.mysql_manager.execute_query(
                    query, (nome, cpf, grau_parentesco, percentual, apolice_id), fetch=False
                )
                mensagem = "Beneficiário adicionado via método direto"

            if beneficiario_id:
                # Log detalhado no MongoDB
                self._log_operacao_completa(
                    usuario_id=usuario_id,
                    operacao="ADICIONAR_BENEFICIARIO",
                    entidade="beneficiario",
                    entidade_id=beneficiario_id,
                    detalhes={
                        "apolice_id": apolice_id,
                        "nome": nome,
                        "cpf": cpf,
                        "grau_parentesco": grau_parentesco,
                        "percentual": percentual,
                    },
                )

                logger.info(f"Beneficiário {nome} adicionado com ID {beneficiario_id}")
                return {"sucesso": True, "mensagem": mensagem, "beneficiario_id": beneficiario_id}
            else:
                return {"sucesso": False, "mensagem": "Erro ao adicionar beneficiário", "beneficiario_id": None}

        except Exception as e:
            logger.error(f"Erro ao adicionar beneficiário: {e}")
            return {"sucesso": False, "mensagem": f"Erro interno: {str(e)}", "beneficiario_id": None}

    def obter_relatorio_completo_cliente(self, cliente_id: int) -> Dict[str, Any]:
        """
        Obtém relatório completo do cliente combinando dados MySQL e MongoDB

        Args:
            cliente_id: ID do cliente

        Returns:
            Dict com relatório completo
        """
        try:
            logger.info(f"Gerando relatório completo do cliente {cliente_id}")

            # Dados estruturados do MySQL
            cliente = self._obter_cliente_por_id(cliente_id)
            if not cliente:
                return {"sucesso": False, "mensagem": "Cliente não encontrado"}

            # Apólices do cliente
            apolices = self._obter_apolices_por_cliente(cliente_id)

            # Sinistros do cliente
            sinistros = self._obter_sinistros_por_cliente(cliente_id)

            # Dados não estruturados do MongoDB
            documentos_cliente = self.db_hibrido.mongodb_manager.find_documents(
                "clientes_docs", {"cliente_id": cliente_id}
            )

            # Logs relacionados ao cliente
            logs_cliente = self.db_hibrido.mongodb_manager.find_documents(
                "logs_completos", {"detalhes.cliente_id": cliente_id}
            )

            relatorio = {
                "sucesso": True,
                "cliente": cliente,
                "apolices": apolices,
                "sinistros": sinistros,
                "documentos": len(documentos_cliente),
                "logs_relacionados": len(logs_cliente),
                "resumo": {
                    "total_apolices": len(apolices),
                    "apolices_ativas": len([a for a in apolices if a["status"] == "Ativa"]),
                    "total_sinistros": len(sinistros),
                    "sinistros_abertos": len([s for s in sinistros if s["status"] == "Aberto"]),
                },
            }

            logger.info(f"Relatório do cliente {cliente_id} gerado com sucesso")
            return relatorio

        except Exception as e:
            logger.error(f"Erro ao gerar relatório do cliente: {e}")
            return {"sucesso": False, "mensagem": f"Erro interno: {str(e)}"}

    # ========== MÉTODOS AUXILIARES ==========

    def _obter_cpf_cliente_por_id(self, cliente_id: int) -> str:
        """Obtém CPF do cliente por ID"""
        query = "SELECT cpf FROM cliente WHERE id_cliente = %s"
        result = self.db_hibrido.mysql_manager.execute_query(query, (cliente_id,))
        return result[0]["cpf"] if result else None

    def _obter_seguro_por_id(self, seguro_id: int) -> Optional[Dict]:
        """Obtém seguro por ID"""
        query = "SELECT * FROM seguro WHERE id_seguro = %s"
        result = self.db_hibrido.mysql_manager.execute_query(query, (seguro_id,))
        return result[0] if result else None

    def _obter_apolice_por_id(self, apolice_id: int) -> Optional[Dict]:
        """Obtém apólice por ID"""
        query = """
            SELECT a.*, c.nome as cliente_nome, s.tipo_seguro
            FROM apolice a
            JOIN cliente c ON a.id_cliente = c.id_cliente
            JOIN seguro s ON a.id_seguro = s.id_seguro
            WHERE a.id_apolice = %s
        """
        result = self.db_hibrido.mysql_manager.execute_query(query, (apolice_id,))
        return result[0] if result else None

    def _obter_cliente_por_id(self, cliente_id: int) -> Optional[Dict]:
        """Obtém cliente por ID"""
        query = "SELECT * FROM cliente WHERE id_cliente = %s"
        result = self.db_hibrido.mysql_manager.execute_query(query, (cliente_id,))
        return result[0] if result else None

    def _obter_apolices_por_cliente(self, cliente_id: int) -> List[Dict]:
        """Obtém apólices do cliente"""
        query = """
            SELECT a.*, s.tipo_seguro, s.valor_segurado
            FROM apolice a
            JOIN seguro s ON a.id_seguro = s.id_seguro
            WHERE a.id_cliente = %s
        """
        return self.db_hibrido.mysql_manager.execute_query(query, (cliente_id,))

    def _obter_sinistros_por_cliente(self, cliente_id: int) -> List[Dict]:
        """Obtém sinistros do cliente"""
        query = """
            SELECT s.*, a.numero as apolice_numero
            FROM sinistro s
            JOIN apolice a ON s.id_apolice = a.id_apolice
            WHERE a.id_cliente = %s
        """
        return self.db_hibrido.mysql_manager.execute_query(query, (cliente_id,))

    def _log_operacao_completa(self, usuario_id: int, operacao: str, entidade: str, entidade_id: int, detalhes: Dict):
        """Registra log completo da operação no MongoDB"""
        try:
            log_document = {
                "usuario_id": usuario_id,
                "data_evento": datetime.now(),
                "tipo_evento": operacao,
                "descricao": f"{operacao} em {entidade}",
                "entidade": entidade,
                "entidade_id": entidade_id,
                "detalhes": detalhes,
                "ip_origem": "127.0.0.1",
                "user_agent": "Sistema Híbrido",
                "timestamp": datetime.now().isoformat(),
            }

            self.db_hibrido.mongodb_manager.insert_document("logs_completos", log_document)

        except Exception as e:
            logger.error(f"Erro ao registrar log da operação: {e}")

    def close(self):
        """Fecha conexões"""
        self.db_hibrido.close()
