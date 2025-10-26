# Sistema de Popular Bancos de Dados

Este diretório contém scripts para popular MySQL e MongoDB com dados fictícios realistas para demonstração do sistema de gerenciamento de apólices de seguro.

## Estrutura dos Arquivos

```
popular_bancos/
├── __init__.py                 # Módulo Python
├── config_popular.py          # Configurações centralizadas
├── dados_ficticios.py         # Geradores de dados realistas
├── popular_sql.py             # Script para popular MySQL
├── popular_mongodb.py         # Script para popular MongoDB
├── popular_completo.py        # Script orquestrador principal
├── validar_dados.py           # Validador de consistência
├── limpar_dados.py            # Limpeza de dados de teste
└── README.md                  # Este arquivo
```

## Dados Gerados

### MySQL (50-100 registros por tabela)
- **Clientes**: 50 clientes com dados brasileiros realistas
- **Seguros**: 20 tipos diferentes de seguros
- **Apólices**: 80 apólices com status variados
- **Sinistros**: 40 sinistros com descrições realistas
- **Beneficiários**: 60 beneficiários distribuídos
- **Usuários**: 15 usuários com diferentes perfis
- **Pagamentos**: 150 registros com status diversos
- **Logs de Auditoria**: 100 logs de operações
- **Histórico de Apólices**: 80 registros de alterações

### MongoDB (sincronizado com MySQL)
- **logs_completos**: 100 documentos detalhados
- **clientes_docs**: 50 documentos comportamentais
- **sinistros_docs**: 40 documentos com anexos

## Como Usar

### 1. Popular Tudo de Uma Vez (Recomendado)
```bash
python popular_bancos/popular_completo.py
```

### 2. Popular Apenas MySQL
```bash
python popular_bancos/popular_sql.py
```

### 3. Popular Apenas MongoDB
```bash
python popular_bancos/popular_mongodb.py
```

### 4. Validar Consistência
```bash
python popular_bancos/validar_dados.py
```

### 5. Limpar Dados de Teste
```bash
python popular_bancos/limpar_dados.py
```

## Pré-requisitos

1. **MySQL** rodando na porta 3306
2. **MongoDB** rodando na porta 27017
3. **Python 3.7+** com as dependências:
   - mysql-connector-python
   - pymongo
   - python-dotenv

## Configuração

As configurações estão em `config_popular.py` e podem ser ajustadas:

- Quantidades de registros por tabela
- Distribuições de status
- Configurações de conexão
- Parâmetros de validação

## Cenários Incluídos

### Cliente Premium
- Múltiplas apólices ativas
- Pagamentos em dia
- Sinistros aprovados
- Documentos completos

### Cliente Inadimplente
- Apólices suspensas
- Pagamentos atrasados
- Sinistros negados

### Sinistro Complexo
- Alto valor segurado
- Múltiplos anexos
- Timeline detalhado
- Relatórios periciais

### Cliente Novo
- Apólice recente
- Documentação pendente
- Primeiro pagamento pendente

## Validações Implementadas

1. **Foreign Keys**: Integridade referencial
2. **CPFs**: Unicidade e formato válido
3. **Percentuais**: Soma = 100% para beneficiários
4. **Regras de Negócio**: Sinistros apenas em apólices ativas
5. **Sincronização**: IDs consistentes entre bancos
6. **Datas**: Coerência temporal
7. **Valores**: Prêmios positivos e proporcionais

## Arquivos Gerados

Após a execução, os seguintes arquivos são criados:

- `ids_gerados_sql.json`: IDs gerados no MySQL
- `relatorio_mongodb.json`: Estatísticas do MongoDB
- `relatorio_validacao.json`: Resultado da validação
- `relatorio_populacao_completa.json`: Relatório geral
- `*.log`: Logs detalhados de cada operação

## Troubleshooting

### Erro de Conexão MySQL
- Verificar se o MySQL está rodando
- Confirmar credenciais em `config_popular.py`
- Verificar se o banco `SOMPO_DB` existe

### Erro de Conexão MongoDB
- Verificar se o MongoDB está rodando
- Confirmar configurações em `config_popular.py`
- Verificar se a autenticação está correta

### Erro de Validação
- Executar `popular_sql.py` antes de `popular_mongodb.py`
- Verificar se o arquivo `ids_gerados_sql.json` existe
- Executar `validar_dados.py` para diagnóstico

## Exemplo de Execução

```bash
# 1. Popular tudo
python popular_bancos/popular_completo.py

# 2. Validar consistência
python popular_bancos/validar_dados.py

# 3. Se necessário, limpar e popular novamente
python popular_bancos/limpar_dados.py
python popular_bancos/popular_completo.py
```

## Logs

Todos os scripts geram logs detalhados:
- `popular_sql.log`: Operações MySQL
- `popular_mongodb.log`: Operações MongoDB
- `validar_dados.log`: Validações
- `limpar_dados.log`: Limpeza
- `popular_completo.log`: Orquestração

## Suporte

Para problemas ou dúvidas:
1. Verificar os logs gerados
2. Executar validação para diagnóstico
3. Verificar configurações de conexão
4. Consultar este README
