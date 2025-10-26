#!/usr/bin/env python3
"""
SISTEMA HIBRIDO DE SEGUROS - SPRINT 4
Consultas Agregadas MongoDB
"""

from datetime import datetime, timedelta

import pymongo


class ConsultasAgregadas:
    """Classe para consultas agregadas no MongoDB"""

    def __init__(self):
        """Inicializar conexão MongoDB"""
        try:
            self.client = pymongo.MongoClient("localhost", 27017)
            self.db = self.client["somposeguros_mongo"]
            print("Conexao MongoDB estabelecida")
        except Exception as e:
            print(f"Erro na conexao MongoDB: {e}")

    def contar_sinistros_por_tipo_seguro(self):
        """Contar sinistros com anexos por tipo de seguro"""
        print("\n=== SINISTROS COM ANEXOS POR TIPO DE SEGURO ===")

        pipeline = [
            {
                "$group": {
                    "_id": "$tipo_anexo",
                    "total_sinistros": {"$sum": 1},
                    "tamanho_total": {"$sum": "$tamanho_bytes"},
                    "status_distribuicao": {"$push": "$status"},
                }
            },
            {"$sort": {"total_sinistros": -1}},
        ]

        resultado = list(self.db.sinistros_docs.aggregate(pipeline))

        print("Distribuicao de sinistros por tipo de anexo:")
        for item in resultado:
            print(f"- {item['_id']}: {item['total_sinistros']} sinistros ({item['tamanho_total']} bytes)")

    def estatisticas_acesso_usuarios(self):
        """Gerar estatísticas de acessos por usuário"""
        print("\n=== ESTATISTICAS DE ACESSO POR USUARIO ===")

        pipeline = [
            {
                "$group": {
                    "_id": "$usuario_id",
                    "total_eventos": {"$sum": 1},
                    "tipos_evento": {"$addToSet": "$tipo_evento"},
                    "ultimo_acesso": {"$max": "$data_evento"},
                    "primeiro_acesso": {"$min": "$data_evento"},
                }
            },
            {"$sort": {"total_eventos": -1}},
        ]

        resultado = list(self.db.logs_completos.aggregate(pipeline))

        print("Estatisticas de acesso por usuario:")
        for item in resultado:
            print(f"- Usuario {item['_id']}: {item['total_eventos']} eventos")
            print(f"  Tipos: {', '.join(item['tipos_evento'])}")
            print(f"  Periodo: {item['primeiro_acesso']} a {item['ultimo_acesso']}")

    def identificar_clientes_ativos(self):
        """Identificar clientes com maior volume de interações"""
        print("\n=== CLIENTES COM MAIOR VOLUME DE INTERACOES ===")

        pipeline = [
            {
                "$group": {
                    "_id": "$cliente_id",
                    "total_documentos": {"$sum": 1},
                    "tipos_documento": {"$addToSet": "$tipo_documento"},
                    "total_interacoes": {"$sum": {"$size": "$historico_interacoes"}},
                    "ultima_atividade": {"$max": "$data_upload"},
                    "status_distribuicao": {"$push": "$status"},
                }
            },
            {"$match": {"total_interacoes": {"$gt": 0}}},
            {"$sort": {"total_interacoes": -1}},
        ]

        resultado = list(self.db.clientes_docs.aggregate(pipeline))

        print("Clientes com maior volume de interacoes:")
        for item in resultado:
            print(
                f"- Cliente {item['_id']}: {item['total_documentos']} documentos, {item['total_interacoes']} interacoes"
            )
            print(f"  Tipos: {', '.join(item['tipos_documento'])}")
            print(f"  Ultima atividade: {item['ultima_atividade']}")

    def relatorio_performance_sistema(self):
        """Relatório de performance do sistema"""
        print("\n=== RELATORIO DE PERFORMANCE DO SISTEMA ===")

        # Estatísticas gerais
        total_logs = self.db.logs_completos.count_documents({})
        total_clientes_docs = self.db.clientes_docs.count_documents({})
        total_sinistros_docs = self.db.sinistros_docs.count_documents({})

        print(f"Total de logs: {total_logs}")
        print(f"Total de documentos de clientes: {total_clientes_docs}")
        print(f"Total de documentos de sinistros: {total_sinistros_docs}")

        # Eventos por tipo
        pipeline_eventos = [{"$group": {"_id": "$tipo_evento", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]

        eventos = list(self.db.logs_completos.aggregate(pipeline_eventos))
        print("\nEventos por tipo:")
        for evento in eventos:
            print(f"- {evento['_id']}: {evento['total']}")

    def analise_tendencia_temporal(self):
        """Análise de tendência temporal dos dados"""
        print("\n=== ANALISE DE TENDENCIA TEMPORAL ===")

        # Logs por dia (últimos 30 dias)
        pipeline_temporal = [
            {"$match": {"data_evento": {"$gte": datetime.now() - timedelta(days=30)}}},
            {
                "$group": {
                    "_id": {
                        "ano": {"$year": "$data_evento"},
                        "mes": {"$month": "$data_evento"},
                        "dia": {"$dayOfMonth": "$data_evento"},
                    },
                    "total_eventos": {"$sum": 1},
                }
            },
            {"$sort": {"_id": 1}},
        ]

        resultado = list(self.db.logs_completos.aggregate(pipeline_temporal))

        print("Eventos por dia (ultimos 30 dias):")
        for item in resultado[:10]:  # Mostrar apenas os 10 primeiros
            data = f"{item['_id']['dia']:02d}/{item['_id']['mes']:02d}/{item['_id']['ano']}"
            print(f"- {data}: {item['total_eventos']} eventos")

    def fechar_conexao(self):
        """Fechar conexão MongoDB"""
        if self.client:
            self.client.close()
            print("Conexao MongoDB fechada")


def main():
    """Função principal"""
    print("=" * 70)
    print("CONSULTAS AGREGADAS - MONGODB")
    print("Sistema Hibrido de Seguros")
    print("=" * 70)

    try:
        # Inicializar consultas agregadas
        agregadas = ConsultasAgregadas()

        # Executar consultas agregadas
        print("\n1. CONTANDO SINISTROS POR TIPO...")
        agregadas.contar_sinistros_por_tipo_seguro()

        print("\n2. ESTATISTICAS DE ACESSO...")
        agregadas.estatisticas_acesso_usuarios()

        print("\n3. IDENTIFICANDO CLIENTES ATIVOS...")
        agregadas.identificar_clientes_ativos()

        print("\n4. RELATORIO DE PERFORMANCE...")
        agregadas.relatorio_performance_sistema()

        print("\n5. ANALISE TEMPORAL...")
        agregadas.analise_tendencia_temporal()

        print("\n" + "=" * 70)
        print("CONSULTAS AGREGADAS CONCLUIDAS COM SUCESSO!")
        print("=" * 70)

    except Exception as e:
        print(f"\nERRO: {e}")

    finally:
        if "agregadas" in locals():
            agregadas.fechar_conexao()


if __name__ == "__main__":
    main()
