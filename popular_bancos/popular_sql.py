#!/usr/bin/env python3
"""
Script para Popular MySQL com Dados Fictícios
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import json
import logging
import os
import random
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

import mysql.connector
from mysql.connector import Error as MySQLError

# Adicionar diretório pai ao path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from popular_bancos.config_popular import (
    obter_config_mysql,
    obter_distribuicao_apolices,
    obter_distribuicao_pagamentos,
    obter_distribuicao_sinistros,
    obter_perfis_usuario,
    obter_quantidade,
    obter_tipos_seguro,
)
from popular_bancos.dados_ficticios import criar_gerador

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("popular_sql.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class PopularMySQL:
    """Classe para popular MySQL com dados fictícios"""

    def __init__(self):
        """Inicializar conexão e gerador de dados"""
        self.connection = None
        self.gerador = criar_gerador()
        self.ids_gerados = {
            "clientes": [],
            "seguros": [],
            "usuarios": [],
            "apolices": [],
            "beneficiarios": [],
            "sinistros": [],
            "pagamentos": [],
        }

        # Configurações
        self.config = obter_config_mysql()
        self.quantidades = {
            "clientes": obter_quantidade("clientes"),
            "seguros": obter_quantidade("seguros"),
            "usuarios": obter_quantidade("usuarios"),
            "apolices": obter_quantidade("apolices"),
            "beneficiarios": obter_quantidade("beneficiarios"),
            "sinistros": obter_quantidade("sinistros"),
            "pagamentos": obter_quantidade("pagamentos"),
            "logs_auditoria": obter_quantidade("logs_auditoria"),
            "historico_apolice": obter_quantidade("historico_apolice"),
        }

        self.distribuicao_apolices = obter_distribuicao_apolices()
        self.distribuicao_pagamentos = obter_distribuicao_pagamentos()
        self.distribuicao_sinistros = obter_distribuicao_sinistros()

        self.conectar()

    def conectar(self):
        """Conectar ao MySQL"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            logger.info("Conexão MySQL estabelecida com sucesso")
        except MySQLError as e:
            logger.error(f"Erro ao conectar MySQL: {e}")
            raise

    def executar_query(self, query: str, params: tuple = None, fetch: bool = True):
        """Executar query no MySQL"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params)

            result = cursor.fetchall() if fetch else cursor.lastrowid

            cursor.close()
            return result
        except MySQLError as e:
            logger.error(f"Erro ao executar query: {e}")
            raise

    def popular_clientes(self):
        """Popular tabela de clientes"""
        logger.info("Inserindo clientes...")

        for i in range(self.quantidades["clientes"]):
            nome = self.gerador.gerar_nome_completo()
            cpf = self.gerador.gerar_cpf_valido()
            data_nasc = self.gerador.gerar_data_nascimento()
            endereco = self.gerador.gerar_endereco_completo()
            telefone = self.gerador.gerar_telefone()
            email = self.gerador.gerar_email(nome)

            query = """
                INSERT INTO cliente (nome, cpf, data_nasc, endereco, telefone, email)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            cliente_id = self.executar_query(query, (nome, cpf, data_nasc, endereco, telefone, email), fetch=False)

            self.ids_gerados["clientes"].append(cliente_id)
            logger.debug(f"Cliente {i+1}/{self.quantidades['clientes']} inserido: {nome}")

        logger.info(f"{len(self.ids_gerados['clientes'])} clientes inseridos")

    def popular_seguros(self):
        """Popular tabela de seguros"""
        logger.info("Inserindo seguros...")

        tipos_seguro = obter_tipos_seguro()
        seguros_por_tipo = self.quantidades["seguros"] // len(tipos_seguro)
        seguros_restantes = self.quantidades["seguros"] % len(tipos_seguro)

        for i, tipo in enumerate(tipos_seguro):
            # Calcular quantos seguros deste tipo criar
            quantidade = seguros_por_tipo + (1 if i < seguros_restantes else 0)

            for _j in range(quantidade):
                valor_segurado = self.gerador.gerar_valor_segurado(tipo)
                detalhes = self.gerador.gerar_detalhes_especificos_seguro(tipo)

                query = """
                    INSERT INTO seguro (tipo_seguro, valor_segurado, detalhes_especificos)
                    VALUES (%s, %s, %s)
                """

                seguro_id = self.executar_query(query, (tipo, valor_segurado, detalhes), fetch=False)

                self.ids_gerados["seguros"].append(seguro_id)
                logger.debug(f"Seguro {tipo} inserido: ID {seguro_id}")

        logger.info(f"{len(self.ids_gerados['seguros'])} seguros inseridos")

    def popular_usuarios(self):
        """Popular tabela de usuários"""
        logger.info("Inserindo usuários...")

        perfis = obter_perfis_usuario()
        usuarios_por_perfil = self.quantidades["usuarios"] // len(perfis)
        usuarios_restantes = self.quantidades["usuarios"] % len(perfis)

        for i, perfil in enumerate(perfis):
            quantidade = usuarios_por_perfil + (1 if i < usuarios_restantes else 0)

            for j in range(quantidade):
                nome = self.gerador.gerar_nome_completo()
                login = f"{nome.split()[0].lower()}{j+1}"
                email = self.gerador.gerar_email(nome)
                ativo = random.choice([True, True, True, False])  # 75% ativos

                query = """
                    INSERT INTO Usuario (nome_completo, login, email, perfil_acesso, ativo)
                    VALUES (%s, %s, %s, %s, %s)
                """

                usuario_id = self.executar_query(query, (nome, login, email, perfil, ativo), fetch=False)

                self.ids_gerados["usuarios"].append(usuario_id)
                logger.debug(f"Usuário {perfil} inserido: {nome}")

        logger.info(f"{len(self.ids_gerados['usuarios'])} usuários inseridos")

    def popular_apolices(self):
        """Popular tabela de apólices"""
        logger.info("Inserindo apólices...")

        # Calcular quantidades por status
        total_apolices = self.quantidades["apolices"]
        apolices_ativas = int(total_apolices * self.distribuicao_apolices["Ativa"])
        apolices_canceladas = int(total_apolices * self.distribuicao_apolices["Cancelada"])
        apolices_suspensas = int(total_apolices * self.distribuicao_apolices["Suspensa"])
        apolices_vencidas = total_apolices - apolices_ativas - apolices_canceladas - apolices_suspensas

        status_distribuicao = (
            ["Ativa"] * apolices_ativas
            + ["Cancelada"] * apolices_canceladas
            + ["Suspensa"] * apolices_suspensas
            + ["Vencida"] * apolices_vencidas
        )

        random.shuffle(status_distribuicao)

        for i in range(total_apolices):
            # Selecionar cliente e seguro aleatórios
            cliente_id = random.choice(self.ids_gerados["clientes"])
            seguro_id = random.choice(self.ids_gerados["seguros"])

            # Obter dados do seguro para calcular prêmio
            query_seguro = "SELECT tipo_seguro, valor_segurado FROM seguro WHERE id_seguro = %s"
            seguro_data = self.executar_query(query_seguro, (seguro_id,))[0]

            valor_segurado = Decimal(str(seguro_data["valor_segurado"]))
            valor_premio = self.gerador.gerar_valor_premio(valor_segurado, seguro_data["tipo_seguro"])

            data_emissao = self.gerador.gerar_data_emissao_apolice()
            status = status_distribuicao[i]

            query = """
                INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro)
                VALUES (%s, %s, %s, %s, %s)
            """

            apolice_id = self.executar_query(
                query, (data_emissao, valor_premio, status, cliente_id, seguro_id), fetch=False
            )

            self.ids_gerados["apolices"].append(
                {
                    "id": apolice_id,
                    "cliente_id": cliente_id,
                    "seguro_id": seguro_id,
                    "status": status,
                    "tipo_seguro": seguro_data["tipo_seguro"],
                }
            )

            logger.debug(f"Apólice {i+1}/{total_apolices} inserida: ID {apolice_id}")

        logger.info(f"{len(self.ids_gerados['apolices'])} apólices inseridas")

    def popular_beneficiarios(self):
        """Popular tabela de beneficiários"""
        logger.info("Inserindo beneficiários...")

        # Filtrar apólices de vida
        apolices_vida = [ap for ap in self.ids_gerados["apolices"] if ap["tipo_seguro"] == "Vida"]

        if not apolices_vida:
            logger.warning("Nenhuma apólice de vida encontrada para beneficiários")
            return

        beneficiarios_por_apolice = self.quantidades["beneficiarios"] // len(apolices_vida)
        beneficiarios_restantes = self.quantidades["beneficiarios"] % len(apolices_vida)

        for i, apolice in enumerate(apolices_vida):
            quantidade = beneficiarios_por_apolice + (1 if i < beneficiarios_restantes else 0)

            # Garantir que a soma dos percentuais não ultrapasse 100%
            percentuais = []
            total_percentual = 0

            for j in range(quantidade):
                if j == quantidade - 1:  # Último beneficiário
                    percentual = 100 - total_percentual
                else:
                    percentual = random.randint(10, min(50, 100 - total_percentual - (quantidade - j - 1) * 10))

                percentuais.append(percentual)
                total_percentual += percentual

            for j in range(quantidade):
                nome = self.gerador.gerar_nome_completo()
                cpf = self.gerador.gerar_cpf_valido()
                grau_parentesco = self.gerador.gerar_grau_parentesco()
                percentual = percentuais[j]

                query = """
                    INSERT INTO beneficiario (nome, cpf, grau_parentesco, id_apolice, percentual)
                    VALUES (%s, %s, %s, %s, %s)
                """

                beneficiario_id = self.executar_query(
                    query, (nome, cpf, grau_parentesco, apolice["id"], percentual), fetch=False
                )

                self.ids_gerados["beneficiarios"].append(beneficiario_id)
                logger.debug(f"Beneficiário inserido para apólice {apolice['id']}: {nome}")

        logger.info(f"{len(self.ids_gerados['beneficiarios'])} beneficiários inseridos")

    def popular_sinistros(self):
        """Popular tabela de sinistros"""
        logger.info("Inserindo sinistros...")

        # Filtrar apenas apólices ativas
        apolices_ativas = [ap for ap in self.ids_gerados["apolices"] if ap["status"] == "Ativa"]

        if not apolices_ativas:
            logger.warning("Nenhuma apólice ativa encontrada para sinistros")
            return

        # Calcular quantidades por status
        total_sinistros = min(self.quantidades["sinistros"], len(apolices_ativas))
        sinistros_abertos = int(total_sinistros * self.distribuicao_sinistros["Aberto"])
        sinistros_analise = int(total_sinistros * self.distribuicao_sinistros["Em análise"])
        sinistros_aprovados = int(total_sinistros * self.distribuicao_sinistros["Aprovado"])
        sinistros_negados = int(total_sinistros * self.distribuicao_sinistros["Negado"])
        sinistros_pagos = (
            total_sinistros - sinistros_abertos - sinistros_analise - sinistros_aprovados - sinistros_negados
        )

        status_distribuicao = (
            ["Aberto"] * sinistros_abertos
            + ["Em análise"] * sinistros_analise
            + ["Aprovado"] * sinistros_aprovados
            + ["Negado"] * sinistros_negados
            + ["Pago"] * sinistros_pagos
        )

        random.shuffle(status_distribuicao)

        for i in range(total_sinistros):
            apolice = random.choice(apolices_ativas)
            data_ocorrencia = self.gerador.gerar_data_ocorrencia_sinistro(
                apolice["data_emissao"] if "data_emissao" in apolice else date.today()
            )
            descricao = self.gerador.gerar_descricao_sinistro(apolice["tipo_seguro"])
            status = status_distribuicao[i]

            query = """
                INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice)
                VALUES (%s, %s, %s, %s)
            """

            sinistro_id = self.executar_query(query, (data_ocorrencia, descricao, status, apolice["id"]), fetch=False)

            self.ids_gerados["sinistros"].append({"id": sinistro_id, "apolice_id": apolice["id"], "status": status})

            logger.debug(f"Sinistro {i+1}/{total_sinistros} inserido: ID {sinistro_id}")

        logger.info(f"{len(self.ids_gerados['sinistros'])} sinistros inseridos")

    def popular_pagamentos(self):
        """Popular tabela de pagamentos"""
        logger.info("Inserindo pagamentos...")

        # Calcular quantidades por status
        total_pagamentos = self.quantidades["pagamentos"]
        pagamentos_pagos = int(total_pagamentos * self.distribuicao_pagamentos["Pago"])
        pagamentos_atrasados = int(total_pagamentos * self.distribuicao_pagamentos["Atrasado"])
        pagamentos_pendentes = int(total_pagamentos * self.distribuicao_pagamentos["Pendente"])
        pagamentos_cancelados = total_pagamentos - pagamentos_pagos - pagamentos_atrasados - pagamentos_pendentes

        status_distribuicao = (
            ["Pago"] * pagamentos_pagos
            + ["Atrasado"] * pagamentos_atrasados
            + ["Pendente"] * pagamentos_pendentes
            + ["Cancelado"] * pagamentos_cancelados
        )

        random.shuffle(status_distribuicao)

        for i in range(total_pagamentos):
            apolice = random.choice(self.ids_gerados["apolices"])

            # Obter valor do prêmio da apólice
            query_apolice = "SELECT valor_premio FROM apolice WHERE id_apolice = %s"
            apolice_data = self.executar_query(query_apolice, (apolice["id"],))[0]
            valor_pago = apolice_data["valor_premio"]

            status = status_distribuicao[i]

            # Ajustar data baseado no status
            if status == "Pago":
                data_pagamento = self.gerador.gerar_data_pagamento(
                    apolice["data_emissao"] if "data_emissao" in apolice else date.today()
                )
            elif status == "Atrasado":
                data_pagamento = date.today() - timedelta(days=random.randint(1, 90))
            elif status == "Pendente":
                data_pagamento = date.today() + timedelta(days=random.randint(1, 30))
            else:  # Cancelado
                data_pagamento = date.today() - timedelta(days=random.randint(1, 30))

            query = """
                INSERT INTO Pagamento (id_apolice, valor_pago, data_pagamento, status_pagamento)
                VALUES (%s, %s, %s, %s)
            """

            pagamento_id = self.executar_query(query, (apolice["id"], valor_pago, data_pagamento, status), fetch=False)

            self.ids_gerados["pagamentos"].append(pagamento_id)
            logger.debug(f"Pagamento {i+1}/{total_pagamentos} inserido: ID {pagamento_id}")

        logger.info(f"{len(self.ids_gerados['pagamentos'])} pagamentos inseridos")

    def popular_logs_auditoria(self):
        """Popular tabela de logs de auditoria"""
        logger.info("Inserindo logs de auditoria...")

        operacoes = ["CRIAÇÃO", "EDIÇÃO", "EXCLUSÃO", "CONSULTA", "LOGIN", "LOGOUT"]
        tabelas = ["cliente", "apolice", "sinistro", "pagamento", "beneficiario", "seguro"]

        for i in range(self.quantidades["logs_auditoria"]):
            usuario_id = random.choice(self.ids_gerados["usuarios"])
            operacao = random.choice(operacoes)
            tabela = random.choice(tabelas)

            # ID do registro afetado (pode ser NULL para consultas)
            id_registro = None
            if operacao != "CONSULTA":
                if tabela == "cliente":
                    id_registro = random.choice(self.ids_gerados["clientes"])
                elif tabela == "apolice":
                    id_registro = random.choice([ap["id"] for ap in self.ids_gerados["apolices"]])
                elif tabela == "sinistro":
                    id_registro = random.choice([s["id"] for s in self.ids_gerados["sinistros"]])
                elif tabela == "pagamento":
                    id_registro = random.choice(self.ids_gerados["pagamentos"])
                elif tabela == "beneficiario":
                    id_registro = random.choice(self.ids_gerados["beneficiarios"])
                elif tabela == "seguro":
                    id_registro = random.choice(self.ids_gerados["seguros"])

            data_hora = datetime.now() - timedelta(days=random.randint(1, 90))
            observacoes = f"Operação {operacao} na tabela {tabela} realizada pelo usuário {usuario_id}"

            query = """
                INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, data_hora, observacoes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            self.executar_query(query, (usuario_id, operacao, tabela, id_registro, data_hora, observacoes), fetch=False)

            logger.debug(f"Log de auditoria {i+1}/{self.quantidades['logs_auditoria']} inserido")

        logger.info(f"{self.quantidades['logs_auditoria']} logs de auditoria inseridos")

    def popular_historico_apolice(self):
        """Popular tabela de histórico de apólices"""
        logger.info("Inserindo histórico de apólices...")

        campos_modificados = ["status", "valor_premio", "data_vencimento", "forma_cobranca"]

        for i in range(self.quantidades["historico_apolice"]):
            apolice = random.choice(self.ids_gerados["apolices"])
            campo = random.choice(campos_modificados)
            usuario_id = random.choice(self.ids_gerados["usuarios"])

            # Gerar valores antigo e novo
            if campo == "status":
                valores_antigos = ["Ativa", "Suspensa", "Cancelada"]
                valores_novos = ["Ativa", "Suspensa", "Cancelada", "Vencida"]
                valor_antigo = random.choice(valores_antigos)
                valor_novo = random.choice([v for v in valores_novos if v != valor_antigo])
            elif campo == "valor_premio":
                valor_antigo = f"{random.randint(1000, 5000)}.00"
                valor_novo = f"{random.randint(1000, 5000)}.00"
            elif campo == "data_vencimento":
                data_antiga = date.today() - timedelta(days=random.randint(30, 365))
                data_nova = date.today() + timedelta(days=random.randint(30, 365))
                valor_antigo = data_antiga.strftime("%Y-%m-%d")
                valor_novo = data_nova.strftime("%Y-%m-%d")
            else:  # forma_cobranca
                formas = ["Mensal", "Trimestral", "Semestral", "Anual"]
                valor_antigo = random.choice(formas)
                valor_novo = random.choice([f for f in formas if f != valor_antigo])

            data_modificacao = datetime.now() - timedelta(days=random.randint(1, 30))

            query = """
                INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel, data_modificacao)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            self.executar_query(
                query, (apolice["id"], campo, valor_antigo, valor_novo, usuario_id, data_modificacao), fetch=False
            )

            logger.debug(f"Histórico de apólice {i+1}/{self.quantidades['historico_apolice']} inserido")

        logger.info(f"{self.quantidades['historico_apolice']} registros de histórico inseridos")

    def popular_todas_tabelas(self):
        """Popular todas as tabelas na ordem correta"""
        logger.info("Iniciando população do MySQL...")

        try:
            # Ordem correta respeitando foreign keys
            self.popular_clientes()
            self.popular_seguros()
            self.popular_usuarios()
            self.popular_apolices()
            self.popular_beneficiarios()
            self.popular_sinistros()
            self.popular_pagamentos()
            self.popular_logs_auditoria()
            self.popular_historico_apolice()

            logger.info("População do MySQL concluída com sucesso!")

            # Gerar relatório
            self.gerar_relatorio()

        except Exception as e:
            logger.error(f"Erro durante a população: {e}")
            raise

    def gerar_relatorio(self):
        """Gerar relatório da população"""
        logger.info("=== RELATÓRIO DE POPULAÇÃO MYSQL ===")
        logger.info(f"Clientes inseridos: {len(self.ids_gerados['clientes'])}")
        logger.info(f"Seguros inseridos: {len(self.ids_gerados['seguros'])}")
        logger.info(f"Usuários inseridos: {len(self.ids_gerados['usuarios'])}")
        logger.info(f"Apólices inseridas: {len(self.ids_gerados['apolices'])}")
        logger.info(f"Beneficiários inseridos: {len(self.ids_gerados['beneficiarios'])}")
        logger.info(f"Sinistros inseridos: {len(self.ids_gerados['sinistros'])}")
        logger.info(f"Pagamentos inseridos: {len(self.ids_gerados['pagamentos'])}")
        logger.info(f"Logs de auditoria inseridos: {self.quantidades['logs_auditoria']}")
        logger.info(f"Histórico de apólices inserido: {self.quantidades['historico_apolice']}")

        # Salvar IDs gerados para uso no MongoDB

        with open("ids_gerados_sql.json", "w") as f:
            json.dump(self.ids_gerados, f, indent=2, default=str)
        logger.info("IDs gerados salvos em 'ids_gerados_sql.json'")

    def fechar_conexao(self):
        """Fechar conexão MySQL"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Conexão MySQL fechada")


def main():
    """Função principal"""
    logger.info("=" * 70)
    logger.info("POPULAR MYSQL COM DADOS FICTÍCIOS")
    logger.info("Sistema de Gerenciamento de Apólices de Seguro - Sprint 3")
    logger.info("=" * 70)

    try:
        # Criar instância e popular
        popular = PopularMySQL()
        popular.popular_todas_tabelas()

        logger.info("=" * 70)
        logger.info("POPULAÇÃO CONCLUÍDA COM SUCESSO!")
        logger.info("=" * 70)

    except Exception as e:
        logger.error(f"Erro na execução: {e}")
        sys.exit(1)

    finally:
        # Fechar conexão
        if "popular" in locals():
            popular.fechar_conexao()


if __name__ == "__main__":
    main()
