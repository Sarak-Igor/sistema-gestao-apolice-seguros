-- ===================================================================
-- SISTEMA DE SEGUROS - ÍNDICES DE OTIMIZAÇÃO DE PERFORMANCE
-- ===================================================================

USE SOMPO_DB;

-- ===================================================================
-- ÍNDICES COMPOSTOS PARA CONSULTAS FREQUENTES
-- ===================================================================

-- Índice para consultas de apólices por cliente e status (já existe)
-- CREATE INDEX idx_apolice_cliente_status_vencimento 
-- ON apolice(id_cliente, status, data_vencimento);

-- Índice para consultas de sinistros por apólice e status (já existe)
-- CREATE INDEX idx_sinistro_apolice_status_data 
-- ON sinistro(id_apolice, status, data_ocorrencia);

-- Índice para consultas de pagamentos por apólice e status (já existe)
-- CREATE INDEX idx_pagamento_apolice_status_data 
-- ON Pagamento(id_apolice, status_pagamento, data_pagamento);

-- Índice para consultas de beneficiários por apólice e percentual (já existe)
-- CREATE INDEX idx_beneficiario_apolice_percentual_nome 
-- ON beneficiario(id_apolice, percentual, nome);

-- Índice para consultas de auditoria por usuário e data (já existe)
-- CREATE INDEX idx_log_auditoria_usuario_data_operacao 
-- ON Log_Auditoria(id_usuario_responsavel, data_hora, operacao);

-- Índice para consultas de histórico por apólice e data (já existe)
-- CREATE INDEX idx_historico_apolice_data_campo 
-- ON Historico_Apolice(id_apolice, data_modificacao, campo_modificado);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE DATA E STATUS
-- ===================================================================

-- Índice para consultas por data de emissão de apólices
CREATE INDEX idx_apolice_data_emissao_status 
ON apolice(data_emissao, status);

-- Índice para consultas por data de vencimento
CREATE INDEX idx_apolice_data_vencimento_status 
ON apolice(data_vencimento, status);

-- Índice para consultas por data de ocorrência de sinistros
CREATE INDEX idx_sinistro_data_ocorrencia_status 
ON sinistro(data_ocorrencia, status);

-- Índice para consultas por data de pagamento
CREATE INDEX idx_pagamento_data_pagamento_status 
ON Pagamento(data_pagamento, status_pagamento);

-- Índice para consultas por data de nascimento de clientes
CREATE INDEX idx_cliente_data_nascimento 
ON cliente(data_nasc);

-- ===================================================================
-- ÍNDICES PARA OTIMIZAR JOINS COMPLEXOS
-- ===================================================================

-- Índice para JOIN entre apólice e seguro (já existe)
-- CREATE INDEX idx_apolice_seguro_status 
-- ON apolice(id_seguro, status);

-- Índice para JOIN entre sinistro e apólice com status (já existe)
-- CREATE INDEX idx_sinistro_apolice_status_data 
-- ON sinistro(id_apolice, status, data_ocorrencia);

-- Índice para JOIN entre pagamento e apólice (já existe)
-- CREATE INDEX idx_pagamento_apolice_data_status 
-- ON Pagamento(id_apolice, data_pagamento, status_pagamento);

-- Índice para JOIN entre beneficiário e apólice (já existe)
-- CREATE INDEX idx_beneficiario_apolice_cpf 
-- ON beneficiario(id_apolice, cpf);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE AUDITORIA E CONTROLE
-- ===================================================================

-- Índice para consultas de auditoria por tabela afetada
CREATE INDEX idx_log_auditoria_tabela_data 
ON Log_Auditoria(tabela_afetada, data_hora);

-- Índice para consultas de histórico por campo modificado
CREATE INDEX idx_historico_campo_data 
ON Historico_Apolice(campo_modificado, data_modificacao);

-- Índice para consultas de usuários ativos
CREATE INDEX idx_usuario_ativo_perfil 
ON Usuario(ativo, perfil_acesso);

-- Índice para consultas de apólices por forma de cobrança
CREATE INDEX idx_apolice_forma_cobranca_status 
ON apolice(forma_cobranca, status);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE BUSCA E FILTROS
-- ===================================================================

-- Índice para busca por nome de cliente
CREATE INDEX idx_cliente_nome_cpf 
ON cliente(nome, cpf);

-- Índice para busca por email de cliente
CREATE INDEX idx_cliente_email_telefone 
ON cliente(email, telefone);

-- Índice para busca por CPF de beneficiário
CREATE INDEX idx_beneficiario_cpf_nome 
ON beneficiario(cpf, nome);

-- Índice para busca por login de usuário
CREATE INDEX idx_usuario_login_email 
ON Usuario(login, email);

-- ===================================================================
-- ÍNDICES PARA CONSULTAS ANALÍTICAS
-- ===================================================================

-- Índice para agregações por tipo de seguro
CREATE INDEX idx_apolice_seguro_status_data 
ON apolice(id_seguro, status, data_emissao);

-- Índice para agregações por cliente
CREATE INDEX idx_apolice_cliente_data_status 
ON apolice(id_cliente, data_emissao, status);

-- Índice para agregações por período
CREATE INDEX idx_apolice_data_emissao_status_seguro 
ON apolice(data_emissao, status, id_seguro);

-- Índice para agregações de sinistros por período
CREATE INDEX idx_sinistro_data_ocorrencia_status_apolice 
ON sinistro(data_ocorrencia, status, id_apolice);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE TEXTO (FULLTEXT)
-- ===================================================================

-- Índice FULLTEXT para busca em descrição de sinistros
ALTER TABLE sinistro ADD FULLTEXT(descricao);

-- Índice FULLTEXT para busca em observações de auditoria
ALTER TABLE Log_Auditoria ADD FULLTEXT(observacoes);

-- Índice FULLTEXT para busca em detalhes específicos de seguros
ALTER TABLE seguro ADD FULLTEXT(detalhes_especificos);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE VALOR MONETÁRIO
-- ===================================================================

-- Índice para consultas por faixa de valor segurado
CREATE INDEX idx_seguro_valor_segurado_tipo 
ON seguro(valor_segurado, tipo_seguro);

-- Índice para consultas por faixa de valor de prêmio
CREATE INDEX idx_apolice_valor_premio_status 
ON apolice(valor_premio, status);

-- Índice para consultas por faixa de valor pago
CREATE INDEX idx_pagamento_valor_pago_status 
ON Pagamento(valor_pago, status_pagamento);

-- ===================================================================
-- ÍNDICES PARA CAMPOS DE PERCENTUAL
-- ===================================================================

-- Índice para consultas por faixa de percentual de beneficiários
CREATE INDEX idx_beneficiario_percentual_apolice 
ON beneficiario(percentual, id_apolice);

-- ===================================================================
-- ANÁLISE DE PERFORMANCE DOS ÍNDICES
-- ===================================================================

-- Consulta para verificar índices criados
SELECT 
    TABLE_NAME,
    INDEX_NAME,
    COLUMN_NAME,
    SEQ_IN_INDEX,
    NON_UNIQUE,
    INDEX_TYPE
FROM INFORMATION_SCHEMA.STATISTICS 
WHERE TABLE_SCHEMA = 'SOMPO_DB'
    AND INDEX_NAME NOT LIKE 'PRIMARY'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;

-- Consulta para verificar tamanho dos índices
SELECT 
    TABLE_NAME,
    INDEX_NAME,
    ROUND(STAT_VALUE * @@innodb_page_size / 1024 / 1024, 2) AS 'Size (MB)'
FROM INFORMATION_SCHEMA.INNODB_SYS_TABLESTATS 
WHERE TABLE_SCHEMA = 'SOMPO_DB'
ORDER BY STAT_VALUE DESC;

-- ===================================================================
-- COMENTÁRIOS E DOCUMENTAÇÃO DOS ÍNDICES
-- ===================================================================

/*
ÍNDICES IMPLEMENTADOS:

1. ÍNDICES COMPOSTOS:
   - Otimizam consultas com múltiplas condições
   - Reduzem tempo de busca em JOINs complexos
   - Melhoram performance de ORDER BY e GROUP BY

2. ÍNDICES DE DATA E STATUS:
   - Aceleram consultas por período
   - Otimizam filtros por status
   - Melhoram performance de relatórios temporais

3. ÍNDICES PARA JOINS:
   - Otimizam relacionamentos entre tabelas
   - Reduzem tempo de execução de consultas complexas
   - Melhoram performance de agregações

4. ÍNDICES DE AUDITORIA:
   - Aceleram consultas de log e histórico
   - Otimizam relatórios de auditoria
   - Melhoram performance de rastreamento

5. ÍNDICES DE BUSCA:
   - Otimizam consultas por nome, CPF, email
   - Melhoram performance de filtros de texto
   - Aceleram buscas de usuários e clientes

6. ÍNDICES ANALÍTICOS:
   - Otimizam consultas de relatórios
   - Melhoram performance de agregações
   - Aceleram análises por período e categoria

7. ÍNDICES FULLTEXT:
   - Otimizam buscas em campos de texto
   - Melhoram performance de pesquisas
   - Aceleram consultas de descrições

8. ÍNDICES MONETÁRIOS:
   - Otimizam consultas por faixa de valor
   - Melhoram performance de relatórios financeiros
   - Aceleram análises de receita e pagamentos

CARACTERÍSTICAS DOS ÍNDICES:
- Cobertura completa das consultas frequentes
- Otimização para JOINs complexos
- Suporte a consultas analíticas
- Melhoria significativa de performance
- Compatibilidade com views implementadas
- Suporte a consultas de auditoria
- Otimização para relatórios temporais
- Melhoria na performance de buscas
*/
