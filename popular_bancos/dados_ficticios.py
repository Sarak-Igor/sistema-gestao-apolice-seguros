#!/usr/bin/env python3
"""
Geradores de Dados Fictícios Realistas
Sistema de Gerenciamento de Apólices de Seguro - Sprint 3
"""

import base64
import random
import re
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Dict, List

# Importar configurações
from .config_popular import (
    FAIXAS_VALOR_SEGURADO,
    GRAUS_PARENTESCO,
    IDADE_MAXIMA,
    IDADE_MINIMA,
    PERCENTUAL_PREMIO,
    PERFIS_USUARIO,
    RANDOM_SEED,
    TIPOS_SEGURO,
)

# Configurar seed para reprodutibilidade
random.seed(RANDOM_SEED)


class GeradorDadosFicticios:
    """Classe para gerar dados fictícios realistas"""

    def __init__(self):
        """Inicializar gerador com dados brasileiros"""
        self._inicializar_dados_brasileiros()

    def _inicializar_dados_brasileiros(self):
        """Inicializar listas de dados brasileiros"""
        # Nomes brasileiros comuns
        self.nomes_masculinos = [
            "João",
            "José",
            "Antônio",
            "Francisco",
            "Carlos",
            "Paulo",
            "Pedro",
            "Lucas",
            "Luis",
            "Marcos",
            "Luiz",
            "Gabriel",
            "Rafael",
            "Daniel",
            "Marcelo",
            "Bruno",
            "Eduardo",
            "Felipe",
            "Ruan",
            "Diego",
            "Rodrigo",
            "Manuel",
            "Nicolas",
            "Kaue",
            "João Pedro",
            "Thiago",
            "Samuel",
            "Enzo",
            "Pietro",
            "Anthony",
            "Isaac",
            "Benício",
            "Davi",
            "Arthur",
            "Miguel",
            "Bernardo",
            "Heitor",
            "Gael",
            "Theo",
            "Murilo",
            "Lucca",
        ]

        self.nomes_femininos = [
            "Maria",
            "Ana",
            "Francisca",
            "Antônia",
            "Adriana",
            "Juliana",
            "Márcia",
            "Fernanda",
            "Patrícia",
            "Aline",
            "Sandra",
            "Camila",
            "Amanda",
            "Bianca",
            "Jéssica",
            "Letícia",
            "Júlia",
            "Luciana",
            "Vanessa",
            "Mariana",
            "Gabriela",
            "Carolina",
            "Natália",
            "Beatriz",
            "Larissa",
            "Bruna",
            "Débora",
            "Carla",
            "Lorena",
            "Isabela",
            "Valentina",
            "Sophia",
            "Helena",
            "Alice",
            "Laura",
            "Manuela",
            "Júlia",
            "Luiza",
            "Valentina",
            "Giovanna",
            "Maria Eduarda",
        ]

        self.sobrenomes = [
            "Silva",
            "Santos",
            "Oliveira",
            "Souza",
            "Rodrigues",
            "Ferreira",
            "Alves",
            "Pereira",
            "Lima",
            "Gomes",
            "Costa",
            "Ribeiro",
            "Martins",
            "Carvalho",
            "Almeida",
            "Lopes",
            "Soares",
            "Fernandes",
            "Vieira",
            "Barbosa",
            "Rocha",
            "Dias",
            "Monteiro",
            "Cardoso",
            "Reis",
            "Araújo",
            "Cunha",
            "Moreira",
            "Melo",
            "Mendes",
            "Nunes",
            "Farias",
            "Machado",
            "Teixeira",
            "Freitas",
            "Nascimento",
            "Moura",
            "Ramos",
            "Cavalcanti",
            "Coelho",
            "Moraes",
        ]

        # Cidades brasileiras com estados
        self.cidades_estados = [
            ("São Paulo", "SP"),
            ("Rio de Janeiro", "RJ"),
            ("Belo Horizonte", "MG"),
            ("Salvador", "BA"),
            ("Fortaleza", "CE"),
            ("Brasília", "DF"),
            ("Curitiba", "PR"),
            ("Recife", "PE"),
            ("Porto Alegre", "RS"),
            ("Goiânia", "GO"),
            ("Belém", "PA"),
            ("Guarulhos", "SP"),
            ("Campinas", "SP"),
            ("São Luís", "MA"),
            ("São Gonçalo", "RJ"),
            ("Maceió", "AL"),
            ("Duque de Caxias", "RJ"),
            ("Natal", "RN"),
            ("Teresina", "PI"),
            ("Campo Grande", "MS"),
            ("Nova Iguaçu", "RJ"),
            ("São Bernardo do Campo", "SP"),
            ("João Pessoa", "PB"),
            ("Santo André", "SP"),
            ("Osasco", "SP"),
            ("Jaboatão dos Guararapes", "PE"),
            ("São José dos Campos", "SP"),
            ("Ribeirão Preto", "SP"),
            ("Uberlândia", "MG"),
            ("Sorocaba", "SP"),
            ("Contagem", "MG"),
            ("Aracaju", "SE"),
            ("Feira de Santana", "BA"),
            ("Cuiabá", "MT"),
            ("Joinville", "SC"),
            ("Aparecida de Goiânia", "GO"),
            ("Londrina", "PR"),
            ("Ananindeua", "PA"),
            ("Serra", "ES"),
            ("Niterói", "RJ"),
            ("Caxias do Sul", "RS"),
            ("Campos dos Goytacazes", "RJ"),
        ]

        # Tipos de logradouro
        self.tipos_logradouro = [
            "Rua",
            "Avenida",
            "Alameda",
            "Travessa",
            "Praça",
            "Largo",
            "Viela",
            "Estrada",
            "Rodovia",
            "Via",
            "Passagem",
            "Beco",
            "Chácara",
            "Sítio",
        ]

        # Nomes de ruas comuns
        self.nomes_ruas = [
            "das Flores",
            "da Paz",
            "do Comércio",
            "da Liberdade",
            "das Palmeiras",
            "do Sol",
            "da Esperança",
            "das Rosas",
            "do Progresso",
            "da Vitória",
            "das Acácias",
            "do Amor",
            "da Fé",
            "das Margaridas",
            "do Trabalho",
            "da União",
            "das Oliveiras",
            "do Triunfo",
            "da Alegria",
            "das Hortênsias",
            "do Sucesso",
            "da Harmonia",
            "das Orquídeas",
            "do Futuro",
            "da Glória",
        ]

        # Bairros comuns
        self.bairros = [
            "Centro",
            "Vila Nova",
            "Jardim das Flores",
            "Bela Vista",
            "Copacabana",
            "Ipanema",
            "Leblon",
            "Botafogo",
            "Flamengo",
            "Tijuca",
            "Barra da Tijuca",
            "Recreio dos Bandeirantes",
            "Jacarepaguá",
            "Campo Grande",
            "Santa Cruz",
            "Pavuna",
            "Madureira",
            "Méier",
            "Vila Isabel",
            "Grajaú",
            "Tijuca",
            "São Cristóvão",
            "Cidade Nova",
            "Benfica",
            "Mangueira",
            "Maracanã",
        ]

    # ===================================================================
    # GERADORES DE DADOS PESSOAIS
    # ===================================================================

    def gerar_cpf_valido(self) -> str:
        """Gera um CPF válido com dígitos verificadores corretos"""
        # Gerar 9 primeiros dígitos
        cpf = [random.randint(0, 9) for _ in range(9)]

        # Calcular primeiro dígito verificador
        soma = sum(cpf[i] * (10 - i) for i in range(9))
        resto = soma % 11
        primeiro_dv = 0 if resto < 2 else 11 - resto
        cpf.append(primeiro_dv)

        # Calcular segundo dígito verificador
        soma = sum(cpf[i] * (11 - i) for i in range(10))
        resto = soma % 11
        segundo_dv = 0 if resto < 2 else 11 - resto
        cpf.append(segundo_dv)

        # Formatar CPF
        cpf_str = "".join(map(str, cpf))
        return f"{cpf_str[:3]}.{cpf_str[3:6]}.{cpf_str[6:9]}-{cpf_str[9:]}"

    def gerar_nome_completo(self) -> str:
        """Gera um nome completo brasileiro realista"""
        genero = random.choice(["M", "F"])

        nome = random.choice(self.nomes_masculinos) if genero == "M" else random.choice(self.nomes_femininos)

        # Adicionar 1-3 sobrenomes
        num_sobrenomes = random.randint(1, 3)
        sobrenomes = random.sample(self.sobrenomes, num_sobrenomes)

        return f"{nome} {' '.join(sobrenomes)}"

    def gerar_data_nascimento(self) -> date:
        """Gera uma data de nascimento realista"""
        hoje = date.today()
        idade = random.randint(IDADE_MINIMA, IDADE_MAXIMA)
        ano_nascimento = hoje.year - idade

        # Adicionar variação de alguns meses
        mes = random.randint(1, 12)
        dia = random.randint(1, 28)  # Usar 28 para evitar problemas com fevereiro

        return date(ano_nascimento, mes, dia)

    def gerar_endereco_completo(self) -> str:
        """Gera um endereço completo brasileiro"""
        cidade, estado = random.choice(self.cidades_estados)
        tipo_logradouro = random.choice(self.tipos_logradouro)
        nome_rua = random.choice(self.nomes_ruas)
        numero = random.randint(1, 9999)
        bairro = random.choice(self.bairros)

        # Adicionar complemento (opcional)
        complementos = ["", "", "", "Apto 101", "Casa 2", "Sala 205", "Bloco A", "Conjunto 15"]
        complemento = random.choice(complementos)

        endereco = f"{tipo_logradouro} {nome_rua}, {numero}"
        if complemento:
            endereco += f", {complemento}"
        endereco += f", {bairro}, {cidade}-{estado}"

        return endereco

    def gerar_telefone(self) -> str:
        """Gera um telefone brasileiro válido"""
        # DDD (código de área)
        ddds = ["11", "21", "31", "41", "51", "61", "71", "81", "85", "95"]
        ddd = random.choice(ddds)

        # Número do telefone
        if ddd in ["11", "21", "31", "41", "51", "61", "71", "81"]:  # Celular
            numero = f"9{random.randint(1000, 9999)}{random.randint(1000, 9999)}"
        else:  # Fixo
            numero = f"{random.randint(2000, 9999)}{random.randint(1000, 9999)}"

        return f"({ddd}) {numero[:4]}-{numero[4:]}"

    def gerar_email(self, nome: str) -> str:
        """Gera um email baseado no nome"""
        # Limpar e normalizar nome
        nome_limpo = re.sub(r"[^a-zA-Z\s]", "", nome.lower())
        partes_nome = nome_limpo.split()

        # Usar primeiro nome e último sobrenome
        email_base = f"{partes_nome[0]}.{partes_nome[-1]}" if len(partes_nome) >= 2 else partes_nome[0]

        # Adicionar números aleatórios (opcional)
        if random.random() < 0.3:  # 30% de chance
            email_base += str(random.randint(1, 99))

        # Domínios de email comuns
        dominios = ["gmail.com", "hotmail.com", "yahoo.com.br", "outlook.com", "uol.com.br"]
        dominio = random.choice(dominios)

        return f"{email_base}@{dominio}"

    # ===================================================================
    # GERADORES DE DADOS DE SEGUROS
    # ===================================================================

    def gerar_tipo_seguro(self) -> str:
        """Gera um tipo de seguro"""
        return random.choice(TIPOS_SEGURO)

    def gerar_valor_segurado(self, tipo_seguro: str) -> Decimal:
        """Gera um valor segurado realista para o tipo de seguro"""
        faixa_min, faixa_max = FAIXAS_VALOR_SEGURADO.get(tipo_seguro, (10000, 100000))

        # Usar distribuição uniforme para evitar problemas matemáticos
        valor = random.uniform(faixa_min, faixa_max)

        # Arredondar para múltiplos de 1000
        valor = round(valor / 1000) * 1000

        return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def gerar_valor_premio(self, valor_segurado: Decimal, tipo_seguro: str) -> Decimal:
        """Gera um valor de prêmio baseado no valor segurado e tipo de seguro"""
        percentual = PERCENTUAL_PREMIO.get(tipo_seguro, 0.03)
        premio = valor_segurado * Decimal(str(percentual))

        # Adicionar variação de ±20%
        variacao = random.uniform(0.8, 1.2)
        premio = premio * Decimal(str(variacao))

        return premio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def gerar_descricao_sinistro(self, tipo_seguro: str) -> str:
        """Gera uma descrição realista de sinistro por tipo de seguro"""
        descricoes = {
            "Vida": [
                "Falecimento por causas naturais. Morte súbita por infarto agudo do miocárdio.",
                "Acidente fatal em via pública. Atropelamento por veículo em alta velocidade.",
                "Morte por doença grave. Câncer de pulmão em estágio avançado.",
                "Acidente de trabalho fatal. Queda de altura em obra de construção civil.",
                "Morte por afogamento. Acidente em piscina residencial durante festa familiar.",
            ],
            "Auto": [
                "Colisão frontal na rodovia BR-101, km 230. Danos significativos na dianteira do veículo.",
                "Batida lateral em cruzamento urbano. Veículo atingido por motorista que furou sinal vermelho.",
                "Capotamento em curva acentuada. Condutor perdeu controle devido à pista molhada.",
                "Colisão traseira em congestionamento. Veículo atingido por trás em parada de trânsito.",
                "Acidente com danos em múltiplas partes. Colisão com poste de iluminação pública.",
            ],
            "Residencial": [
                "Incêndio na cozinha por curto-circuito no sistema elétrico. Danos em 30% do imóvel.",
                "Alagamento por rompimento de cano principal. Água atingiu móveis e eletrodomésticos.",
                "Furto de equipamentos eletrônicos durante viagem. Porta forçada e objetos de valor levados.",
                "Danos por queda de árvore no telhado. Tempestade causou desabamento parcial.",
                "Roubo de fios elétricos e materiais de construção. Obra em andamento foi saqueada.",
            ],
            "Saúde": [
                "Internação hospitalar por apendicite aguda. Cirurgia de emergência realizada com sucesso.",
                "Tratamento de fratura múltipla. Acidente doméstico resultou em quebra do fêmur.",
                "Cirurgia cardíaca de emergência. Ponte de safena realizada com urgência.",
                "Internação por pneumonia grave. Paciente idoso com complicações respiratórias.",
                "Tratamento de câncer de mama. Quimioterapia e radioterapia em andamento.",
            ],
            "Viagem": [
                "Extravio de bagagem durante voo internacional. Malas não chegaram ao destino final.",
                "Cancelamento de voo por problemas técnicos. Passageiro ficou 24h no aeroporto.",
                "Acidente pessoal durante excursão. Queda em trilha de montanha resultou em lesões.",
                "Roubo de documentos e dinheiro. Bolsa furtada em transporte público.",
                "Emergência médica no exterior. Internação hospitalar por infecção alimentar.",
            ],
            "Empresarial": [
                "Incêndio no depósito de mercadorias. Fogo consumiu 40% do estoque da empresa.",
                "Alagamento da loja por enchente. Água atingiu equipamentos e produtos.",
                "Furto de equipamentos de informática. Computadores e servidores foram levados.",
                "Danos por vendaval no telhado. Estrutura foi comprometida por tempestade.",
                "Roubo de caixa e equipamentos. Estabelecimento foi assaltado durante a madrugada.",
            ],
        }

        return random.choice(descricoes.get(tipo_seguro, ["Sinistro não especificado."]))

    def gerar_detalhes_especificos_seguro(self, tipo_seguro: str) -> str:
        """Gera detalhes específicos para o tipo de seguro"""
        detalhes = {
            "Vida": [
                "Cobertura para morte natural, acidental e invalidez permanente. Inclui assistência funeral no valor de até R$ 5.000,00.",
                "Plano premium com coberturas adicionais para doenças graves, diárias por incapacidade temporária e invalidez funcional.",
                "Cobertura básica para morte por qualquer causa. Inclui assistência funeral e suporte à família.",
                "Seguro de vida com cobertura para invalidez total e parcial. Inclui assistência médica e psicológica.",
                "Proteção familiar com cobertura para cônjuge e filhos. Inclui assistência educacional e funeral.",
            ],
            "Auto": [
                "Cobertura contra roubo, furto, danos por colisão e incêndio. Inclui assistência 24h e carro reserva por até 15 dias.",
                "Proteção total com cobertura para terceiros, vidros e acessórios. Inclui guincho e carro reserva.",
                "Cobertura básica contra roubo e furto. Inclui assistência mecânica e elétrica 24h.",
                "Proteção premium com cobertura para danos morais e materiais. Inclui carro reserva por 30 dias.",
                "Cobertura completa com franquia reduzida. Inclui assistência jurídica e carro reserva.",
            ],
            "Residencial": [
                "Cobertura contra incêndio, roubo, danos estruturais e danos elétricos. Inclui assistência 24h para encanador e eletricista.",
                "Proteção total do imóvel e conteúdo. Inclui cobertura para desastres naturais e assistência residencial.",
                "Cobertura básica contra incêndio e roubo. Inclui assistência para pequenos reparos domésticos.",
                "Proteção premium com cobertura para danos causados por terceiros. Inclui assistência jurídica.",
                "Cobertura completa com proteção para móveis e eletrodomésticos. Inclui assistência 24h.",
            ],
            "Saúde": [
                "Plano completo com cobertura nacional, internação em apartamento privativo, exames e procedimentos cirúrgicos.",
                "Cobertura básica com consultas, exames e internação em enfermaria. Rede credenciada em todo o país.",
                "Plano premium com cobertura internacional, medicina preventiva e odontológica. Inclui telemedicina.",
                "Cobertura familiar com descontos progressivos. Inclui cobertura para dependentes e assistência domiciliar.",
                "Plano executivo com cobertura para cirurgias de alta complexidade. Inclui segunda opinião médica.",
            ],
            "Viagem": [
                "Cobertura para assistência médica internacional, extravio de bagagem, cancelamento de viagem e acidentes pessoais.",
                "Proteção básica para viagens nacionais. Inclui assistência médica e extravio de bagagem.",
                "Cobertura premium para viagens internacionais. Inclui assistência jurídica e repatriamento.",
                "Proteção familiar para viagens em grupo. Inclui cobertura para crianças e idosos.",
                "Cobertura para esportes de aventura. Inclui proteção para atividades de risco.",
            ],
            "Empresarial": [
                "Proteção para estabelecimentos comerciais contra incêndio, roubo, danos elétricos e responsabilidade civil.",
                "Cobertura completa para indústrias. Inclui proteção para equipamentos e responsabilidade ambiental.",
                "Proteção básica para escritórios. Inclui cobertura para equipamentos de informática e móveis.",
                "Cobertura premium para restaurantes. Inclui proteção para equipamentos de cozinha e responsabilidade civil.",
                "Proteção especializada para clínicas médicas. Inclui cobertura para equipamentos e responsabilidade profissional.",
            ],
        }

        return random.choice(detalhes.get(tipo_seguro, ["Detalhes não especificados."]))

    # ===================================================================
    # GERADORES DE DADOS DE USUÁRIOS
    # ===================================================================

    def gerar_perfil_usuario(self) -> str:
        """Gera um perfil de usuário"""
        return random.choice(PERFIS_USUARIO)

    def gerar_grau_parentesco(self) -> str:
        """Gera um grau de parentesco para beneficiário"""
        return random.choice(GRAUS_PARENTESCO)

    # ===================================================================
    # GERADORES DE DADOS DE DOCUMENTOS
    # ===================================================================

    def gerar_conteudo_base64(self, tipo_documento: str) -> str:
        """Gera conteúdo base64 fictício para documentos"""
        conteudos = {
            "CPF": "Documento de CPF fictício para teste do sistema de seguros.",
            "RG": "Documento de RG fictício para teste do sistema de seguros.",
            "CNH": "Carteira Nacional de Habilitação fictícia para teste.",
            "COMPROVANTE_RESIDENCIA": "Comprovante de residência fictício para teste.",
            "CONTRATO": "Contrato de seguro fictício para teste do sistema.",
            "FOTO": "Foto fictícia de danos para teste de sinistro.",
            "RELATORIO": "Relatório fictício de perícia para teste.",
            "LAUDO": "Laudo técnico fictício para teste de sinistro.",
            "VIDEO": "Vídeo fictício de vistoria para teste.",
            "AUDIO": "Áudio fictício de depoimento para teste.",
        }

        conteudo = conteudos.get(tipo_documento, "Documento fictício para teste.")
        return base64.b64encode(conteudo.encode("utf-8")).decode("utf-8")

    def gerar_metadados_documento(self, tipo_documento: str) -> Dict:
        """Gera metadados para documentos"""
        formatos = {
            "CPF": "PDF",
            "RG": "PDF",
            "CNH": "PDF",
            "COMPROVANTE_RESIDENCIA": "PDF",
            "CONTRATO": "PDF",
            "FOTO": "JPG",
            "RELATORIO": "PDF",
            "LAUDO": "PDF",
            "VIDEO": "MP4",
            "AUDIO": "WAV",
        }

        return {
            "formato": formatos.get(tipo_documento, "PDF"),
            "qualidade": random.choice(["ALTA", "MEDIA", "BAIXA"]),
            "versao": "1.0",
            "tamanho_bytes": random.randint(1000, 100000),
            "data_criacao": datetime.now().isoformat(),
            "observacoes": f"Documento {tipo_documento} gerado automaticamente para teste",
        }

    # ===================================================================
    # GERADORES DE DADOS TEMPORAIS
    # ===================================================================

    def gerar_data_emissao_apolice(self) -> date:
        """Gera data de emissão de apólice (últimos 2 anos)"""
        hoje = date.today()
        dias_atras = random.randint(1, 730)  # 2 anos
        return hoje - timedelta(days=dias_atras)

    def gerar_data_ocorrencia_sinistro(self, data_emissao: date) -> date:
        """Gera data de ocorrência de sinistro (após emissão da apólice)"""
        hoje = date.today()
        dias_apos_emissao = random.randint(1, (hoje - data_emissao).days)
        return data_emissao + timedelta(days=dias_apos_emissao)

    def gerar_data_pagamento(self, data_emissao: date) -> date:
        """Gera data de pagamento (próximo à data de emissão)"""
        dias_apos_emissao = random.randint(0, 30)
        return data_emissao + timedelta(days=dias_apos_emissao)

    # ===================================================================
    # GERADORES DE DADOS COMPORTAMENTAIS (MongoDB)
    # ===================================================================

    def gerar_preferencias_contato(self) -> Dict:
        """Gera preferências de contato para cliente"""
        return {
            "canal_preferido": random.choice(["email", "telefone", "SMS", "WhatsApp"]),
            "horario_preferido": random.choice(["manha", "tarde", "noite"]),
            "frequencia_contato": random.choice(["diaria", "semanal", "mensal", "apenas_emergencias"]),
            "aceita_promocoes": random.choice([True, False]),
            "aceita_newsletter": random.choice([True, False]),
        }

    def gerar_score_risco(self) -> int:
        """Gera score de risco do cliente (0-100)"""
        return random.randint(300, 850)  # Score similar ao FICO

    def gerar_historico_interacoes(self, cliente_id: int) -> List[Dict]:
        """Gera histórico de interações do cliente"""
        interacoes = []
        num_interacoes = random.randint(1, 5)

        for _i in range(num_interacoes):
            interacao = {
                "data": datetime.now() - timedelta(days=random.randint(1, 90)),
                "tipo": random.choice(["consulta", "alteracao", "reclamacao", "elogio", "solicitacao"]),
                "canal": random.choice(["telefone", "email", "chat", "presencial", "app"]),
                "assunto": random.choice(["apolice", "sinistro", "pagamento", "beneficiario", "geral"]),
                "resolvido": random.choice([True, False]),
                "satisfacao": random.randint(1, 5) if random.random() < 0.7 else None,
            }
            interacoes.append(interacao)

        return sorted(interacoes, key=lambda x: x["data"])

    def gerar_relatorio_pericial(self, sinistro_id: int) -> Dict:
        """Gera relatório pericial fictício"""
        return {
            "perito": f"Perito {random.choice(['João', 'Maria', 'Carlos', 'Ana'])} {random.choice(['Silva', 'Santos', 'Oliveira'])}",
            "data_vistoria": datetime.now() - timedelta(days=random.randint(1, 30)),
            "conclusao": f"Análise técnica do sinistro {sinistro_id} concluída com base nas evidências coletadas.",
            "recomendacoes": f"Recomendações técnicas para o sinistro {sinistro_id} baseadas nas melhores práticas.",
            "nota_tecnica": random.randint(1, 10),
            "fotos_coletadas": random.randint(3, 15),
            "documentos_analisados": random.randint(2, 8),
            "tempo_analise_horas": random.randint(2, 24),
        }

    def gerar_timeline_processamento(self, sinistro_id: int) -> List[Dict]:
        """Gera timeline de processamento do sinistro"""
        timeline = []
        etapas = [
            "Registro inicial",
            "Análise preliminar",
            "Coleta de documentos",
            "Vistoria técnica",
            "Análise pericial",
            "Aprovação",
            "Pagamento",
        ]

        data_base = datetime.now() - timedelta(days=random.randint(30, 90))

        for i, etapa in enumerate(etapas):
            if random.random() < 0.8:  # 80% de chance de ter a etapa
                timeline.append(
                    {
                        "etapa": etapa,
                        "data": data_base + timedelta(days=i * random.randint(1, 7)),
                        "status": "concluida" if i < len(etapas) - 1 else random.choice(["concluida", "pendente"]),
                        "responsavel": f"Analista {random.randint(1, 10)}",
                        "observacoes": f"Processamento da etapa {etapa} para sinistro {sinistro_id}",
                    }
                )

        return sorted(timeline, key=lambda x: x["data"])

    def gerar_tags_sinistro(self) -> List[str]:
        """Gera tags para categorização do sinistro"""
        tags_base = ["urgente", "analise_pendente", "documentacao_incompleta", "alta_complexidade"]
        tags_especificas = ["colisao", "incendio", "furto", "roubo", "acidente", "doenca", "morte"]

        num_tags = random.randint(1, 4)
        tags = random.sample(tags_base + tags_especificas, num_tags)

        return tags


# ===================================================================
# FUNÇÕES DE CONVENIÊNCIA
# ===================================================================


def criar_gerador() -> GeradorDadosFicticios:
    """Cria uma instância do gerador de dados fictícios"""
    return GeradorDadosFicticios()


# Exemplo de uso
if __name__ == "__main__":
    gerador = criar_gerador()

    print("=== EXEMPLO DE DADOS GERADOS ===")
    print(f"CPF: {gerador.gerar_cpf_valido()}")
    print(f"Nome: {gerador.gerar_nome_completo()}")
    print(f"Email: {gerador.gerar_email('João Silva Santos')}")
    print(f"Telefone: {gerador.gerar_telefone()}")
    print(f"Endereço: {gerador.gerar_endereco_completo()}")
    print(f"Data Nascimento: {gerador.gerar_data_nascimento()}")

    tipo_seguro = gerador.gerar_tipo_seguro()
    valor_segurado = gerador.gerar_valor_segurado(tipo_seguro)
    valor_premio = gerador.gerar_valor_premio(valor_segurado, tipo_seguro)

    print(f"Tipo Seguro: {tipo_seguro}")
    print(f"Valor Segurado: R$ {valor_segurado:,.2f}")
    print(f"Valor Prêmio: R$ {valor_premio:,.2f}")
    print(f"Descrição Sinistro: {gerador.gerar_descricao_sinistro(tipo_seguro)}")
