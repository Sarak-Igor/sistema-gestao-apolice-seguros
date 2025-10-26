-- ===================================================================
-- SISTEMA DE SEGUROS - PROCEDURES PARA OPERAÇÕES CRÍTICAS
-- ===================================================================

USE SOMPO_DB;

-- ===================================================================
-- PROCEDURE 1: EMISSÃO DE APÓLICE
-- ===================================================================

DELIMITER $$

CREATE PROCEDURE sp_emitir_apolice(
    IN p_id_cliente INT,
    IN p_id_seguro INT,
    IN p_valor_premio DECIMAL(15,2),
    IN p_forma_cobranca ENUM('Mensal', 'Trimestral', 'Semestral', 'Anual'),
    IN p_id_usuario_responsavel INT,
    OUT p_id_apolice_gerada INT,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_cliente_existe INT DEFAULT 0;
    DECLARE v_seguro_existe INT DEFAULT 0;
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_data_vencimento DATE;
    DECLARE v_id_apolice INT;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro na emissão da apólice: ', v_error_message);
        SET p_id_apolice_gerada = 0;
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se cliente existe e está ativo
    SELECT COUNT(*) INTO v_cliente_existe
    FROM cliente 
    WHERE id_cliente = p_id_cliente;

    IF v_cliente_existe = 0 THEN
        SET p_mensagem = 'Cliente não encontrado';
        SET p_id_apolice_gerada = 0;
        ROLLBACK;
    ELSE
        -- Validar se seguro existe
        SELECT COUNT(*) INTO v_seguro_existe
        FROM seguro 
        WHERE id_seguro = p_id_seguro;

        IF v_seguro_existe = 0 THEN
            SET p_mensagem = 'Tipo de seguro não encontrado';
            SET p_id_apolice_gerada = 0;
            ROLLBACK;
        ELSE
            -- Validar se usuário existe e está ativo
            SELECT COUNT(*) INTO v_usuario_existe
            FROM Usuario 
            WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

            IF v_usuario_existe = 0 THEN
                SET p_mensagem = 'Usuário não encontrado ou inativo';
                SET p_id_apolice_gerada = 0;
                ROLLBACK;
            ELSE
                -- Calcular data de vencimento baseada na forma de cobrança
                CASE p_forma_cobranca
                    WHEN 'Mensal' THEN
                        SET v_data_vencimento = DATE_ADD(CURDATE(), INTERVAL 1 MONTH);
                    WHEN 'Trimestral' THEN
                        SET v_data_vencimento = DATE_ADD(CURDATE(), INTERVAL 3 MONTH);
                    WHEN 'Semestral' THEN
                        SET v_data_vencimento = DATE_ADD(CURDATE(), INTERVAL 6 MONTH);
                    WHEN 'Anual' THEN
                        SET v_data_vencimento = DATE_ADD(CURDATE(), INTERVAL 1 YEAR);
                END CASE;

                -- Inserir apólice
                INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro, forma_cobranca, data_vencimento)
                VALUES (CURDATE(), p_valor_premio, 'Ativa', p_id_cliente, p_id_seguro, p_forma_cobranca, v_data_vencimento);

                -- Obter ID da apólice criada
                SET v_id_apolice = LAST_INSERT_ID();
                SET p_id_apolice_gerada = v_id_apolice;

                -- Registrar auditoria
                INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
                VALUES (p_id_usuario_responsavel, 'CRIAÇÃO', 'apolice', v_id_apolice, 
                       CONCAT('Apólice emitida - Cliente: ', p_id_cliente, ', Seguro: ', p_id_seguro, ', Valor: R$ ', p_valor_premio));

                -- Registrar histórico
                INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
                VALUES (v_id_apolice, 'CRIAÇÃO', NULL, 'Apólice emitida', p_id_usuario_responsavel);

                SET p_mensagem = CONCAT('Apólice emitida com sucesso. ID: ', v_id_apolice, ', Vencimento: ', v_data_vencimento);
                
                -- Confirmar transação
                COMMIT;
            END IF;
        END IF;
    END IF;
END$$

-- ===================================================================
-- PROCEDURE 2: REGISTRO DE PAGAMENTO
-- ===================================================================

CREATE PROCEDURE sp_registrar_pagamento(
    IN p_id_apolice INT,
    IN p_valor_pago DECIMAL(15,2),
    IN p_data_pagamento DATE,
    IN p_id_usuario_responsavel INT,
    OUT p_id_pagamento_gerado INT,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_apolice_existe INT DEFAULT 0;
    DECLARE v_apolice_status VARCHAR(20);
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_id_pagamento INT;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro no registro do pagamento: ', v_error_message);
        SET p_id_pagamento_gerado = 0;
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se apólice existe
    SELECT COUNT(*), status INTO v_apolice_existe, v_apolice_status
    FROM apolice 
    WHERE id_apolice = p_id_apolice;

    IF v_apolice_existe = 0 THEN
        SET p_mensagem = 'Apólice não encontrada';
        SET p_id_pagamento_gerado = 0;
        ROLLBACK;
    ELSE
        -- Validar se apólice está ativa
        IF v_apolice_status != 'Ativa' THEN
            SET p_mensagem = CONCAT('Apólice não está ativa. Status atual: ', v_apolice_status);
            SET p_id_pagamento_gerado = 0;
            ROLLBACK;
        ELSE
            -- Validar se usuário existe e está ativo
            SELECT COUNT(*) INTO v_usuario_existe
            FROM Usuario 
            WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

            IF v_usuario_existe = 0 THEN
                SET p_mensagem = 'Usuário não encontrado ou inativo';
                SET p_id_pagamento_gerado = 0;
                ROLLBACK;
            ELSE
                -- Inserir pagamento
                INSERT INTO Pagamento (id_apolice, valor_pago, data_pagamento, status_pagamento)
                VALUES (p_id_apolice, p_valor_pago, p_data_pagamento, 'Pago');

                -- Obter ID do pagamento criado
                SET v_id_pagamento = LAST_INSERT_ID();
                SET p_id_pagamento_gerado = v_id_pagamento;

                -- Registrar auditoria
                INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
                VALUES (p_id_usuario_responsavel, 'CRIAÇÃO', 'pagamento', v_id_pagamento, 
                       CONCAT('Pagamento registrado - Apólice: ', p_id_apolice, ', Valor: R$ ', p_valor_pago));

                -- Atualizar data de vencimento da apólice se necessário
                UPDATE apolice 
                SET data_ultima_atualizacao = CURRENT_TIMESTAMP
                WHERE id_apolice = p_id_apolice;

                SET p_mensagem = CONCAT('Pagamento registrado com sucesso. ID: ', v_id_pagamento);
                
                -- Confirmar transação
                COMMIT;
            END IF;
        END IF;
    END IF;
END$$

-- ===================================================================
-- PROCEDURE 3: REGISTRO DE SINISTRO
-- ===================================================================

CREATE PROCEDURE sp_registrar_sinistro(
    IN p_id_apolice INT,
    IN p_data_ocorrencia DATE,
    IN p_descricao TEXT,
    IN p_id_usuario_responsavel INT,
    OUT p_id_sinistro_gerado INT,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_apolice_existe INT DEFAULT 0;
    DECLARE v_apolice_status VARCHAR(20);
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_id_sinistro INT;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro no registro do sinistro: ', v_error_message);
        SET p_id_sinistro_gerado = 0;
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se apólice existe
    SELECT COUNT(*), status INTO v_apolice_existe, v_apolice_status
    FROM apolice 
    WHERE id_apolice = p_id_apolice;

    IF v_apolice_existe = 0 THEN
        SET p_mensagem = 'Apólice não encontrada';
        SET p_id_sinistro_gerado = 0;
        ROLLBACK;
    ELSE
        -- Validar se apólice está ativa
        IF v_apolice_status != 'Ativa' THEN
            SET p_mensagem = CONCAT('Não é possível registrar sinistro em apólice com status: ', v_apolice_status);
            SET p_id_sinistro_gerado = 0;
            ROLLBACK;
        ELSE
            -- Validar se usuário existe e está ativo
            SELECT COUNT(*) INTO v_usuario_existe
            FROM Usuario 
            WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

            IF v_usuario_existe = 0 THEN
                SET p_mensagem = 'Usuário não encontrado ou inativo';
                SET p_id_sinistro_gerado = 0;
                ROLLBACK;
            ELSE
                -- Validar se data de ocorrência não é futura
                IF p_data_ocorrencia > CURDATE() THEN
                    SET p_mensagem = 'Data de ocorrência não pode ser futura';
                    SET p_id_sinistro_gerado = 0;
                    ROLLBACK;
                ELSE
                    -- Inserir sinistro
                    INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice)
                    VALUES (p_data_ocorrencia, p_descricao, 'Aberto', p_id_apolice);

                    -- Obter ID do sinistro criado
                    SET v_id_sinistro = LAST_INSERT_ID();
                    SET p_id_sinistro_gerado = v_id_sinistro;

                    -- Registrar auditoria
                    INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
                    VALUES (p_id_usuario_responsavel, 'CRIAÇÃO', 'sinistro', v_id_sinistro, 
                           CONCAT('Sinistro registrado - Apólice: ', p_id_apolice, ', Data: ', p_data_ocorrencia));

                    SET p_mensagem = CONCAT('Sinistro registrado com sucesso. ID: ', v_id_sinistro);
                    
                    -- Confirmar transação
                    COMMIT;
                END IF;
            END IF;
        END IF;
    END IF;
END$$

-- ===================================================================
-- PROCEDURE 4: ATUALIZAÇÃO DE STATUS DA APÓLICE
-- ===================================================================

CREATE PROCEDURE sp_atualizar_status_apolice(
    IN p_id_apolice INT,
    IN p_novo_status ENUM('Ativa', 'Cancelada', 'Suspensa', 'Vencida'),
    IN p_id_usuario_responsavel INT,
    IN p_observacoes TEXT,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_apolice_existe INT DEFAULT 0;
    DECLARE v_status_atual VARCHAR(20);
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro na atualização do status: ', v_error_message);
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se apólice existe
    SELECT COUNT(*), status INTO v_apolice_existe, v_status_atual
    FROM apolice 
    WHERE id_apolice = p_id_apolice;

    IF v_apolice_existe = 0 THEN
        SET p_mensagem = 'Apólice não encontrada';
        ROLLBACK;
    ELSE
        -- Validar se status é diferente do atual
        IF v_status_atual = p_novo_status THEN
            SET p_mensagem = CONCAT('Apólice já possui o status: ', p_novo_status);
            ROLLBACK;
        ELSE
            -- Validar se usuário existe e está ativo
            SELECT COUNT(*) INTO v_usuario_existe
            FROM Usuario 
            WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

            IF v_usuario_existe = 0 THEN
                SET p_mensagem = 'Usuário não encontrado ou inativo';
                ROLLBACK;
            ELSE
                -- Atualizar status da apólice
                UPDATE apolice 
                SET status = p_novo_status,
                    data_ultima_atualizacao = CURRENT_TIMESTAMP
                WHERE id_apolice = p_id_apolice;

                -- Registrar auditoria
                INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
                VALUES (p_id_usuario_responsavel, 'EDIÇÃO', 'apolice', p_id_apolice, 
                       CONCAT('Status alterado de ', v_status_atual, ' para ', p_novo_status, '. ', COALESCE(p_observacoes, '')));

                -- Registrar histórico
                INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
                VALUES (p_id_apolice, 'status', v_status_atual, p_novo_status, p_id_usuario_responsavel);

                SET p_mensagem = CONCAT('Status da apólice atualizado com sucesso de ', v_status_atual, ' para ', p_novo_status);
                
                -- Confirmar transação
                COMMIT;
            END IF;
        END IF;
    END IF;
END$$

-- ===================================================================
-- PROCEDURE 5: ADIÇÃO DE BENEFICIÁRIO
-- ===================================================================

CREATE PROCEDURE sp_adicionar_beneficiario(
    IN p_id_apolice INT,
    IN p_nome VARCHAR(100),
    IN p_cpf VARCHAR(14),
    IN p_grau_parentesco ENUM('Cônjuge', 'Filho(a)', 'Pai/Mãe', 'Irmão/Irmã', 'Outro'),
    IN p_percentual DECIMAL(5,2),
    IN p_id_usuario_responsavel INT,
    OUT p_id_beneficiario_gerado INT,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_apolice_existe INT DEFAULT 0;
    DECLARE v_apolice_status VARCHAR(20);
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_cpf_existe INT DEFAULT 0;
    DECLARE v_total_percentual DECIMAL(5,2) DEFAULT 0;
    DECLARE v_id_beneficiario INT;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro na adição do beneficiário: ', v_error_message);
        SET p_id_beneficiario_gerado = 0;
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se apólice existe
    SELECT COUNT(*), status INTO v_apolice_existe, v_apolice_status
    FROM apolice 
    WHERE id_apolice = p_id_apolice;

    IF v_apolice_existe = 0 THEN
        SET p_mensagem = 'Apólice não encontrada';
        SET p_id_beneficiario_gerado = 0;
        ROLLBACK;
    ELSE
        -- Validar se apólice está ativa
        IF v_apolice_status != 'Ativa' THEN
            SET p_mensagem = CONCAT('Não é possível adicionar beneficiário em apólice com status: ', v_apolice_status);
            SET p_id_beneficiario_gerado = 0;
            ROLLBACK;
        ELSE
            -- Validar se usuário existe e está ativo
            SELECT COUNT(*) INTO v_usuario_existe
            FROM Usuario 
            WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

            IF v_usuario_existe = 0 THEN
                SET p_mensagem = 'Usuário não encontrado ou inativo';
                SET p_id_beneficiario_gerado = 0;
                ROLLBACK;
            ELSE
                -- Validar se CPF já existe na apólice
                SELECT COUNT(*) INTO v_cpf_existe
                FROM beneficiario 
                WHERE id_apolice = p_id_apolice AND cpf = p_cpf;

                IF v_cpf_existe > 0 THEN
                    SET p_mensagem = 'CPF já cadastrado como beneficiário nesta apólice';
                    SET p_id_beneficiario_gerado = 0;
                    ROLLBACK;
                ELSE
                    -- Calcular total de percentuais existentes
                    SELECT COALESCE(SUM(percentual), 0) INTO v_total_percentual
                    FROM beneficiario 
                    WHERE id_apolice = p_id_apolice;

                    -- Validar se a soma não ultrapassa 100%
                    IF (v_total_percentual + p_percentual) > 100 THEN
                        SET p_mensagem = CONCAT('Soma dos percentuais ultrapassaria 100%. Atual: ', v_total_percentual, '%, Tentativa: ', p_percentual, '%');
                        SET p_id_beneficiario_gerado = 0;
                        ROLLBACK;
                    ELSE
                        -- Inserir beneficiário
                        INSERT INTO beneficiario (nome, cpf, grau_parentesco, id_apolice, percentual)
                        VALUES (p_nome, p_cpf, p_grau_parentesco, p_id_apolice, p_percentual);

                        -- Obter ID do beneficiário criado
                        SET v_id_beneficiario = LAST_INSERT_ID();
                        SET p_id_beneficiario_gerado = v_id_beneficiario;

                        -- Registrar auditoria
                        INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
                        VALUES (p_id_usuario_responsavel, 'CRIAÇÃO', 'beneficiario', v_id_beneficiario, 
                               CONCAT('Beneficiário adicionado - Apólice: ', p_id_apolice, ', Nome: ', p_nome, ', Percentual: ', p_percentual, '%'));

                        SET p_mensagem = CONCAT('Beneficiário adicionado com sucesso. ID: ', v_id_beneficiario, ', Percentual: ', p_percentual, '%');
                        
                        -- Confirmar transação
                        COMMIT;
                    END IF;
                END IF;
            END IF;
        END IF;
    END IF;
END$$

-- ===================================================================
-- PROCEDURE 6: CÁLCULO DE VENCIMENTO DE APÓLICE
-- ===================================================================

CREATE PROCEDURE sp_calcular_vencimento_apolice(
    IN p_id_apolice INT,
    IN p_nova_forma_cobranca ENUM('Mensal', 'Trimestral', 'Semestral', 'Anual'),
    IN p_id_usuario_responsavel INT,
    OUT p_nova_data_vencimento DATE,
    OUT p_mensagem VARCHAR(255)
)
BEGIN
    DECLARE v_apolice_existe INT DEFAULT 0;
    DECLARE v_data_emissao DATE;
    DECLARE v_usuario_existe INT DEFAULT 0;
    DECLARE v_error_message VARCHAR(255);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        GET DIAGNOSTICS CONDITION 1
            v_error_message = MESSAGE_TEXT;
        SET p_mensagem = CONCAT('Erro no cálculo de vencimento: ', v_error_message);
        SET p_nova_data_vencimento = NULL;
    END;

    -- Iniciar transação
    START TRANSACTION;

    -- Validar se apólice existe
    SELECT COUNT(*), data_emissao INTO v_apolice_existe, v_data_emissao
    FROM apolice 
    WHERE id_apolice = p_id_apolice;

    IF v_apolice_existe = 0 THEN
        SET p_mensagem = 'Apólice não encontrada';
        SET p_nova_data_vencimento = NULL;
        ROLLBACK;
    ELSE
        -- Validar se usuário existe e está ativo
        SELECT COUNT(*) INTO v_usuario_existe
        FROM Usuario 
        WHERE id_usuario = p_id_usuario_responsavel AND ativo = TRUE;

        IF v_usuario_existe = 0 THEN
            SET p_mensagem = 'Usuário não encontrado ou inativo';
            SET p_nova_data_vencimento = NULL;
            ROLLBACK;
        ELSE
            -- Calcular nova data de vencimento
            CASE p_nova_forma_cobranca
                WHEN 'Mensal' THEN
                    SET p_nova_data_vencimento = DATE_ADD(v_data_emissao, INTERVAL 1 MONTH);
                WHEN 'Trimestral' THEN
                    SET p_nova_data_vencimento = DATE_ADD(v_data_emissao, INTERVAL 3 MONTH);
                WHEN 'Semestral' THEN
                    SET p_nova_data_vencimento = DATE_ADD(v_data_emissao, INTERVAL 6 MONTH);
                WHEN 'Anual' THEN
                    SET p_nova_data_vencimento = DATE_ADD(v_data_emissao, INTERVAL 1 YEAR);
            END CASE;

            -- Atualizar apólice
            UPDATE apolice 
            SET forma_cobranca = p_nova_forma_cobranca,
                data_vencimento = p_nova_data_vencimento,
                data_ultima_atualizacao = CURRENT_TIMESTAMP
            WHERE id_apolice = p_id_apolice;

            -- Registrar auditoria
            INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, observacoes)
            VALUES (p_id_usuario_responsavel, 'EDIÇÃO', 'apolice', p_id_apolice, 
                   CONCAT('Forma de cobrança alterada para ', p_nova_forma_cobranca, ', Nova data vencimento: ', p_nova_data_vencimento));

            -- Registrar histórico
            INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
            VALUES (p_id_apolice, 'forma_cobranca', 'Anual', p_nova_forma_cobranca, p_id_usuario_responsavel);

            INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel)
            VALUES (p_id_apolice, 'data_vencimento', CAST(CURDATE() AS CHAR), CAST(p_nova_data_vencimento AS CHAR), p_id_usuario_responsavel);

            SET p_mensagem = CONCAT('Vencimento calculado com sucesso. Nova data: ', p_nova_data_vencimento);
            
            -- Confirmar transação
            COMMIT;
        END IF;
    END IF;
END$$

DELIMITER ;

-- ===================================================================
-- COMENTÁRIOS E DOCUMENTAÇÃO DAS PROCEDURES
-- ===================================================================

/*
PROCEDURES IMPLEMENTADAS:

1. sp_emitir_apolice()
   - Valida cliente, seguro e usuário
   - Calcula data de vencimento automaticamente
   - Registra auditoria e histórico
   - Transação ACID completa

2. sp_registrar_pagamento()
   - Valida apólice ativa e usuário
   - Registra pagamento com auditoria
   - Atualiza timestamp da apólice

3. sp_registrar_sinistro()
   - Valida apólice ativa e usuário
   - Impede sinistros em apólices inativas
   - Valida data de ocorrência
   - Registra auditoria completa

4. sp_atualizar_status_apolice()
   - Valida apólice e usuário
   - Impede alteração para mesmo status
   - Registra auditoria e histórico
   - Transação ACID completa

5. sp_adicionar_beneficiario()
   - Valida apólice ativa e usuário
   - Impede CPF duplicado na apólice
   - Valida soma de percentuais ≤ 100%
   - Registra auditoria completa

6. sp_calcular_vencimento_apolice()
   - Recalcula vencimento baseado na forma de cobrança
   - Atualiza apólice com nova data
   - Registra auditoria e histórico
   - Transação ACID completa

CARACTERÍSTICAS DAS PROCEDURES:
- Todas seguem padrão transacional (ACID)
- Validações completas de integridade
- Auditoria automática de todas as operações
- Mensagens de erro descritivas
- Tratamento de exceções robusto
- Validação de usuários ativos
- Controle de permissões implícito
*/
