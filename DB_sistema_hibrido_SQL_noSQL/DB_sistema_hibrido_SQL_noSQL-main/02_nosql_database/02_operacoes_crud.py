#!/usr/bin/env python3
"""
SISTEMA HIBRIDO DE SEGUROS - SPRINT 4
Operações CRUD MongoDB
"""

from datetime import datetime, timedelta

import pymongo


class OperacoesCRUD:
    """Classe para operações CRUD no MongoDB"""

    def __init__(self):
        """Inicializar conexão MongoDB"""
        try:
            self.client = pymongo.MongoClient("localhost", 27017)
            self.db = self.client["somposeguros_mongo"]
            print("Conexao MongoDB estabelecida")
        except Exception as e:
            print(f"Erro na conexao MongoDB: {e}")

    def listar_logs_usuario(self, usuario_id, dias=30):
        """Listar logs de um usuário específico em um período"""
        print(f"\n=== LOGS DO USUARIO {usuario_id} (ultimos {dias} dias) ===")

        data_inicio = datetime.now() - timedelta(days=dias)

        logs = list(
            self.db.logs_completos.find({"usuario_id": usuario_id, "data_evento": {"$gte": data_inicio}}).sort(
                "data_evento", -1
            )
        )

        print(f"Total de logs encontrados: {len(logs)}")
        for log in logs[:5]:  # Mostrar apenas os 5 primeiros
            print(f"- {log['data_evento']}: {log['tipo_evento']} - {log['descricao']}")

    def buscar_clientes_por_preferencia(self, preferencia):
        """Buscar clientes por preferência de contato"""
        print(f"\n=== CLIENTES COM PREFERENCIA: {preferencia} ===")

        # Buscar em metadados ou campos específicos
        clientes = list(
            self.db.clientes_docs.find(
                {
                    "$or": [
                        {"metadados.observacoes": {"$regex": preferencia, "$options": "i"}},
                        {"tipo_documento": {"$regex": preferencia, "$options": "i"}},
                    ]
                }
            )
        )

        print(f"Total de clientes encontrados: {len(clientes)}")
        for cliente in clientes[:3]:
            print(f"- Cliente {cliente['cliente_id']}: {cliente['tipo_documento']}")

    def consultar_sinistros_com_anexos(self, palavra_chave=None):
        """Consultar sinistros que possuem anexos ou palavras-chave"""
        print("\n=== SINISTROS COM ANEXOS ===")

        filtro = {"tipo_anexo": {"$exists": True}}
        if palavra_chave:
            filtro["$or"] = [
                {"metadados.formato": {"$regex": palavra_chave, "$options": "i"}},
                {"tags": {"$regex": palavra_chave, "$options": "i"}},
            ]

        sinistros = list(self.db.sinistros_docs.find(filtro))

        print(f"Total de sinistros com anexos: {len(sinistros)}")
        for sinistro in sinistros[:3]:
            print(f"- Sinistro {sinistro['sinistro_id']}: {sinistro['tipo_anexo']} - {sinistro['nome_arquivo']}")

    def inserir_novo_log(self, usuario_id, tipo_evento, descricao):
        """Inserir novo log no sistema"""
        print("\n=== INSERINDO NOVO LOG ===")

        novo_log = {
            "usuario_id": usuario_id,
            "data_evento": datetime.now(),
            "tipo_evento": tipo_evento,
            "descricao": descricao,
            "ip_origem": "192.168.1.100",
            "user_agent": "Sistema/1.0",
            "detalhes": {"modulo": "SISTEMA", "acao": "CREATE", "resultado": "SUCCESS"},
            "timestamp": datetime.now().isoformat(),
        }

        resultado = self.db.logs_completos.insert_one(novo_log)
        print(f"Log inserido com ID: {resultado.inserted_id}")

    def atualizar_documento_cliente(self, cliente_id, novos_dados):
        """Atualizar documento de cliente"""
        print(f"\n=== ATUALIZANDO DOCUMENTO CLIENTE {cliente_id} ===")

        resultado = self.db.clientes_docs.update_one({"cliente_id": cliente_id}, {"$set": novos_dados})

        if resultado.modified_count > 0:
            print("Documento atualizado com sucesso")
        else:
            print("Nenhum documento foi atualizado")

    def deletar_documento_sinistro(self, sinistro_id):
        """Deletar documento de sinistro"""
        print(f"\n=== DELETANDO DOCUMENTO SINISTRO {sinistro_id} ===")

        resultado = self.db.sinistros_docs.delete_one({"sinistro_id": sinistro_id})

        if resultado.deleted_count > 0:
            print("Documento deletado com sucesso")
        else:
            print("Nenhum documento foi deletado")

    def consultar_por_campo_inexistente(self):
        """Simular consulta com campo inexistente"""
        print("\n=== CONSULTA COM CAMPO INEXISTENTE ===")

        # Tentar buscar por um campo que não existe
        resultado = list(self.db.logs_completos.find({"campo_inexistente": "valor"}))
        print(f"Resultado da consulta com campo inexistente: {len(resultado)} documentos")
        print("MongoDB retorna lista vazia sem erro - comportamento flexível")

    def fechar_conexao(self):
        """Fechar conexão MongoDB"""
        if self.client:
            self.client.close()
            print("Conexao MongoDB fechada")


def main():
    """Função principal"""
    print("=" * 70)
    print("OPERACOES CRUD - MONGODB")
    print("Sistema Hibrido de Seguros")
    print("=" * 70)

    try:
        # Inicializar operações CRUD
        crud = OperacoesCRUD()

        # Executar operações de exemplo
        print("\n1. LISTANDO LOGS DE USUARIO...")
        crud.listar_logs_usuario(1, 30)

        print("\n2. BUSCANDO CLIENTES POR PREFERENCIA...")
        crud.buscar_clientes_por_preferencia("PDF")

        print("\n3. CONSULTANDO SINISTROS COM ANEXOS...")
        crud.consultar_sinistros_com_anexos("JPG")

        print("\n4. INSERINDO NOVO LOG...")
        crud.inserir_novo_log(8, "TESTE", "Teste de inserção via CRUD")

        print("\n5. ATUALIZANDO DOCUMENTO CLIENTE...")
        crud.atualizar_documento_cliente(1, {"status": "ATUALIZADO"})

        print("\n6. CONSULTA COM CAMPO INEXISTENTE...")
        crud.consultar_por_campo_inexistente()

        print("\n" + "=" * 70)
        print("OPERACOES CRUD CONCLUIDAS COM SUCESSO!")
        print("=" * 70)

    except Exception as e:
        print(f"\nERRO: {e}")

    finally:
        if "crud" in locals():
            crud.fechar_conexao()


if __name__ == "__main__":
    main()
