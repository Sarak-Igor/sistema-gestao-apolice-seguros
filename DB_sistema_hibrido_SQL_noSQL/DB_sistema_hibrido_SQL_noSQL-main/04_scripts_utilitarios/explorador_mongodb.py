#!/usr/bin/env python3
"""
Explorador Interativo do MongoDB
Equivalente ao SQL Workbench para MongoDB
"""

import json

import pymongo


class ExploradorMongoDB:
    """Explorador interativo do MongoDB"""

    def __init__(self):
        """Conectar ao MongoDB"""
        try:
            self.client = pymongo.MongoClient("localhost", 27017)
            self.db = self.client["somposeguros_mongo"]
            print("Conectado ao MongoDB!")
        except Exception as e:
            print(f"Erro na conexao: {e}")

    def listar_colecoes(self):
        """Listar todas as coleções"""
        print("\nCOLECOES DISPONIVEIS:")
        colecoes = self.db.list_collection_names()
        for i, colecao in enumerate(colecoes, 1):
            count = self.db[colecao].count_documents({})
            print(f"{i}. {colecao} ({count} documentos)")
        return colecoes

    def explorar_colecao(self, nome_colecao):
        """Explorar uma coleção específica"""
        print(f"\nEXPLORANDO: {nome_colecao}")
        print("=" * 50)

        # Estatísticas
        total = self.db[nome_colecao].count_documents({})
        print(f"Total de documentos: {total}")

        # Mostrar estrutura do primeiro documento
        primeiro = self.db[nome_colecao].find_one()
        if primeiro:
            print("\nESTRUTURA DO DOCUMENTO:")
            for campo, valor in primeiro.items():
                if campo != "_id":
                    tipo = type(valor).__name__
                    valor_preview = valor[:50] + "..." if isinstance(valor, str) and len(valor) > 50 else valor
                    print(f"  {campo}: {valor_preview} ({tipo})")

        # Mostrar alguns documentos
        print("\nPRIMEIROS 3 DOCUMENTOS:")
        docs = list(self.db[nome_colecao].find().limit(3))
        for i, doc in enumerate(docs, 1):
            print(f"\n--- Documento {i} ---")
            for campo, valor in doc.items():
                if campo != "_id" and campo != "conteudo_base64":
                    valor_preview = valor[:100] + "..." if isinstance(valor, str) and len(valor) > 100 else valor
                    print(f"  {campo}: {valor_preview}")

    def buscar_documentos(self, colecao, filtro=None):
        """Buscar documentos com filtro"""
        print(f"\nBUSCANDO EM: {colecao}")
        if filtro:
            print(f"Filtro: {filtro}")

        try:
            docs = list(self.db[colecao].find(filtro)) if filtro else list(self.db[colecao].find())

            print(f"Encontrados: {len(docs)} documentos")
            for i, doc in enumerate(docs[:5], 1):  # Mostrar apenas os 5 primeiros
                print(f"\n--- Resultado {i} ---")
                for campo, valor in doc.items():
                    if campo != "_id" and campo != "conteudo_base64":
                        valor_preview = valor[:50] + "..." if isinstance(valor, str) and len(valor) > 50 else valor
                        print(f"  {campo}: {valor_preview}")
        except Exception as e:
            print(f"Erro na busca: {e}")

    def executar_agregacao(self, colecao, pipeline):
        """Executar pipeline de agregação"""
        print(f"\nAGREGACAO EM: {colecao}")
        print(f"Pipeline: {pipeline}")

        try:
            resultado = list(self.db[colecao].aggregate(pipeline))
            print(f"Resultados: {len(resultado)}")
            for i, item in enumerate(resultado[:5], 1):
                print(f"\n--- Resultado {i} ---")
                for campo, valor in item.items():
                    print(f"  {campo}: {valor}")
        except Exception as e:
            print(f"Erro na agregacao: {e}")

    def fechar(self):
        """Fechar conexão"""
        if self.client:
            self.client.close()
            print("Conexao fechada")


def main():
    """Menu interativo"""
    explorador = ExploradorMongoDB()

    while True:
        print("\n" + "=" * 60)
        print("EXPLORADOR MONGODB - SISTEMA HIBRIDO DE SEGUROS")
        print("=" * 60)
        print("1. Listar coleções")
        print("2. Explorar coleção")
        print("3. Buscar documentos")
        print("4. Executar agregação")
        print("5. Sair")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            explorador.listar_colecoes()

        elif opcao == "2":
            colecoes = explorador.listar_colecoes()
            if colecoes:
                try:
                    idx = int(input("Digite o número da coleção: ")) - 1
                    if 0 <= idx < len(colecoes):
                        explorador.explorar_colecao(colecoes[idx])
                    else:
                        print("Numero invalido!")
                except ValueError:
                    print("Digite um numero valido!")

        elif opcao == "3":
            colecoes = explorador.listar_colecoes()
            if colecoes:
                try:
                    idx = int(input("Digite o número da coleção: ")) - 1
                    if 0 <= idx < len(colecoes):
                        filtro_input = input("Digite o filtro (JSON) ou Enter para todos: ").strip()
                        filtro = json.loads(filtro_input) if filtro_input else None
                        explorador.buscar_documentos(colecoes[idx], filtro)
                    else:
                        print("Numero invalido!")
                except (ValueError, json.JSONDecodeError) as e:
                    print(f"Erro: {e}")

        elif opcao == "4":
            colecoes = explorador.listar_colecoes()
            if colecoes:
                try:
                    idx = int(input("Digite o número da coleção: ")) - 1
                    if 0 <= idx < len(colecoes):
                        print("Exemplo de pipeline: [{'$group': {'_id': '$tipo_evento', 'total': {'$sum': 1}}}]")
                        pipeline_input = input("Digite o pipeline (JSON): ").strip()
                        pipeline = json.loads(pipeline_input) if pipeline_input else []
                        explorador.executar_agregacao(colecoes[idx], pipeline)
                    else:
                        print("Numero invalido!")
                except (ValueError, json.JSONDecodeError) as e:
                    print(f"Erro: {e}")

        elif opcao == "5":
            break

        else:
            print("Opcao invalida!")

    explorador.fechar()


if __name__ == "__main__":
    main()
