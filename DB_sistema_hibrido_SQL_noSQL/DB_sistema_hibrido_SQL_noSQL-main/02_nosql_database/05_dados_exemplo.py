#!/usr/bin/env python3
"""
Dados de Exemplo - MongoDB
Sistema de Seguros - Sprint 4
Integrantes Big 5

Este script gera:
- Dados fictícios realistas
- Arquivos JSON para backup
- Dados base64 para anexos
"""

import base64
import json
import os
import random
import sys
from datetime import datetime, timedelta

import pymongo

# Adicionar pasta de configuração ao path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "05_configuracao"))

try:
    from config_mongodb import COLLECTIONS, MONGODB_CONFIG
except ImportError:
    print("ERRO: Arquivos de configuracao nao encontrados!")
    sys.exit(1)


class GeradorDadosExemplo:
    """Classe para gerar dados de exemplo realistas"""

    def __init__(self):
        """Inicializar conexão MongoDB"""
        try:
            self.mongo_client = pymongo.MongoClient(f"mongodb://{MONGODB_CONFIG['host']}:{MONGODB_CONFIG['port']}/")
            self.db = self.mongo_client[MONGODB_CONFIG["database"]]
            print("✅ Conexão MongoDB estabelecida")
        except Exception as e:
            print(f"❌ Erro na conexão MongoDB: {e}")
            raise

    def gerar_dados_base64(self):
        """Gerar dados base64 para anexos"""
        print("\n📎 GERANDO DADOS BASE64 PARA ANEXOS")

        # Dados base64 fictícios para documentos
        documentos_base64 = {
            "rg_exemplo": base64.b64encode(b"Documento RG ficticio para teste do sistema").decode("utf-8"),
            "cnh_exemplo": base64.b64encode(b"CNH ficticia para teste do sistema").decode("utf-8"),
            "comprovante_exemplo": base64.b64encode(b"Comprovante de residencia ficticio").decode("utf-8"),
            "foto_danos": base64.b64encode(b"Foto ficticia de danos para teste").decode("utf-8"),
            "boletim_ocorrencia": base64.b64encode(b"Boletim de ocorrencia ficticio").decode("utf-8"),
            "laudo_pericia": base64.b64encode(b"Laudo de pericia ficticio").decode("utf-8"),
        }

        # Salvar dados base64 em arquivo
        dados_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "base64")
        os.makedirs(dados_path, exist_ok=True)

        with open(os.path.join(dados_path, "documentos_base64.json"), "w", encoding="utf-8") as f:
            json.dump(documentos_base64, f, indent=2, ensure_ascii=False)

        print(f"✅ Dados base64 salvos em: {dados_path}/documentos_base64.json")
        return documentos_base64

    def gerar_dados_json_export(self):
        """Gerar arquivos JSON para exportação"""
        print("\n📄 GERANDO ARQUIVOS JSON PARA EXPORTAÇÃO")

        try:
            # Exportar logs
            logs_collection = self.db[COLLECTIONS["logs_completos"]]
            logs_data = list(logs_collection.find({}, {"_id": 0}))

            # Converter datetime para string
            for log in logs_data:
                if "timestamp" in log:
                    log["timestamp"] = log["timestamp"].isoformat()

            dados_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "json")
            os.makedirs(dados_path, exist_ok=True)

            with open(os.path.join(dados_path, "logs_export.json"), "w", encoding="utf-8") as f:
                json.dump(logs_data, f, indent=2, ensure_ascii=False)

            print(f"✅ {len(logs_data)} logs exportados para JSON")

            # Exportar clientes
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            clientes_data = list(clientes_collection.find({}, {"_id": 0}))

            # Converter datetime para string
            for cliente in clientes_data:
                if "historico_interacoes" in cliente:
                    for interacao in cliente["historico_interacoes"]:
                        if "data" in interacao:
                            interacao["data"] = interacao["data"].isoformat()

            with open(os.path.join(dados_path, "clientes_export.json"), "w", encoding="utf-8") as f:
                json.dump(clientes_data, f, indent=2, ensure_ascii=False)

            print(f"✅ {len(clientes_data)} clientes exportados para JSON")

            # Exportar sinistros
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]
            sinistros_data = list(sinistros_collection.find({}, {"_id": 0}))

            # Converter datetime para string
            for sinistro in sinistros_data:
                if "relatorio_pericial" in sinistro and "data_vistoria" in sinistro["relatorio_pericial"]:
                    sinistro["relatorio_pericial"]["data_vistoria"] = sinistro["relatorio_pericial"][
                        "data_vistoria"
                    ].isoformat()

                if "processamento" in sinistro and "etapas" in sinistro["processamento"]:
                    for etapa in sinistro["processamento"]["etapas"]:
                        if "data" in etapa:
                            etapa["data"] = etapa["data"].isoformat()

            with open(os.path.join(dados_path, "sinistros_export.json"), "w", encoding="utf-8") as f:
                json.dump(sinistros_data, f, indent=2, ensure_ascii=False)

            print(f"✅ {len(sinistros_data)} sinistros exportados para JSON")

            return True

        except Exception as e:
            print(f"❌ Erro na exportação JSON: {e}")
            return False

    def gerar_relatorio_estatisticas(self):
        """Gerar relatório de estatísticas"""
        print("\n📊 GERANDO RELATÓRIO DE ESTATÍSTICAS")

        try:
            # Estatísticas gerais
            logs_collection = self.db[COLLECTIONS["logs_completos"]]
            clientes_collection = self.db[COLLECTIONS["clientes_docs"]]
            sinistros_collection = self.db[COLLECTIONS["sinistros_docs"]]

            total_logs = logs_collection.count_documents({})
            total_clientes = clientes_collection.count_documents({})
            total_sinistros = sinistros_collection.count_documents({})

            # Estatísticas de logs
            logs_por_operacao = list(
                logs_collection.aggregate(
                    [{"$group": {"_id": "$operacao", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
                )
            )

            # Estatísticas de clientes
            clientes_por_canal = list(
                clientes_collection.aggregate(
                    [
                        {"$group": {"_id": "$preferencias_contato.canal_preferido", "total": {"$sum": 1}}},
                        {"$sort": {"total": -1}},
                    ]
                )
            )

            # Estatísticas de sinistros
            sinistros_por_status = list(
                sinistros_collection.aggregate(
                    [{"$group": {"_id": "$processamento.status", "total": {"$sum": 1}}}, {"$sort": {"total": -1}}]
                )
            )

            # Criar relatório
            relatorio = {
                "data_geracao": datetime.now().isoformat(),
                "estatisticas_gerais": {
                    "total_logs": total_logs,
                    "total_clientes": total_clientes,
                    "total_sinistros": total_sinistros,
                },
                "logs_por_operacao": logs_por_operacao,
                "clientes_por_canal": clientes_por_canal,
                "sinistros_por_status": sinistros_por_status,
            }

            # Salvar relatório
            dados_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "json")
            os.makedirs(dados_path, exist_ok=True)

            with open(os.path.join(dados_path, "relatorio_estatisticas.json"), "w", encoding="utf-8") as f:
                json.dump(relatorio, f, indent=2, ensure_ascii=False)

            print("✅ Relatório de estatísticas salvo")
            print(f"   • Total logs: {total_logs}")
            print(f"   • Total clientes: {total_clientes}")
            print(f"   • Total sinistros: {total_sinistros}")

            return True

        except Exception as e:
            print(f"❌ Erro na geração do relatório: {e}")
            return False

    def gerar_dados_csv_integracao(self):
        """Gerar dados CSV para integração"""
        print("\n📊 GERANDO DADOS CSV PARA INTEGRAÇÃO")

        try:
            import csv

            # Dados de integração SQL + NoSQL
            dados_integracao = [
                {
                    "tabela_sql": "cliente",
                    "colecao_mongodb": "clientes_docs",
                    "relacionamento": "id_cliente",
                    "dados_sql": "dados_cadastrais",
                    "dados_mongodb": "preferencias_comportamentais",
                },
                {
                    "tabela_sql": "sinistro",
                    "colecao_mongodb": "sinistros_docs",
                    "relacionamento": "id_sinistro",
                    "dados_sql": "dados_basicos",
                    "dados_mongodb": "anexos_relatorios",
                },
                {
                    "tabela_sql": "log_auditoria",
                    "colecao_mongodb": "logs_completos",
                    "relacionamento": "id_usuario",
                    "dados_sql": "logs_basicos",
                    "dados_mongodb": "detalhes_contexto",
                },
            ]

            # Salvar CSV
            dados_path = os.path.join(os.path.dirname(__file__), "..", "07_dados_exemplo", "csv")
            os.makedirs(dados_path, exist_ok=True)

            with open(os.path.join(dados_path, "metadados_integracao.csv"), "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=dados_integracao[0].keys())
                writer.writeheader()
                writer.writerows(dados_integracao)

            print("✅ Dados de integração salvos em CSV")

            return True

        except Exception as e:
            print(f"❌ Erro na geração CSV: {e}")
            return False

    def gerar_dados_para_teste_performance(self):
        """Gerar dados adicionais para testes de performance"""
        print("\n⚡ GERANDO DADOS PARA TESTES DE PERFORMANCE")

        try:
            # Gerar logs adicionais para teste de performance
            logs_collection = self.db[COLLECTIONS["logs_completos"]]

            logs_performance = []
            for i in range(100):  # 100 logs adicionais
                log = {
                    "id_usuario": random.randint(1, 10),
                    "operacao": random.choice(["SELECT", "INSERT", "UPDATE", "DELETE"]),
                    "tabela_afetada": random.choice(["cliente", "apolice", "sinistro", "pagamento"]),
                    "timestamp": datetime.now() - timedelta(hours=random.randint(1, 168)),
                    "detalhes": {
                        "ip_origem": f"192.168.1.{random.randint(100, 200)}",
                        "user_agent": "Performance Test/1.0",
                        "sessao_id": f"perf_{i:03d}",
                        "tempo_execucao_ms": random.randint(50, 500),
                    },
                    "contexto": {
                        "modulo": random.choice(["cadastro", "financeiro", "sinistros"]),
                        "funcionalidade": f"teste_performance_{i}",
                        "nivel_criticidade": "INFO",
                    },
                }
                logs_performance.append(log)

            # Inserir logs de performance
            resultado = logs_collection.insert_many(logs_performance)
            print(f"✅ {len(resultado.inserted_ids)} logs de performance inseridos")

            return True

        except Exception as e:
            print(f"❌ Erro na geração de dados de performance: {e}")
            return False

    def fechar_conexao(self):
        """Fechar conexão MongoDB"""
        if self.mongo_client:
            self.mongo_client.close()
            print("✅ Conexão MongoDB fechada")


def main():
    """Função principal para gerar dados de exemplo"""
    print("=" * 70)
    print("GERADOR DE DADOS DE EXEMPLO - MONGODB")
    print("Sistema de Seguros - Sprint 4")
    print("=" * 70)

    try:
        # Inicializar gerador
        gerador = GeradorDadosExemplo()

        # Gerar todos os tipos de dados
        print("\n" + "=" * 50)
        print("📋 GERANDO DADOS DE EXEMPLO")
        print("=" * 50)

        # 1. Gerar dados base64
        gerador.gerar_dados_base64()

        # 2. Gerar arquivos JSON
        gerador.gerar_dados_json_export()

        # 3. Gerar relatório de estatísticas
        gerador.gerar_relatorio_estatisticas()

        # 4. Gerar dados CSV
        gerador.gerar_dados_csv_integracao()

        # 5. Gerar dados para performance
        gerador.gerar_dados_para_teste_performance()

        print("\n🎉 TODOS OS DADOS DE EXEMPLO GERADOS COM SUCESSO!")
        print("📁 Arquivos salvos em:")
        print("   • 07_dados_exemplo/json/")
        print("   • 07_dados_exemplo/csv/")
        print("   • 07_dados_exemplo/base64/")

    except Exception as e:
        print(f"\n❌ ERRO: {e}")

    finally:
        # Fechar conexão
        if "gerador" in locals():
            gerador.fechar_conexao()


if __name__ == "__main__":
    main()
