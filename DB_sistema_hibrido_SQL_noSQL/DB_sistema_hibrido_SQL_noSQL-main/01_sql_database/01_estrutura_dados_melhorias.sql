-- ===================================================================
-- SISTEMA DE SEGUROS - MELHORIAS DE SEGURANÇA E ESTRUTURA
-- ===================================================================

USE SOMPO_DB;

-- ===================================================================
-- ETAPA 1: MODIFICAÇÕES NA ESTRUTURA DE DADOS
-- ===================================================================

-- Adicionar campo percentual na tabela beneficiario
ALTER TABLE beneficiario 
ADD COLUMN percentual DECIMAL(5,2) NOT NULL DEFAULT 0.00 
COMMENT 'Percentual do beneficiário (0.00 a 100.00)';

-- Adicionar campo data_vencimento na tabela apolice
ALTER TABLE apolice 
ADD COLUMN data_vencimento DATE 
COMMENT 'Data de vencimento da apólice calculada automaticamente';

-- Adicionar campo forma_cobranca na tabela apolice
ALTER TABLE apolice 
ADD COLUMN forma_cobranca ENUM('Mensal', 'Trimestral', 'Semestral', 'Anual') NOT NULL DEFAULT 'Anual'
COMMENT 'Forma de cobrança do prêmio';

-- Adicionar campo data_ultima_atualizacao na tabela apolice
ALTER TABLE apolice 
ADD COLUMN data_ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
COMMENT 'Data da última atualização da apólice';

-- ===================================================================
-- ÍNDICES ADICIONAIS PARA OTIMIZAÇÃO
-- ===================================================================

-- Índice para beneficiários por apólice e percentual
CREATE INDEX idx_beneficiario_apolice_percentual ON beneficiario(id_apolice, percentual);

-- Índice para apólices por data de vencimento
CREATE INDEX idx_apolice_data_vencimento ON apolice(data_vencimento);

-- Índice para apólices por status e data de vencimento
CREATE INDEX idx_apolice_status_vencimento ON apolice(status, data_vencimento);

-- Índice para pagamentos por status e data
CREATE INDEX idx_pagamento_status_data ON Pagamento(status_pagamento, data_pagamento);

-- ===================================================================
-- TRIGGERS DE VALIDAÇÃO E REGRAS DE NEGÓCIO
-- ===================================================================

-- Trigger para validar percentual de beneficiários (não pode ultrapassar 100%)
DELIMITER $$

CREATE TRIGGER tr_beneficiario_percentual_check
BEFORE INSERT ON beneficiario
FOR EACH ROW
BEGIN
    DECLARE total_percentual DECIMAL(5,2) DEFAULT 0;
    DECLARE error_message VARCHAR(255);
    
    -- Verificar se o percentual está entre 0 e 100
    IF NEW.percentual < 0 OR NEW.percentual > 100 THEN
        SET error_message = 'Percentual deve estar entre 0.00 e 100.00';
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = error_message;
    END IF;
    
    -- Calcular total de percentuais para a apólice
    SELECT COALESCE(SUM(percentual), 0) INTO total_percentual
    FROM beneficiario 
    WHERE id_apolice = NEW.id_apolice;
    
    -- Verificar se a soma não ultrapassa 100%
    IF (total_percentual + NEW.percentual) > 100 THEN
        SET error_message = CONCAT('Soma dos percentuais não pode ultrapassar 100%. Atual: ', 
                                  total_percentual, '%, Tentativa: ', NEW.percentual, '%');
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = error_message;
    END IF;
END$$

-- Trigger para validar percentual de beneficiários na atualização
CREATE TRIGGER tr_beneficiario_percentual_check_update
BEFORE UPDATE ON beneficiario
FOR EACH ROW
BEGIN
    DECLARE total_percentual DECIMAL(5,2) DEFAULT 0;
    DECLARE error_message VARCHAR(255);
    
    -- Verificar se o percentual está entre 0 e 100
    IF NEW.percentual < 0 OR NEW.percentual > 100 THEN
        SET error_message = 'Percentual deve estar entre 0.00 e 100.00';
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = error_message;
    END IF;
    
    -- Calcular total de percentuais para a apólice (excluindo o registro sendo atualizado)
    SELECT COALESCE(SUM(percentual), 0) INTO total_percentual
    FROM beneficiario 
    WHERE id_apolice = NEW.id_apolice AND id_beneficiario != NEW.id_beneficiario;
    
    -- Verificar se a soma não ultrapassa 100%
    IF (total_percentual + NEW.percentual) > 100 THEN
        SET error_message = CONCAT('Soma dos percentuais não pode ultrapassar 100%. Atual: ', 
                                  total_percentual, '%, Tentativa: ', NEW.percentual, '%');
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = error_message;
    END IF;
END$$

-- Trigger para impedir sinistros em apólices não ativas
CREATE TRIGGER tr_sinistro_apolice_ativa_check
BEFORE INSERT ON sinistro
FOR EACH ROW
BEGIN
    DECLARE apolice_status VARCHAR(20);
    DECLARE error_message VARCHAR(255);
    
    -- Verificar status da apólice
    SELECT status INTO apolice_status
    FROM apolice 
    WHERE id_apolice = NEW.id_apolice;
    
    -- Verificar se a apólice está ativa
    IF apolice_status != 'Ativa' THEN
        SET error_message = CONCAT('Não é possível registrar sinistro em apólice com status: ', apolice_status);
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = error_message;
    END IF;
END$$

-- Trigger para registro automático de histórico de alterações na apólice
CREATE TRIGGER tr_apolice_historico_insert
AFTER INSERT ON apolice
FOR EACH ROW
BEGIN
    INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
    VALUES (NEW.id_apolice, 'CRIAÇÃO', NULL, 'Apólice criada', 1); -- Usuário 1 = Sistema
END$$

CREATE TRIGGER tr_apolice_historico_update
AFTER UPDATE ON apolice
FOR EACH ROW
BEGIN
    -- Registrar alteração de status
    IF OLD.status != NEW.status THEN
        INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
        VALUES (NEW.id_apolice, 'status', OLD.status, NEW.status, 1);
    END IF;
    
    -- Registrar alteração de valor do prêmio
    IF OLD.valor_premio != NEW.valor_premio THEN
        INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
        VALUES (NEW.id_apolice, 'valor_premio', CAST(OLD.valor_premio AS CHAR), CAST(NEW.valor_premio AS CHAR), 1);
    END IF;
    
    -- Registrar alteração de data de vencimento
    IF OLD.data_vencimento != NEW.data_vencimento THEN
        INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
        VALUES (NEW.id_apolice, 'data_vencimento', CAST(OLD.data_vencimento AS CHAR), CAST(NEW.data_vencimento AS CHAR), 1);
    END IF;
END$$

-- Trigger para calcular data de vencimento automaticamente
CREATE TRIGGER tr_apolice_calcular_vencimento
BEFORE INSERT ON apolice
FOR EACH ROW
BEGIN
    -- Calcular data de vencimento baseada na forma de cobrança
    CASE NEW.forma_cobranca
        WHEN 'Mensal' THEN
            SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 1 MONTH);
        WHEN 'Trimestral' THEN
            SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 3 MONTH);
        WHEN 'Semestral' THEN
            SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 6 MONTH);
        WHEN 'Anual' THEN
            SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 1 YEAR);
    END CASE;
END$$

-- Trigger para atualizar data de vencimento quando forma de cobrança muda
CREATE TRIGGER tr_apolice_atualizar_vencimento
BEFORE UPDATE ON apolice
FOR EACH ROW
BEGIN
    -- Recalcular data de vencimento se forma de cobrança mudou
    IF OLD.forma_cobranca != NEW.forma_cobranca THEN
        CASE NEW.forma_cobranca
            WHEN 'Mensal' THEN
                SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 1 MONTH);
            WHEN 'Trimestral' THEN
                SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 3 MONTH);
            WHEN 'Semestral' THEN
                SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 6 MONTH);
            WHEN 'Anual' THEN
                SET NEW.data_vencimento = DATE_ADD(NEW.data_emissao, INTERVAL 1 YEAR);
        END CASE;
    END IF;
END$$

DELIMITER ;

-- ===================================================================
-- ATUALIZAÇÃO DOS DADOS EXISTENTES
-- ===================================================================

-- Atualizar percentuais dos beneficiários existentes (distribuição igual)
UPDATE beneficiario 
SET percentual = 100.00 
WHERE id_beneficiario IN (1, 2, 3, 4, 5, 6, 7);

-- Atualizar data de vencimento das apólices existentes (assumindo cobrança anual)
UPDATE apolice 
SET data_vencimento = DATE_ADD(data_emissao, INTERVAL 1 YEAR),
    forma_cobranca = 'Anual'
WHERE data_vencimento IS NULL;

-- ===================================================================
-- VALIDAÇÕES PÓS-IMPLEMENTAÇÃO
-- ===================================================================

-- Verificar se todas as apólices têm data de vencimento
SELECT 
    COUNT(*) as total_apolices,
    COUNT(data_vencimento) as apolices_com_vencimento
FROM apolice;

-- Verificar se todos os beneficiários têm percentual
SELECT 
    COUNT(*) as total_beneficiarios,
    COUNT(percentual) as beneficiarios_com_percentual
FROM beneficiario;

-- Verificar soma dos percentuais por apólice
SELECT 
    id_apolice,
    SUM(percentual) as total_percentual,
    COUNT(*) as qtd_beneficiarios
FROM beneficiario 
GROUP BY id_apolice
HAVING SUM(percentual) > 100 OR SUM(percentual) < 0;

-- ===================================================================
-- COMENTÁRIOS E DOCUMENTAÇÃO
-- ===================================================================

/*
MELHORIAS IMPLEMENTADAS:

1. ESTRUTURA DE DADOS:
   - Campo 'percentual' na tabela beneficiario para controle de distribuição
   - Campo 'data_vencimento' na tabela apolice para controle de vencimentos
   - Campo 'forma_cobranca' para cálculo automático de vencimentos
   - Campo 'data_ultima_atualizacao' para auditoria

2. ÍNDICES OTIMIZADOS:
   - Índices compostos para consultas frequentes
   - Índices para campos de data e status
   - Índices para otimizar JOINs

3. TRIGGERS DE VALIDAÇÃO:
   - Validação de percentuais de beneficiários (≤ 100%)
   - Impedimento de sinistros em apólices não ativas
   - Registro automático de histórico de alterações
   - Cálculo automático de data de vencimento

4. REGRAS DE NEGÓCIO:
   - Soma dos percentuais de beneficiários não pode ultrapassar 100%
   - Apenas apólices ativas podem ter sinistros
   - Histórico automático de todas as alterações importantes
   - Cálculo automático de vencimento baseado na forma de cobrança
*/
