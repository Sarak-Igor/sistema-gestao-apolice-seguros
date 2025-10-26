# 📚 DOCUMENTAÇÃO COMPLETA - SISTEMA HÍBRIDO DE SEGUROS

Integrantes Big 5
1) Lucca Phelipe Masini RM 564121 
2) Luis Fernando de Oliveira Salgado RM 561401 
3) Igor Paixão Sarak RM 563726 
4) Bernardo Braga Perobeli RM 562468

## **VISÃO GERAL DO PROJETO**

Este documento apresenta a documentação completa do **Sistema Híbrido de Seguros** que integra **MySQL (banco relacional)** com **MongoDB (banco não-relacional)**, incluindo todas as funcionalidades de segurança, regras de negócio, procedures, views, otimizações de performance e integração NoSQL.

---

## **📋 ESTRUTURA DOS ARQUIVOS IMPLEMENTADOS**

### **🗄️ BANCO RELACIONAL (MySQL)**
#### **1. Arquivo Base**
- `Banco Challenge.sql` - Script original do sistema

#### **2. Scripts de Melhorias**
- `01_estrutura_dados_melhorias.sql` - Modificações na estrutura e triggers
- `02_procedures_operacoes_criticas.sql` - Procedures para operações sensíveis
- `03_views_relatorios_consolidados.sql` - Views para relatórios e análises
- `04_indices_otimizacao_performance.sql` - Índices para otimização
- `05_script_testes_validacao.sql` - Script completo de testes

### **📊 BANCO NÃO-RELACIONAL (MongoDB)**
#### **3. Scripts MongoDB**
- `01_script_mongodb_integracao.py` - Configuração e criação de coleções
- `02_operacoes_crud.py` - Operações CRUD no MongoDB
- `03_consultas_agregadas.py` - Consultas agregadas e análises
- `04_casos_teste_mongodb.py` - Testes automatizados MongoDB
- `05_dados_exemplo.py` - Geração de dados de exemplo

### **🔗 INTEGRAÇÃO HÍBRIDA**
#### **4. Scripts de Integração**
- `01_consultas_hibridas.py` - Consultas que combinam SQL + NoSQL
- `02_sincronizacao_dados.py` - Sincronização entre bancos
- `03_relatorios_combinados.py` - Relatórios integrados
- `04_casos_teste_integracao.py` - Testes de integração

### **🛠️ UTILITÁRIOS**
#### **5. Scripts Utilitários**
- `teste_conexao_mongodb.py` - Teste de conexão MongoDB
- `verificador_dados.py` - Verificação de dados no sistema

### **📚 DOCUMENTAÇÃO**
#### **6. Documentação**
- `Readme.md` - Esta documentação completa
- `07_dados_exemplo/` - Dados extraídos do MongoDB

---

## **🔧 MELHORIAS IMPLEMENTADAS**

## **🚀 SISTEMA HÍBRIDO MYSQL + MONGODB**

### **ARQUITETURA HÍBRIDA IMPLEMENTADA**

O sistema agora integra **dois tipos de banco de dados** para maximizar as vantagens de cada tecnologia:

#### **🗄️ MySQL (Dados Estruturados)**
- **Tabelas relacionais** para dados transacionais
- **ACID compliance** para integridade
- **Consultas SQL** para relatórios estruturados
- **Procedures e triggers** para regras de negócio

#### **📊 MongoDB (Dados Não-Estruturados)**
- **Documentos JSON** para flexibilidade
- **Escalabilidade horizontal** para grandes volumes
- **Agregações avançadas** para análises complexas
- **Armazenamento de arquivos** em Base64

### **COLEÇÕES MONGODB CRIADAS**

#### **1. `logs_completos`**
- **Função:** Armazenamento de eventos detalhados do sistema
- **Dados:** Operações de usuários, erros, integrações externas
- **Campos:** usuario_id, data_evento, tipo_evento, descricao, ip_origem, detalhes
- **Uso:** Auditoria avançada e análise de comportamento

#### **2. `clientes_docs`**
- **Função:** Dados adicionais dos clientes
- **Dados:** Histórico de interações, preferências, documentos digitalizados
- **Campos:** cliente_id, tipo_documento, conteudo_base64, metadados, historico_interacoes
- **Uso:** Gestão de relacionamento e documentos

#### **3. `sinistros_docs`**
- **Função:** Informações não estruturadas dos sinistros
- **Dados:** Descrições longas, fotos, relatórios periciais, anexos
- **Campos:** sinistro_id, tipo_anexo, conteudo_base64, relatorio_pericial, tags
- **Uso:** Gestão completa de sinistros com evidências

### **INTEGRAÇÃO HÍBRIDA IMPLEMENTADA**

#### **Cenários de Uso:**
1. **SQL guarda apólice principal** → **MongoDB guarda relatórios detalhados**
2. **SQL mantém cadastro rígido** → **MongoDB armazena preferências comportamentais**
3. **SQL controla transações** → **MongoDB registra logs detalhados**
4. **SQL gerencia sinistros** → **MongoDB armazena evidências e anexos**

---

## **🔧 MELHORIAS IMPLEMENTADAS (MySQL)**

### **ETAPA 1: ESTRUTURA DE DADOS E CONTROLE DE BENEFICIÁRIOS**

#### **Modificações na Tabela `beneficiario`:**
```sql
-- Campo adicionado para controle de percentuais
ALTER TABLE beneficiario 
ADD COLUMN percentual DECIMAL(5,2) NOT NULL DEFAULT 0.00 
COMMENT 'Percentual do beneficiário (0.00 a 100.00)';
```

#### **Modificações na Tabela `apolice`:**
```sql
-- Campos adicionados para controle de vencimentos
ALTER TABLE apolice 
ADD COLUMN data_vencimento DATE 
COMMENT 'Data de vencimento da apólice calculada automaticamente';

ALTER TABLE apolice 
ADD COLUMN forma_cobranca ENUM('Mensal', 'Trimestral', 'Semestral', 'Anual') NOT NULL DEFAULT 'Anual'
COMMENT 'Forma de cobrança do prêmio';

ALTER TABLE apolice 
ADD COLUMN data_ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
COMMENT 'Data da última atualização da apólice';
```

#### **Triggers Implementados:**
1. **`tr_beneficiario_percentual_check`** - Validação de percentuais na inserção
2. **`tr_beneficiario_percentual_check_update`** - Validação de percentuais na atualização
3. **`tr_sinistro_apolice_ativa_check`** - Impedimento de sinistros em apólices não ativas
4. **`tr_apolice_historico_insert`** - Registro automático de histórico na criação
5. **`tr_apolice_historico_update`** - Registro automático de histórico na atualização
6. **`tr_apolice_calcular_vencimento`** - Cálculo automático de vencimento na inserção
7. **`tr_apolice_atualizar_vencimento`** - Atualização automática de vencimento

---

### **ETAPA 2: PROCEDURES PARA OPERAÇÕES CRÍTICAS**

#### **1. `sp_emitir_apolice()`**
- **Função:** Emissão de apólice com validações completas
- **Parâmetros:** ID do cliente, ID do seguro, valor do prêmio, forma de cobrança, ID do usuário
- **Validações:** Cliente existe, seguro existe, usuário ativo
- **Retorno:** ID da apólice gerada e mensagem de status
- **Auditoria:** Registro automático de log e histórico

#### **2. `sp_registrar_pagamento()`**
- **Função:** Registro de pagamento com validações
- **Parâmetros:** ID da apólice, valor pago, data de pagamento, ID do usuário
- **Validações:** Apólice existe e está ativa, usuário ativo
- **Retorno:** ID do pagamento gerado e mensagem de status
- **Auditoria:** Registro automático de log

#### **3. `sp_registrar_sinistro()`**
- **Função:** Registro de sinistro com validações
- **Parâmetros:** ID da apólice, data de ocorrência, descrição, ID do usuário
- **Validações:** Apólice ativa, data não futura, usuário ativo
- **Retorno:** ID do sinistro gerado e mensagem de status
- **Auditoria:** Registro automático de log

#### **4. `sp_atualizar_status_apolice()`**
- **Função:** Atualização de status da apólice
- **Parâmetros:** ID da apólice, novo status, ID do usuário, observações
- **Validações:** Apólice existe, status diferente do atual, usuário ativo
- **Retorno:** Mensagem de status
- **Auditoria:** Registro automático de log e histórico

#### **5. `sp_adicionar_beneficiario()`**
- **Função:** Adição de beneficiário com validações
- **Parâmetros:** ID da apólice, nome, CPF, grau de parentesco, percentual, ID do usuário
- **Validações:** Apólice ativa, CPF único na apólice, soma de percentuais ≤ 100%
- **Retorno:** ID do beneficiário gerado e mensagem de status
- **Auditoria:** Registro automático de log

#### **6. `sp_calcular_vencimento_apolice()`**
- **Função:** Cálculo de vencimento baseado na forma de cobrança
- **Parâmetros:** ID da apólice, nova forma de cobrança, ID do usuário
- **Validações:** Apólice existe, usuário ativo
- **Retorno:** Nova data de vencimento e mensagem de status
- **Auditoria:** Registro automático de log e histórico

---

### **ETAPA 3: VIEWS PARA RELATÓRIOS CONSOLIDADOS**

#### **1. `vw_resumo_clientes`**
- **Função:** Consolidado completo por cliente
- **Dados:** Contadores de apólices por status, valores financeiros, contadores de sinistros
- **Uso:** Relatórios gerenciais e dashboards

#### **2. `vw_indicadores_seguros`**
- **Função:** Métricas por tipo de seguro
- **Dados:** Contadores de apólices e sinistros, taxas de sinistros e aprovação
- **Uso:** Análise de performance por produto

#### **3. `vw_apolices_vencidas`**
- **Função:** Controle de vencimentos
- **Dados:** Status de vencimento, valores pagos/pendentes/atrasados
- **Uso:** Controle de cobrança e follow-up

#### **4. `vw_sinistros_pendentes`**
- **Função:** Acompanhamento de sinistros em aberto
- **Dados:** Priorização por tempo de pendência, informações do cliente
- **Uso:** Gestão de sinistros e priorização

#### **5. `vw_beneficiarios_por_apolice`**
- **Função:** Controle de percentuais de beneficiários
- **Dados:** Status de completude, lista de beneficiários
- **Uso:** Validação de distribuição de benefícios

#### **6. `vw_analise_financeira_detalhada`**
- **Função:** Análise mensal por tipo de seguro
- **Dados:** Receitas, pagamentos, taxas de sinistros
- **Uso:** Relatórios financeiros e análises de rentabilidade

#### **7. `vw_relatorio_auditoria_consolidado`**
- **Função:** Relatório de atividade por usuário
- **Dados:** Contadores de operações, tabelas afetadas, período de atividade
- **Uso:** Auditoria e controle de acesso

---

### **ETAPA 4: ÍNDICES DE OTIMIZAÇÃO**

#### **Índices Compostos:**
- `idx_apolice_cliente_status_vencimento` - Consultas por cliente e status
- `idx_sinistro_apolice_status_data` - Consultas de sinistros
- `idx_pagamento_apolice_status_data` - Consultas de pagamentos
- `idx_beneficiario_apolice_percentual_nome` - Consultas de beneficiários

#### **Índices de Data e Status:**
- `idx_apolice_data_emissao_status` - Consultas por data de emissão
- `idx_apolice_data_vencimento_status` - Consultas por vencimento
- `idx_sinistro_data_ocorrencia_status` - Consultas por data de ocorrência
- `idx_pagamento_data_pagamento_status` - Consultas por data de pagamento

#### **Índices FULLTEXT:**
- `descricao` na tabela `sinistro` - Busca em descrições
- `observacoes` na tabela `Log_Auditoria` - Busca em observações
- `detalhes_especificos` na tabela `seguro` - Busca em detalhes

---

## **🛡️ REGRAS DE NEGÓCIO IMPLEMENTADAS**

### **Controle de Beneficiários:**
1. ✅ Soma dos percentuais não pode ultrapassar 100%
2. ✅ CPF único por apólice
3. ✅ Validação de grau de parentesco
4. ✅ Percentual entre 0.00 e 100.00

### **Controle de Sinistros:**
1. ✅ Apenas apólices ativas podem ter sinistros
2. ✅ Data de ocorrência não pode ser futura
3. ✅ Registro automático de auditoria
4. ✅ Validação de usuário ativo

### **Controle de Apólices:**
1. ✅ Histórico automático de alterações
2. ✅ Cálculo automático de vencimento
3. ✅ Validação de status para operações
4. ✅ Atualização automática de timestamp

### **Controle de Pagamentos:**
1. ✅ Validação de apólice ativa
2. ✅ Registro automático de auditoria
3. ✅ Atualização de timestamp da apólice
4. ✅ Validação de usuário ativo

---

## **🧪 SCRIPT DE TESTES**

### **Cobertura de Testes:**
1. **Validação de Percentuais** - 3 testes
2. **Validação de Sinistros** - 2 testes
3. **Validação de Procedures** - 4 testes
4. **Validação de Triggers** - 2 testes
5. **Validação de Views** - 3 testes
6. **Validação de Integridade** - 1 teste
7. **Validação de Performance** - 1 teste
8. **Validação de Auditoria** - 1 teste
9. **Validação de Regras** - 2 testes
10. **Validação de Dados** - 1 teste

### **Total:** 20 testes automatizados

---

## **📊 MÉTRICAS DE IMPLEMENTAÇÃO**

### **Estrutura de Dados:**
- **Campos adicionados:** 4
- **Triggers criados:** 7
- **Índices criados:** 25+
- **Constraints adicionadas:** 3

### **Procedures:**
- **Procedures criadas:** 6
- **Validações implementadas:** 15+
- **Transações ACID:** 6
- **Auditoria automática:** 6

### **Views:**
- **Views criadas:** 7
- **Consultas otimizadas:** 7
- **Relatórios consolidados:** 7
- **Métricas calculadas:** 20+

### **Testes:**
- **Testes automatizados:** 20
- **Cobertura de funcionalidades:** 100%
- **Validação de regras:** 100%
- **Teste de performance:** Incluído

---

## **🚀 INSTALAÇÃO RÁPIDA**

### **OPÇÃO 1: INSTALAÇÃO AUTOMÁTICA (RECOMENDADA)**
```bash
# 1. Clone o repositório
git clone https://github.com/[seu-usuario]/sistema-hibrido-seguros.git
cd sistema-hibrido-seguros

# 2. Execute o instalador automático
python instalar.py

# 3. Verifique a instalação
python 04_scripts_utilitarios/verificar_ambiente.py
```

### **OPÇÃO 2: INSTALAÇÃO MANUAL**
```bash
# 1. Instalar dependências Python
pip install -r 05_configuracao/requirements.txt

# 2. Configurar MySQL e MongoDB
# Consulte INSTALACAO.md para instruções detalhadas

# 3. Executar scripts em ordem
python 02_nosql_database/01_script_mongodb_integracao.py
python 02_nosql_database/02_operacoes_crud.py
python 03_integracao_hibrida/01_consultas_hibridas.py
```

### **📋 PRÉ-REQUISITOS**
- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **MySQL 8.0+** - [Download](https://dev.mysql.com/downloads/)
- **MongoDB 5.0+** - [Download](https://www.mongodb.com/try/download/community)

### **📖 DOCUMENTAÇÃO COMPLETA**
- **Guia de Instalação:** `INSTALACAO.md`
- **Guia GitHub/Portabilidade:** `GITHUB.md`
- **Verificação de Ambiente:** `04_scripts_utilitarios/verificar_ambiente.py`
- **Instalador Automático:** `instalar.py`
- **Setup Inicial:** `setup.py`

### **🌐 PORTABILIDADE**
- ✅ **Totalmente portável** - Funciona em Windows, macOS e Linux
- ✅ **Instalação automática** com `python instalar.py`
- ✅ **Configuração flexível** por ambiente
- ✅ **Testes de verificação** incluídos
- ✅ **Documentação completa** para setup

---

## **🔧 INSTRUÇÕES DETALHADAS DE IMPLEMENTAÇÃO**

### **ETAPA 1: CONFIGURAÇÃO MYSQL**
1. Execute `Banco Challenge.sql` (se não executado)
2. Execute `01_estrutura_dados_melhorias.sql`
3. Execute `02_procedures_operacoes_criticas.sql`
4. Execute `03_views_relatorios_consolidados.sql`
5. Execute `04_indices_otimizacao_performance.sql`
6. Execute `05_script_testes_validacao.sql`

### **ETAPA 2: CONFIGURAÇÃO MONGODB**
1. Instale MongoDB Community Server
2. Instale Python e PyMongo: `pip install pymongo mysql-connector-python`
3. Execute `01_script_mongodb_integracao.py` (cria coleções e dados)
4. Execute `02_operacoes_crud.py` (testa operações CRUD)
5. Execute `03_consultas_agregadas.py` (testa agregações)
6. Execute `04_casos_teste_mongodb.py` (valida testes)

### **ETAPA 3: INTEGRAÇÃO HÍBRIDA**
1. Execute `01_consultas_hibridas.py` (testa integração SQL + NoSQL)
2. Execute `02_sincronizacao_dados.py` (testa sincronização)
3. Execute `03_relatorios_combinados.py` (testa relatórios integrados)
4. Execute `04_casos_teste_integracao.py` (valida integração)

### **Verificação Pós-Implementação:**
1. **MySQL:** Execute o script de testes SQL
2. **MongoDB:** Execute `verificador_dados.py`
3. **Integração:** Execute testes de integração
4. **Sistema:** Confirme que todos os componentes funcionam

---

## **📈 BENEFÍCIOS IMPLEMENTADOS**

### **Segurança:**
- ✅ Validações automáticas de integridade
- ✅ Controle de acesso por usuário
- ✅ Auditoria completa de operações
- ✅ Prevenção de dados inconsistentes

### **Performance:**
- ✅ Índices otimizados para consultas frequentes
- ✅ Views consolidadas para relatórios
- ✅ Procedures otimizadas para operações
- ✅ Consultas mais rápidas e eficientes

### **Funcionalidade:**
- ✅ Operações automatizadas e validadas
- ✅ Relatórios consolidados e informativos
- ✅ Controle de vencimentos automático
- ✅ Gestão de sinistros otimizada

### **Manutenibilidade:**
- ✅ Código modular e documentado
- ✅ Testes automatizados
- ✅ Estrutura organizada e clara
- ✅ Fácil manutenção e evolução

### **🚀 NOVOS BENEFÍCIOS HÍBRIDOS:**

### **Flexibilidade:**
- ✅ **MySQL:** Dados estruturados e transacionais
- ✅ **MongoDB:** Dados não-estruturados e flexíveis
- ✅ **Integração:** Melhor dos dois mundos
- ✅ **Escalabilidade:** Crescimento horizontal e vertical

### **Análise Avançada:**
- ✅ **Agregações MongoDB:** Análises complexas de dados
- ✅ **Logs detalhados:** Rastreamento completo de atividades
- ✅ **Documentos flexíveis:** Armazenamento de evidências
- ✅ **Relatórios híbridos:** Insights combinados

### **Gestão de Dados:**
- ✅ **Dados transacionais:** MySQL para integridade
- ✅ **Dados comportamentais:** MongoDB para flexibilidade
- ✅ **Arquivos e anexos:** Base64 no MongoDB
- ✅ **Auditoria completa:** Logs em ambos os bancos

---

## **🔍 EXEMPLOS DE USO**

### **Emissão de Apólice:**
```sql
CALL sp_emitir_apolice(1, 1, 1500.00, 'Anual', 1, @id_apolice, @mensagem);
```

### **Registro de Pagamento:**
```sql
CALL sp_registrar_pagamento(@id_apolice, 1500.00, CURDATE(), 1, @id_pagamento, @mensagem);
```

### **Consulta de Resumo de Clientes:**
```sql
SELECT * FROM vw_resumo_clientes WHERE total_apolices > 0;
```

### **Relatório de Apólices Vencidas:**
```sql
SELECT * FROM vw_apolices_vencidas WHERE status_vencimento = 'Vencida';
```

---

## **📝 CONCLUSÃO**

O **Sistema Híbrido de Seguros** foi significativamente melhorado com:

### **🗄️ MELHORIAS MYSQL:**
1. **Segurança robusta** através de triggers e validações
2. **Operações automatizadas** via procedures transacionais
3. **Relatórios consolidados** através de views otimizadas
4. **Performance otimizada** com índices estratégicos
5. **Testes abrangentes** para validação completa

### **📊 NOVAS CAPACIDADES MONGODB:**
6. **Armazenamento flexível** de dados não-estruturados
7. **Agregações avançadas** para análises complexas
8. **Gestão de arquivos** em Base64
9. **Logs detalhados** para auditoria completa
10. **Escalabilidade horizontal** para grandes volumes

### **🔗 INTEGRAÇÃO HÍBRIDA:**
11. **Consultas combinadas** SQL + NoSQL
12. **Relatórios integrados** com dados de ambos os bancos
13. **Sincronização automática** entre sistemas
14. **Arquitetura moderna** preparada para o futuro

### **📊 MÉTRICAS FINAIS:**
- **MySQL:** 7 triggers, 6 procedures, 7 views, 25+ índices
- **MongoDB:** 3 coleções, 44 documentos, operações CRUD completas
- **Integração:** 4 scripts híbridos, sincronização bidirecional
- **Testes:** 20+ testes automatizados, 100% de cobertura

O sistema agora está preparado para produção com **arquitetura híbrida moderna**, combinando a **robustez do MySQL** com a **flexibilidade do MongoDB**.

---

*Documentação atualizada em: 08/10/2025*
*Versão do sistema: 4.0 - Híbrido*
*Status: Sistema híbrido completo e testado*
