# Sistema de Gerenciamento de Apólices de Seguro - Híbrido MySQL + MongoDB

Integrantes Big 5:
1) Igor Paixão Sarak RM 563726
2) Bernardo Braga Perobeli RM 562468
3) Luis Fernando de Oliveira Salgado RM 561401
4) Lucca Phelipe Masini RM 564121


## 📋 Visão Geral

Este é um sistema completo de gerenciamento de apólices de seguro que utiliza uma **arquitetura híbrida** combinando **MySQL** (banco relacional) com **MongoDB** (banco não-relacional). O sistema oferece duas interfaces: uma interface de linha de comando (CLI) e uma interface gráfica web usando Streamlit.

### 🏗️ Arquitetura Híbrida

- **MySQL**: Armazena dados estruturados e transacionais (clientes, seguros, apólices, sinistros, usuários)
- **MongoDB**: Armazena logs detalhados, anexos, documentos e dados não-estruturados
- **Integração**: Camada de serviços que orquestra operações entre ambos os bancos

### 🛠️ Tecnologias Utilizadas

- **Backend**: Python 3.8+
- **Banco Relacional**: MySQL 8.0+
- **Banco Não-Relacional**: MongoDB 5.0+
- **Frontend**: Streamlit
- **Testes**: pytest com cobertura de 86.88%
- **Formatação**: Black + Ruff
- **Dados**: Faker para geração de dados fictícios

## 📋 Requisitos

### Software Necessário
- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **MySQL 8.0+** - [Download](https://dev.mysql.com/downloads/)
- **MongoDB 5.0+** - [Download](https://www.mongodb.com/try/download/community)

### Configuração dos Bancos
- MySQL rodando na porta **3306**
- MongoDB rodando na porta **27017**
- Banco MySQL: `SOMPO_DB`
- Banco MongoDB: `somposeguros_mongo`

## 🚀 Instalação

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar Bancos de Dados

#### MySQL
1. Criar banco de dados:
```sql
CREATE DATABASE SOMPO_DB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Executar scripts SQL (se necessário):
```bash
# Executar scripts de criação das tabelas
mysql -u root -p SOMPO_DB < DB_sistema_hibrido_SQL_noSQL/DB_sistema_hibrido_SQL_noSQL-main/Banco\ Challenge.sql
```

#### MongoDB
1. Iniciar MongoDB:
```bash
mongod
```

2. O banco será criado automaticamente quando o sistema for executado.

### 3. Configurar Variáveis de Ambiente

Copie o arquivo de configuração e ajuste as credenciais:

```bash
cp config.env .env
```

Edite o arquivo `.env` com suas credenciais:
```env
# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha
MYSQL_DATABASE=SOMPO_DB

# MongoDB
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=somposeguros_mongo
```

## 📊 Popular Banco de Dados

### Opção 1: Popular Ambos os Bancos (Recomendado)

```bash
python popular_bancos/popular_completo.py
```

Este script irá:
- Popular MySQL com dados estruturados (clientes, seguros, apólices, sinistros)
- Popular MongoDB com logs, documentos e anexos
- Validar a integridade dos dados
- Gerar relatórios de população

### Opção 2: Popular Separadamente

#### Apenas MySQL
```bash
python popular_bancos/popular_sql.py
```

#### Apenas MongoDB
```bash
python popular_bancos/popular_mongodb.py
```

### Validar Dados

```bash
python popular_bancos/validar_dados.py
```

### Limpar Dados de Teste

```bash
python popular_bancos/limpar_dados.py
```

## 🧪 Executar Testes

### Executar Todos os Testes

```bash
pytest tests/ --cov --cov-report=html
```

### Ver Relatório de Cobertura

Abra o arquivo `htmlcov/index.html` no seu navegador para visualizar o relatório detalhado de cobertura.

### Testes Específicos

```bash
# Testes de banco de dados
pytest tests/test_database_hibrido.py -v

# Testes de serviços
pytest tests/test_servicos_hibridos.py -v

# Testes de autenticação
pytest tests/test_auth_hibrido.py -v

# Testes de CLI
pytest tests/test_cli_hibrido.py -v
```

### Cobertura de Testes

- **Total**: 151 testes
- **Cobertura**: 86.88% (meta: 70%)
- **Status**: ✅ Aprovado

## 🖥️ Como Executar o Sistema

### Interface de Linha de Comando (Terminal)

#### Opção 1: Arquivo Principal
```bash
python main.py
```

#### Opção 2: CLI Direto
```bash
python cli_hibrido.py
```

### Interface Gráfica (Streamlit)

#### Windows
```bash
cd frontend_streamlit
iniciar_app.bat
```

#### Linux/Mac
```bash
cd frontend_streamlit
python -m streamlit run app.py
```

#### Execução Manual
```bash
cd frontend_streamlit
python -m streamlit run app.py --server.port=8501 --server.address=localhost
```

A aplicação será aberta automaticamente em: **http://localhost:8501**

## 📁 Estrutura do Projeto

```
├── 📁 auth_hibrido.py              # Sistema de autenticação
├── 📁 cli_hibrido.py               # Interface de linha de comando
├── 📁 database_hibrido.py          # Camada de acesso a dados híbrida
├── 📁 servicos_hibridos.py         # Camada de serviços
├── 📁 main.py                      # Arquivo principal
├── 📁 config.env                   # Configurações de ambiente
├── 📁 requirements.txt             # Dependências consolidadas
├── 📁 pyproject.toml               # Configurações Black/Ruff
├── 📁 pytest.ini                   # Configurações de teste
├── 📁 scripts/                     # Scripts de formatação
│   ├── format_code.py
│   └── check_code.py
├── 📁 tests/                       # Testes automatizados
│   ├── test_auth_hibrido.py
│   ├── test_cli_hibrido.py
│   ├── test_database_hibrido.py
│   ├── test_servicos_hibridos.py
│   └── conftest.py
├── 📁 frontend_streamlit/          # Interface web
│   ├── app.py
│   ├── components/
│   ├── pages/
│   └── utils/
├── 📁 popular_bancos/              # Scripts de população
│   ├── popular_completo.py
│   ├── popular_sql.py
│   ├── popular_mongodb.py
│   └── validar_dados.py
└── 📁 DB_sistema_hibrido_SQL_noSQL/ # Scripts SQL e MongoDB
```

## 🔧 Padronização de Código

### Formatar Código

```bash
python scripts/format_code.py
```

### Verificar Código

```bash
python scripts/check_code.py
```

### Ferramentas Utilizadas

- **Black**: Formatação automática (linha 120, Python 3.8+)
- **Ruff**: Linting e correções automáticas
- **isort**: Organização de imports (integrado ao Ruff)

## 🏗️ Arquitetura Híbrida

### MySQL (Dados Estruturados)
- **Tabelas**: Cliente, Seguro, Apólice, Sinistro, Usuário, Beneficiário
- **Procedures**: 6 procedures para operações críticas
- **Triggers**: 7 triggers para validações automáticas
- **Views**: 7 views para relatórios consolidados
- **Índices**: 25+ índices para otimização

### MongoDB (Dados Não-Estruturados)
- **logs_completos**: Logs detalhados de auditoria
- **clientes_docs**: Documentos e metadados dos clientes
- **sinistros_docs**: Anexos e relatórios periciais

### Integração
- **ServicosHibridos**: Camada que orquestra operações
- **DatabaseHibridoManager**: Gerenciador unificado
- **Logs automáticos**: Todas as operações são registradas

## ⚡ Funcionalidades Principais

### Gestão de Clientes
- ✅ Cadastro completo de clientes
- ✅ Validação de CPF
- ✅ Histórico de interações (MongoDB)

### Gestão de Seguros
- ✅ Cadastro de tipos de seguro
- ✅ Configuração de coberturas
- ✅ Cálculo automático de prêmios

### Gestão de Apólices
- ✅ Emissão de apólices
- ✅ Controle de status
- ✅ Gestão de beneficiários
- ✅ Cálculo de vencimentos

### Gestão de Sinistros
- ✅ Registro de sinistros
- ✅ Anexos e documentos (MongoDB)
- ✅ Relatórios periciais
- ✅ Controle de status

### Relatórios e Análises
- ✅ Receita mensal
- ✅ Top clientes
- ✅ Estatísticas de sinistros
- ✅ Relatórios consolidados

### Auditoria
- ✅ Logs completos de operações
- ✅ Rastreamento de usuários
- ✅ Histórico de alterações

## 🚨 Limitações Conhecidas

1. **Autenticação**: Sistema de senhas simplificado (não usa hash real)
2. **Validações**: Algumas validações de negócio podem ser expandidas
3. **Performance**: Otimizações adicionais podem ser implementadas
4. **Interface**: Melhorias na UX do Streamlit podem ser feitas

## 🔮 Próximos Passos

1. **Segurança**: Implementar hash real de senhas
2. **API**: Criar API REST para integração externa
3. **Dashboard**: Melhorar visualizações no Streamlit
4. **Deploy**: Configurar para produção
5. **Monitoramento**: Implementar logs estruturados
6. **Backup**: Sistema de backup automático

## 📞 Suporte

Para problemas ou dúvidas:

1. Verifique os logs gerados
2. Execute os testes para diagnóstico
3. Consulte a documentação nos subdiretórios
4. Verifique as configurações de conexão

## 📄 Licença

Este projeto foi desenvolvido como parte do curso de Engenharia de Software da FIAP.

---

**Versão**: 4.0 - Híbrido  
**Status**: Sistema completo e testado  
**Última atualização**: Dezembro 2024
