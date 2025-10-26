-- ===================================================================
-- SISTEMA DE SEGUROS - VIEWS PARA RELATÓRIOS CONSOLIDADOS
-- ===================================================================

USE SOMPO_DB;

-- ===================================================================
-- VIEW 1: RESUMO DE CLIENTES
-- ===================================================================

CREATE VIEW vw_resumo_clientes AS
SELECT 
    c.id_cliente,
    c.nome AS nome_cliente,
    c.cpf,
    c.email,
    c.telefone,
    COUNT(DISTINCT ap.id_apolice) AS total_apolices,
    COUNT(DISTINCT CASE WHEN ap.status = 'Ativa' THEN ap.id_apolice END) AS apolices_ativas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Cancelada' THEN ap.id_apolice END) AS apolices_canceladas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Suspensa' THEN ap.id_apolice END) AS apolices_suspensas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Vencida' THEN ap.id_apolice END) AS apolices_vencidas,
    COALESCE(SUM(CASE WHEN ap.status = 'Ativa' THEN s.valor_segurado END), 0) AS valor_total_segurado,
    COALESCE(SUM(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio END), 0) AS valor_total_premios,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pago' THEN p.valor_pago END), 0) AS valor_total_pago,
    COALESCE(SUM(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio END), 0) - 
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pago' THEN p.valor_pago END), 0) AS saldo_pendente,
    COUNT(DISTINCT si.id_sinistro) AS total_sinistros,
    COUNT(DISTINCT CASE WHEN si.status = 'Aberto' THEN si.id_sinistro END) AS sinistros_abertos,
    COUNT(DISTINCT CASE WHEN si.status = 'Em análise' THEN si.id_sinistro END) AS sinistros_em_analise,
    COUNT(DISTINCT CASE WHEN si.status = 'Aprovado' THEN si.id_sinistro END) AS sinistros_aprovados,
    COUNT(DISTINCT CASE WHEN si.status = 'Negado' THEN si.id_sinistro END) AS sinistros_negados,
    COUNT(DISTINCT CASE WHEN si.status = 'Pago' THEN si.id_sinistro END) AS sinistros_pagos,
    MAX(p.data_pagamento) AS ultimo_pagamento,
    MAX(ap.data_ultima_atualizacao) AS ultima_atualizacao
FROM cliente c
LEFT JOIN apolice ap ON c.id_cliente = ap.id_cliente
LEFT JOIN seguro s ON ap.id_seguro = s.id_seguro
LEFT JOIN Pagamento p ON ap.id_apolice = p.id_apolice
LEFT JOIN sinistro si ON ap.id_apolice = si.id_apolice
GROUP BY c.id_cliente, c.nome, c.cpf, c.email, c.telefone;

-- ===================================================================
-- VIEW 2: INDICADORES POR TIPO DE SEGURO
-- ===================================================================

CREATE VIEW vw_indicadores_seguros AS
SELECT 
    s.id_seguro,
    s.tipo_seguro,
    s.valor_segurado AS valor_medio_segurado,
    COUNT(DISTINCT ap.id_apolice) AS total_apolices,
    COUNT(DISTINCT CASE WHEN ap.status = 'Ativa' THEN ap.id_apolice END) AS apolices_ativas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Cancelada' THEN ap.id_apolice END) AS apolices_canceladas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Suspensa' THEN ap.id_apolice END) AS apolices_suspensas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Vencida' THEN ap.id_apolice END) AS apolices_vencidas,
    COALESCE(SUM(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio END), 0) AS receita_total_premios,
    COALESCE(AVG(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio END), 0) AS premio_medio,
    COUNT(DISTINCT si.id_sinistro) AS total_sinistros,
    COUNT(DISTINCT CASE WHEN si.status = 'Aberto' THEN si.id_sinistro END) AS sinistros_abertos,
    COUNT(DISTINCT CASE WHEN si.status = 'Em análise' THEN si.id_sinistro END) AS sinistros_em_analise,
    COUNT(DISTINCT CASE WHEN si.status = 'Aprovado' THEN si.id_sinistro END) AS sinistros_aprovados,
    COUNT(DISTINCT CASE WHEN si.status = 'Negado' THEN si.id_sinistro END) AS sinistros_negados,
    COUNT(DISTINCT CASE WHEN si.status = 'Pago' THEN si.id_sinistro END) AS sinistros_pagos,
    CASE 
        WHEN COUNT(DISTINCT ap.id_apolice) > 0 THEN 
            (COUNT(DISTINCT si.id_sinistro) * 100.0 / COUNT(DISTINCT ap.id_apolice))
        ELSE 0 
    END AS taxa_sinistros_percentual,
    CASE 
        WHEN COUNT(DISTINCT si.id_sinistro) > 0 THEN 
            (COUNT(DISTINCT CASE WHEN si.status = 'Aprovado' THEN si.id_sinistro END) * 100.0 / COUNT(DISTINCT si.id_sinistro))
        ELSE 0 
    END AS taxa_aprovacao_percentual,
    MAX(si.data_ocorrencia) AS ultimo_sinistro,
    MIN(ap.data_emissao) AS primeira_apolice,
    MAX(ap.data_emissao) AS ultima_apolice
FROM seguro s
LEFT JOIN apolice ap ON s.id_seguro = ap.id_seguro
LEFT JOIN sinistro si ON ap.id_apolice = si.id_apolice
GROUP BY s.id_seguro, s.tipo_seguro, s.valor_segurado;

-- ===================================================================
-- VIEW 3: APÓLICES VENCIDAS E CONTROLE DE VENCIMENTOS
-- ===================================================================

CREATE VIEW vw_apolices_vencidas AS
SELECT 
    ap.id_apolice,
    c.nome AS nome_cliente,
    c.cpf,
    c.telefone,
    c.email,
    s.tipo_seguro,
    ap.data_emissao,
    ap.data_vencimento,
    ap.forma_cobranca,
    ap.valor_premio,
    ap.status,
    DATEDIFF(CURDATE(), ap.data_vencimento) AS dias_vencimento,
    CASE 
        WHEN ap.data_vencimento < CURDATE() THEN 'Vencida'
        WHEN ap.data_vencimento <= DATE_ADD(CURDATE(), INTERVAL 7 DAY) THEN 'Vencendo em 7 dias'
        WHEN ap.data_vencimento <= DATE_ADD(CURDATE(), INTERVAL 30 DAY) THEN 'Vencendo em 30 dias'
        ELSE 'Dentro do prazo'
    END AS status_vencimento,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pago' THEN p.valor_pago END), 0) AS valor_pago_total,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pendente' THEN p.valor_pago END), 0) AS valor_pendente,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Atrasado' THEN p.valor_pago END), 0) AS valor_atrasado,
    MAX(p.data_pagamento) AS ultimo_pagamento,
    COUNT(DISTINCT si.id_sinistro) AS total_sinistros,
    COUNT(DISTINCT b.id_beneficiario) AS total_beneficiarios,
    ap.data_ultima_atualizacao
FROM apolice ap
JOIN cliente c ON ap.id_cliente = c.id_cliente
JOIN seguro s ON ap.id_seguro = s.id_seguro
LEFT JOIN Pagamento p ON ap.id_apolice = p.id_apolice
LEFT JOIN sinistro si ON ap.id_apolice = si.id_apolice
LEFT JOIN beneficiario b ON ap.id_apolice = b.id_apolice
GROUP BY ap.id_apolice, c.nome, c.cpf, c.telefone, c.email, s.tipo_seguro, 
         ap.data_emissao, ap.data_vencimento, ap.forma_cobranca, ap.valor_premio, 
         ap.status, ap.data_ultima_atualizacao;

-- ===================================================================
-- VIEW 4: SINISTROS PENDENTES E ACOMPANHAMENTO
-- ===================================================================

CREATE VIEW vw_sinistros_pendentes AS
SELECT 
    si.id_sinistro,
    c.nome AS nome_cliente,
    c.cpf,
    c.telefone,
    s.tipo_seguro,
    ap.id_apolice,
    ap.data_emissao,
    ap.data_vencimento,
    ap.status AS status_apolice,
    si.data_ocorrencia,
    si.descricao,
    si.status AS status_sinistro,
    DATEDIFF(CURDATE(), si.data_ocorrencia) AS dias_ocorrencia,
    DATEDIFF(CURDATE(), si.data_ocorrencia) AS dias_pendencia,
    CASE 
        WHEN si.status = 'Aberto' AND DATEDIFF(CURDATE(), si.data_ocorrencia) <= 7 THEN 'Recente'
        WHEN si.status = 'Aberto' AND DATEDIFF(CURDATE(), si.data_ocorrencia) <= 30 THEN 'Moderado'
        WHEN si.status = 'Aberto' AND DATEDIFF(CURDATE(), si.data_ocorrencia) > 30 THEN 'Crítico'
        WHEN si.status = 'Em análise' AND DATEDIFF(CURDATE(), si.data_ocorrencia) <= 15 THEN 'Em análise'
        WHEN si.status = 'Em análise' AND DATEDIFF(CURDATE(), si.data_ocorrencia) > 15 THEN 'Análise prolongada'
        ELSE 'Resolvido'
    END AS prioridade_sinistro,
    u.nome_completo AS usuario_responsavel_ultima_alteracao,
    la.data_hora AS ultima_alteracao,
    la.observacoes AS observacoes_ultima_alteracao
FROM sinistro si
JOIN apolice ap ON si.id_apolice = ap.id_apolice
JOIN cliente c ON ap.id_cliente = c.id_cliente
JOIN seguro s ON ap.id_seguro = s.id_seguro
LEFT JOIN Log_Auditoria la ON si.id_sinistro = la.id_registro_afetado 
    AND la.tabela_afetada = 'sinistro'
    AND la.operacao = 'EDIÇÃO'
LEFT JOIN Usuario u ON la.id_usuario_responsavel = u.id_usuario
WHERE si.status IN ('Aberto', 'Em análise')
ORDER BY 
    CASE 
        WHEN si.status = 'Aberto' AND DATEDIFF(CURDATE(), si.data_ocorrencia) > 30 THEN 1
        WHEN si.status = 'Em análise' AND DATEDIFF(CURDATE(), si.data_ocorrencia) > 15 THEN 2
        WHEN si.status = 'Aberto' AND DATEDIFF(CURDATE(), si.data_ocorrencia) > 7 THEN 3
        ELSE 4
    END,
    si.data_ocorrencia DESC;

-- ===================================================================
-- VIEW 5: BENEFICIÁRIOS POR APÓLICE
-- ===================================================================

CREATE VIEW vw_beneficiarios_por_apolice AS
SELECT 
    ap.id_apolice,
    c.nome AS nome_cliente,
    s.tipo_seguro,
    ap.status AS status_apolice,
    COUNT(b.id_beneficiario) AS total_beneficiarios,
    SUM(b.percentual) AS total_percentual,
    CASE 
        WHEN SUM(b.percentual) = 100 THEN 'Completo'
        WHEN SUM(b.percentual) < 100 THEN 'Incompleto'
        WHEN SUM(b.percentual) > 100 THEN 'Excedente'
        ELSE 'Sem beneficiários'
    END AS status_percentual,
    GROUP_CONCAT(
        CONCAT(b.nome, ' (', b.grau_parentesco, ' - ', b.percentual, '%)')
        ORDER BY b.percentual DESC
        SEPARATOR '; '
    ) AS lista_beneficiarios,
    MAX(b.id_beneficiario) AS ultimo_beneficiario_id,
    MIN(b.id_beneficiario) AS primeiro_beneficiario_id
FROM apolice ap
JOIN cliente c ON ap.id_cliente = c.id_cliente
JOIN seguro s ON ap.id_seguro = s.id_seguro
LEFT JOIN beneficiario b ON ap.id_apolice = b.id_apolice
GROUP BY ap.id_apolice, c.nome, s.tipo_seguro, ap.status;

-- ===================================================================
-- VIEW 6: ANÁLISE FINANCEIRA DETALHADA
-- ===================================================================

CREATE VIEW vw_analise_financeira_detalhada AS
SELECT 
    DATE_FORMAT(ap.data_emissao, '%Y-%m') AS mes_emissao,
    s.tipo_seguro,
    COUNT(DISTINCT ap.id_apolice) AS total_apolices_emitidas,
    COUNT(DISTINCT CASE WHEN ap.status = 'Ativa' THEN ap.id_apolice END) AS apolices_ativas,
    SUM(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio ELSE 0 END) AS receita_premios_ativas,
    SUM(ap.valor_premio) AS receita_premios_total,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pago' THEN p.valor_pago END), 0) AS receita_pagamentos_pagos,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pendente' THEN p.valor_pago END), 0) AS receita_pagamentos_pendentes,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Atrasado' THEN p.valor_pago END), 0) AS receita_pagamentos_atrasados,
    COALESCE(SUM(CASE WHEN p.status_pagamento = 'Pago' THEN p.valor_pago END), 0) - 
    SUM(CASE WHEN ap.status = 'Ativa' THEN ap.valor_premio ELSE 0 END) AS diferenca_receita,
    COUNT(DISTINCT si.id_sinistro) AS total_sinistros,
    COUNT(DISTINCT CASE WHEN si.status = 'Aprovado' THEN si.id_sinistro END) AS sinistros_aprovados,
    COUNT(DISTINCT CASE WHEN si.status = 'Pago' THEN si.id_sinistro END) AS sinistros_pagos,
    CASE 
        WHEN COUNT(DISTINCT ap.id_apolice) > 0 THEN 
            (COUNT(DISTINCT si.id_sinistro) * 100.0 / COUNT(DISTINCT ap.id_apolice))
        ELSE 0 
    END AS taxa_sinistros_percentual,
    AVG(ap.valor_premio) AS premio_medio,
    AVG(s.valor_segurado) AS valor_segurado_medio
FROM apolice ap
JOIN seguro s ON ap.id_seguro = s.id_seguro
LEFT JOIN Pagamento p ON ap.id_apolice = p.id_apolice
LEFT JOIN sinistro si ON ap.id_apolice = si.id_apolice
GROUP BY DATE_FORMAT(ap.data_emissao, '%Y-%m'), s.tipo_seguro
ORDER BY mes_emissao DESC, s.tipo_seguro;

-- ===================================================================
-- VIEW 7: RELATÓRIO DE AUDITORIA CONSOLIDADO
-- ===================================================================

CREATE VIEW vw_relatorio_auditoria_consolidado AS
SELECT 
    u.id_usuario,
    u.nome_completo,
    u.perfil_acesso,
    u.ativo,
    COUNT(la.id_log) AS total_operacoes,
    COUNT(CASE WHEN la.operacao = 'CRIAÇÃO' THEN 1 END) AS total_criacoes,
    COUNT(CASE WHEN la.operacao = 'EDIÇÃO' THEN 1 END) AS total_edicoes,
    COUNT(CASE WHEN la.operacao = 'EXCLUSÃO' THEN 1 END) AS total_exclusoes,
    COUNT(CASE WHEN la.operacao = 'CONSULTA_SENSÍVEL' THEN 1 END) AS total_consultas_sensiveis,
    COUNT(DISTINCT la.tabela_afetada) AS tabelas_afetadas,
    COUNT(DISTINCT DATE(la.data_hora)) AS dias_atividade,
    MIN(la.data_hora) AS primeira_operacao,
    MAX(la.data_hora) AS ultima_operacao,
    DATEDIFF(CURDATE(), MAX(la.data_hora)) AS dias_inatividade,
    GROUP_CONCAT(
        DISTINCT la.tabela_afetada 
        ORDER BY la.tabela_afetada 
        SEPARATOR ', '
    ) AS tabelas_utilizadas
FROM Usuario u
LEFT JOIN Log_Auditoria la ON u.id_usuario = la.id_usuario_responsavel
GROUP BY u.id_usuario, u.nome_completo, u.perfil_acesso, u.ativo
ORDER BY total_operacoes DESC;

-- ===================================================================
-- COMENTÁRIOS E DOCUMENTAÇÃO DAS VIEWS
-- ===================================================================

/*
VIEWS IMPLEMENTADAS:

1. vw_resumo_clientes
   - Consolidado completo por cliente
   - Contadores de apólices por status
   - Valores financeiros totais
   - Contadores de sinistros por status
   - Datas de último pagamento e atualização

2. vw_indicadores_seguros
   - Métricas por tipo de seguro
   - Contadores de apólices e sinistros
   - Taxas de sinistros e aprovação
   - Receita e prêmios médios
   - Datas de primeira e última apólice

3. vw_apolices_vencidas
   - Controle de vencimentos
   - Status de vencimento (vencida, vencendo, dentro do prazo)
   - Valores pagos, pendentes e atrasados
   - Informações de contato do cliente
   - Contadores de sinistros e beneficiários

4. vw_sinistros_pendentes
   - Apenas sinistros em aberto ou em análise
   - Priorização por tempo de pendência
   - Informações do cliente e apólice
   - Status de prioridade (recente, moderado, crítico)
   - Usuário responsável pela última alteração

5. vw_beneficiarios_por_apolice
   - Controle de percentuais de beneficiários
   - Status de completude (completo, incompleto, excedente)
   - Lista concatenada de beneficiários
   - Validação de soma de percentuais

6. vw_analise_financeira_detalhada
   - Análise mensal por tipo de seguro
   - Receitas de prêmios e pagamentos
   - Comparação entre emitido e pago
   - Taxas de sinistros
   - Médias de prêmios e valores segurados

7. vw_relatorio_auditoria_consolidado
   - Relatório de atividade por usuário
   - Contadores de operações por tipo
   - Tabelas afetadas por usuário
   - Período de atividade e inatividade
   - Lista de tabelas utilizadas

CARACTERÍSTICAS DAS VIEWS:
- Otimizadas para consultas frequentes
- Dados consolidados e agregados
- Filtros e ordenações inteligentes
- Cálculos automáticos de métricas
- Informações de contato para follow-up
- Status e priorizações automáticas
- Compatibilidade com relatórios existentes
*/
