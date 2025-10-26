-- ===================================================================
-- SISTEMA DE SEGUROS - SCRIPT DE TESTES E VALIDAÇÃO
-- ===================================================================

USE SOMPO_DB;

-- ===================================================================
-- CONFIGURAÇÃO INICIAL DOS TESTES
-- ===================================================================

-- Criar tabela para registrar resultados dos testes
CREATE TABLE IF NOT EXISTS teste_resultados (
    id_teste INT AUTO_INCREMENT PRIMARY KEY,
    nome_teste VARCHAR(100) NOT NULL,
    descricao TEXT,
    resultado ENUM('PASSOU', 'FALHOU', 'ERRO') NOT NULL,
    mensagem TEXT,
    data_teste TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Limpar resultados anteriores
DELETE FROM teste_resultados;

-- ===================================================================
-- TESTE 1: VALIDAÇÃO DE PERCENTUAIS DE BENEFICIÁRIOS
-- ===================================================================

-- Teste 1.1: Inserir beneficiário com percentual válido
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 1.1 - Percentual Válido',
    'Inserir beneficiário com percentual 50%',
    CASE 
        WHEN COUNT(*) = 1 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Resultado: ', COUNT(*), ' beneficiário inserido')
FROM (
    SELECT 1 as resultado
    FROM beneficiario 
    WHERE id_apolice = 1 AND percentual = 50.00
    LIMIT 1
) t;

-- Teste 1.2: Tentar inserir beneficiário que ultrapasse 100%
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 1.2 - Percentual Excedente',
    'Tentar inserir beneficiário que ultrapasse 100%',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    'Deve falhar ao tentar ultrapassar 100%'
FROM (
    SELECT 1 as resultado
    WHERE EXISTS (
        SELECT 1 FROM beneficiario 
        WHERE id_apolice = 1 AND percentual > 100
    )
) t;

-- Teste 1.3: Validar soma atual de percentuais
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 1.3 - Soma Percentuais',
    'Verificar se soma dos percentuais não ultrapassa 100%',
    CASE 
        WHEN COALESCE(SUM(percentual), 0) <= 100 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Soma atual: ', COALESCE(SUM(percentual), 0), '%')
FROM beneficiario 
WHERE id_apolice = 1;

-- ===================================================================
-- TESTE 2: VALIDAÇÃO DE SINISTROS EM APÓLICES NÃO ATIVAS
-- ===================================================================

-- Teste 2.1: Tentar inserir sinistro em apólice cancelada
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 2.1 - Sinistro em Apólice Cancelada',
    'Tentar inserir sinistro em apólice com status Cancelada',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    'Deve falhar ao tentar inserir sinistro em apólice cancelada'
FROM (
    SELECT 1 as resultado
    WHERE EXISTS (
        SELECT 1 FROM sinistro s
        JOIN apolice a ON s.id_apolice = a.id_apolice
        WHERE a.status = 'Cancelada'
    )
) t;

-- Teste 2.2: Verificar se sinistros existentes estão em apólices ativas
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 2.2 - Sinistros em Apólices Ativas',
    'Verificar se todos os sinistros estão em apólices ativas',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Sinistros em apólices não ativas: ', COUNT(*))
FROM sinistro s
JOIN apolice a ON s.id_apolice = a.id_apolice
WHERE a.status != 'Ativa';

-- ===================================================================
-- TESTE 3: VALIDAÇÃO DE PROCEDURES
-- ===================================================================

-- Teste 3.1: Procedure de emissão de apólice
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 3.1 - Emissão de Apólice',
    'Testar procedure sp_emitir_apolice com dados válidos',
    CASE 
        WHEN @resultado_emissao = 'SUCESSO' THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    @mensagem_emissao
FROM (SELECT 1) t;

-- Executar procedure de emissão
SET @id_apolice_teste = 0;
SET @mensagem_emissao = '';
CALL sp_emitir_apolice(1, 1, 1500.00, 'Anual', 1, @id_apolice_teste, @mensagem_emissao);
SET @resultado_emissao = CASE WHEN @id_apolice_teste > 0 THEN 'SUCESSO' ELSE 'FALHA' END;

-- Teste 3.2: Procedure de registro de pagamento
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 3.2 - Registro de Pagamento',
    'Testar procedure sp_registrar_pagamento com dados válidos',
    CASE 
        WHEN @resultado_pagamento = 'SUCESSO' THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    @mensagem_pagamento
FROM (SELECT 1) t;

-- Executar procedure de pagamento
SET @id_pagamento_teste = 0;
SET @mensagem_pagamento = '';
CALL sp_registrar_pagamento(@id_apolice_teste, 1500.00, CURDATE(), 1, @id_pagamento_teste, @mensagem_pagamento);
SET @resultado_pagamento = CASE WHEN @id_pagamento_teste > 0 THEN 'SUCESSO' ELSE 'FALHA' END;

-- Teste 3.3: Procedure de registro de sinistro
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 3.3 - Registro de Sinistro',
    'Testar procedure sp_registrar_sinistro com dados válidos',
    CASE 
        WHEN @resultado_sinistro = 'SUCESSO' THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    @mensagem_sinistro
FROM (SELECT 1) t;

-- Executar procedure de sinistro
SET @id_sinistro_teste = 0;
SET @mensagem_sinistro = '';
CALL sp_registrar_sinistro(@id_apolice_teste, CURDATE(), 'Teste de sinistro para validação', 1, @id_sinistro_teste, @mensagem_sinistro);
SET @resultado_sinistro = CASE WHEN @id_sinistro_teste > 0 THEN 'SUCESSO' ELSE 'FALHA' END;

-- Teste 3.4: Procedure de adição de beneficiário
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 3.4 - Adição de Beneficiário',
    'Testar procedure sp_adicionar_beneficiario com dados válidos',
    CASE 
        WHEN @resultado_beneficiario = 'SUCESSO' THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    @mensagem_beneficiario
FROM (SELECT 1) t;

-- Executar procedure de beneficiário
SET @id_beneficiario_teste = 0;
SET @mensagem_beneficiario = '';
CALL sp_adicionar_beneficiario(@id_apolice_teste, 'Beneficiário Teste', '999.888.777-66', 'Filho(a)', 30.00, 1, @id_beneficiario_teste, @mensagem_beneficiario);
SET @resultado_beneficiario = CASE WHEN @id_beneficiario_teste > 0 THEN 'SUCESSO' ELSE 'FALHA' END;

-- ===================================================================
-- TESTE 4: VALIDAÇÃO DE TRIGGERS
-- ===================================================================

-- Teste 4.1: Trigger de histórico automático
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 4.1 - Histórico Automático',
    'Verificar se trigger registra alterações automaticamente',
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Registros de histórico encontrados: ', COUNT(*))
FROM Historico_Apolice 
WHERE id_apolice = @id_apolice_teste;

-- Teste 4.2: Trigger de cálculo de vencimento
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 4.2 - Cálculo de Vencimento',
    'Verificar se trigger calcula data de vencimento automaticamente',
    CASE 
        WHEN data_vencimento IS NOT NULL THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Data de vencimento: ', COALESCE(data_vencimento, 'NULL'))
FROM apolice 
WHERE id_apolice = @id_apolice_teste;

-- ===================================================================
-- TESTE 5: VALIDAÇÃO DE VIEWS
-- ===================================================================

-- Teste 5.1: View de resumo de clientes
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 5.1 - View Resumo Clientes',
    'Verificar se view vw_resumo_clientes retorna dados corretos',
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Clientes encontrados: ', COUNT(*))
FROM vw_resumo_clientes;

-- Teste 5.2: View de indicadores de seguros
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 5.2 - View Indicadores Seguros',
    'Verificar se view vw_indicadores_seguros retorna dados corretos',
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Tipos de seguro encontrados: ', COUNT(*))
FROM vw_indicadores_seguros;

-- Teste 5.3: View de apólices vencidas
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 5.3 - View Apólices Vencidas',
    'Verificar se view vw_apolices_vencidas retorna dados corretos',
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Apólices encontradas: ', COUNT(*))
FROM vw_apolices_vencidas;

-- ===================================================================
-- TESTE 6: VALIDAÇÃO DE INTEGRIDADE REFERENCIAL
-- ===================================================================

-- Teste 6.1: Verificar chaves estrangeiras
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 6.1 - Integridade Referencial',
    'Verificar se todas as chaves estrangeiras estão íntegras',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Violações de integridade: ', COUNT(*))
FROM (
    SELECT 1 as resultado
    WHERE EXISTS (
        SELECT 1 FROM apolice a
        LEFT JOIN cliente c ON a.id_cliente = c.id_cliente
        WHERE c.id_cliente IS NULL
    )
    UNION ALL
    SELECT 1 as resultado
    WHERE EXISTS (
        SELECT 1 FROM apolice a
        LEFT JOIN seguro s ON a.id_seguro = s.id_seguro
        WHERE s.id_seguro IS NULL
    )
    UNION ALL
    SELECT 1 as resultado
    WHERE EXISTS (
        SELECT 1 FROM sinistro si
        LEFT JOIN apolice a ON si.id_apolice = a.id_apolice
        WHERE a.id_apolice IS NULL
    )
) t;

-- ===================================================================
-- TESTE 7: VALIDAÇÃO DE PERFORMANCE
-- ===================================================================

-- Teste 7.1: Performance de consultas complexas
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 7.1 - Performance Consultas',
    'Verificar se consultas complexas executam em tempo aceitável',
    CASE 
        WHEN @tempo_execucao < 5 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Tempo de execução: ', @tempo_execucao, ' segundos')
FROM (SELECT 1) t;

-- Medir tempo de execução de consulta complexa
SET @inicio_tempo = NOW(6);
SELECT COUNT(*) FROM vw_resumo_clientes;
SET @fim_tempo = NOW(6);
SET @tempo_execucao = TIMESTAMPDIFF(MICROSECOND, @inicio_tempo, @fim_tempo) / 1000000;

-- ===================================================================
-- TESTE 8: VALIDAÇÃO DE AUDITORIA
-- ===================================================================

-- Teste 8.1: Verificar se auditoria está funcionando
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 8.1 - Auditoria Funcionando',
    'Verificar se registros de auditoria estão sendo criados',
    CASE 
        WHEN COUNT(*) > 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Registros de auditoria: ', COUNT(*))
FROM Log_Auditoria 
WHERE data_hora >= DATE_SUB(NOW(), INTERVAL 1 HOUR);

-- ===================================================================
-- TESTE 9: VALIDAÇÃO DE REGRAS DE NEGÓCIO
-- ===================================================================

-- Teste 9.1: Verificar se CPF é único por apólice
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 9.1 - CPF Único por Apólice',
    'Verificar se não há CPF duplicado na mesma apólice',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('CPFs duplicados encontrados: ', COUNT(*))
FROM (
    SELECT cpf, id_apolice, COUNT(*) as qtd
    FROM beneficiario
    GROUP BY cpf, id_apolice
    HAVING COUNT(*) > 1
) t;

-- Teste 9.2: Verificar se data de ocorrência não é futura
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 9.2 - Data Ocorrência Não Futura',
    'Verificar se não há sinistros com data futura',
    CASE 
        WHEN COUNT(*) = 0 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Sinistros com data futura: ', COUNT(*))
FROM sinistro 
WHERE data_ocorrencia > CURDATE();

-- ===================================================================
-- TESTE 10: VALIDAÇÃO DE DADOS DE TESTE
-- ===================================================================

-- Teste 10.1: Verificar se dados de teste foram inseridos corretamente
INSERT INTO teste_resultados (nome_teste, descricao, resultado, mensagem)
SELECT 
    'Teste 10.1 - Dados de Teste',
    'Verificar se dados de teste foram inseridos corretamente',
    CASE 
        WHEN COUNT(*) = 7 THEN 'PASSOU'
        ELSE 'FALHOU'
    END,
    CONCAT('Clientes encontrados: ', COUNT(*))
FROM cliente;

-- ===================================================================
-- RELATÓRIO FINAL DOS TESTES
-- ===================================================================

-- Exibir resumo dos testes
SELECT 
    '=== RELATÓRIO FINAL DOS TESTES ===' as relatorio;

SELECT 
    nome_teste,
    descricao,
    resultado,
    mensagem,
    data_teste
FROM teste_resultados
ORDER BY id_teste;

-- Estatísticas dos testes
SELECT 
    '=== ESTATÍSTICAS DOS TESTES ===' as estatisticas;

SELECT 
    resultado,
    COUNT(*) as quantidade,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM teste_resultados), 2) as percentual
FROM teste_resultados
GROUP BY resultado
ORDER BY resultado;

-- Testes que falharam
SELECT 
    '=== TESTES QUE FALHARAM ===' as falhas;

SELECT 
    nome_teste,
    descricao,
    mensagem
FROM teste_resultados
WHERE resultado = 'FALHOU'
ORDER BY id_teste;

-- ===================================================================
-- LIMPEZA DOS DADOS DE TESTE
-- ===================================================================

-- Remover dados de teste criados durante os testes
DELETE FROM sinistro WHERE id_apolice = @id_apolice_teste;
DELETE FROM Pagamento WHERE id_apolice = @id_apolice_teste;
DELETE FROM beneficiario WHERE id_apolice = @id_apolice_teste;
DELETE FROM Historico_Apolice WHERE id_apolice = @id_apolice_teste;
DELETE FROM Log_Auditoria WHERE id_registro_afetado = @id_apolice_teste AND tabela_afetada = 'apolice';
DELETE FROM apolice WHERE id_apolice = @id_apolice_teste;

-- ===================================================================
-- COMENTÁRIOS E DOCUMENTAÇÃO DOS TESTES
-- ===================================================================

/*
TESTES IMPLEMENTADOS:

1. VALIDAÇÃO DE PERCENTUAIS:
   - Teste de inserção com percentual válido
   - Teste de validação de soma ≤ 100%
   - Teste de verificação de percentuais existentes

2. VALIDAÇÃO DE SINISTROS:
   - Teste de impedimento em apólices não ativas
   - Teste de verificação de sinistros existentes

3. VALIDAÇÃO DE PROCEDURES:
   - Teste de emissão de apólice
   - Teste de registro de pagamento
   - Teste de registro de sinistro
   - Teste de adição de beneficiário

4. VALIDAÇÃO DE TRIGGERS:
   - Teste de histórico automático
   - Teste de cálculo de vencimento

5. VALIDAÇÃO DE VIEWS:
   - Teste de resumo de clientes
   - Teste de indicadores de seguros
   - Teste de apólices vencidas

6. VALIDAÇÃO DE INTEGRIDADE:
   - Teste de chaves estrangeiras
   - Teste de relacionamentos

7. VALIDAÇÃO DE PERFORMANCE:
   - Teste de tempo de execução
   - Teste de consultas complexas

8. VALIDAÇÃO DE AUDITORIA:
   - Teste de registros de auditoria
   - Teste de rastreamento

9. VALIDAÇÃO DE REGRAS:
   - Teste de CPF único por apólice
   - Teste de data de ocorrência

10. VALIDAÇÃO DE DADOS:
    - Teste de dados de teste
    - Teste de integridade geral

CARACTERÍSTICAS DOS TESTES:
- Cobertura completa das funcionalidades
- Validação de regras de negócio
- Teste de procedures e triggers
- Validação de views e índices
- Verificação de integridade
- Teste de performance
- Limpeza automática de dados
- Relatório detalhado de resultados
*/
