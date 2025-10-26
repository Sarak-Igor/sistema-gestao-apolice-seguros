-- ===================================================================
-- SISTEMA DE SEGUROS - SCRIPT COMPLETO ATUALIZADO
-- Data: 26/05/2025
-- Versão: 2.0 - Com novas tabelas e inserções completas
-- ===================================================================

-- Criação do banco de dados
CREATE DATABASE IF NOT EXISTS SOMPO_DB;
USE SOMPO_DB;

-- ===================================================================
-- CRIAÇÃO DAS TABELAS PRINCIPAIS
-- ===================================================================

-- Tabela Cliente
CREATE TABLE cliente (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(14) NOT NULL,
    data_nasc DATE NOT NULL,
    endereco VARCHAR(200) NOT NULL,
    telefone VARCHAR(15) NOT NULL,
    email VARCHAR(100) NOT NULL,
    
    INDEX idx_cliente_cpf (cpf),
    INDEX idx_cliente_email (email),
    INDEX idx_cliente_telefone (telefone),
    UNIQUE KEY (cpf)
);

-- Tabela Seguro
CREATE TABLE seguro (
    id_seguro INT AUTO_INCREMENT PRIMARY KEY,
    tipo_seguro ENUM('Vida', 'Auto', 'Residencial', 'Saúde', 'Viagem', 'Empresarial') NOT NULL,
    valor_segurado DECIMAL(15,2) NOT NULL,
    detalhes_especificos TEXT
);

-- Tabela Apólice
CREATE TABLE apolice (
    id_apolice INT AUTO_INCREMENT PRIMARY KEY,
    data_emissao DATE NOT NULL,
    valor_premio DECIMAL(15,2) NOT NULL,
    status ENUM('Ativa', 'Cancelada', 'Suspensa', 'Vencida') NOT NULL DEFAULT 'Ativa',
    id_cliente INT NOT NULL,
    id_seguro INT NOT NULL,
    
    FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente) ON DELETE RESTRICT,
    FOREIGN KEY (id_seguro) REFERENCES seguro(id_seguro) ON DELETE RESTRICT,
    
    INDEX idx_apolice_cliente (id_cliente),
    INDEX idx_apolice_seguro (id_seguro)
);

-- Tabela Sinistro
CREATE TABLE sinistro (
    id_sinistro INT AUTO_INCREMENT PRIMARY KEY,
    data_ocorrencia DATE NOT NULL,
    descricao TEXT NOT NULL,
    status ENUM('Aberto', 'Em análise', 'Aprovado', 'Negado', 'Pago') NOT NULL DEFAULT 'Aberto',
    id_apolice INT NOT NULL,
    
    FOREIGN KEY (id_apolice) REFERENCES apolice(id_apolice) ON DELETE RESTRICT,
    INDEX idx_sinistro_apolice (id_apolice)
);

-- Tabela Beneficiário
CREATE TABLE beneficiario (
    id_beneficiario INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(14) NOT NULL,
    grau_parentesco ENUM('Cônjuge', 'Filho(a)', 'Pai/Mãe', 'Irmão/Irmã', 'Outro') NOT NULL,
    id_apolice INT NOT NULL,
    
    FOREIGN KEY (id_apolice) REFERENCES apolice(id_apolice) ON DELETE CASCADE,
    INDEX idx_beneficiario_apolice (id_apolice),
    INDEX idx_beneficiario_cpf (cpf)
);

-- ===================================================================
-- CRIAÇÃO DAS NOVAS TABELAS (EXTENSÃO DO SISTEMA)
-- ===================================================================

-- Tabela Usuario
CREATE TABLE Usuario (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nome_completo VARCHAR(150) NOT NULL,
    login VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) UNIQUE,
    perfil_acesso ENUM('Administrador', 'Analista Sinistro', 'Agente Vendas', 'Consulta') NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ativo BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_usuario_login ON Usuario(login);
CREATE INDEX idx_usuario_perfil ON Usuario(perfil_acesso);

-- Tabela Log_Auditoria
CREATE TABLE Log_Auditoria (
    id_log INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario_responsavel INT NOT NULL,
    operacao VARCHAR(50) NOT NULL,
    tabela_afetada VARCHAR(100) NOT NULL,
    id_registro_afetado INT,
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    observacoes TEXT,
    
    FOREIGN KEY (id_usuario_responsavel) REFERENCES Usuario(id_usuario)
);

CREATE INDEX idx_log_id_usuario_responsavel ON Log_Auditoria(id_usuario_responsavel);
CREATE INDEX idx_log_tabela_operacao ON Log_Auditoria(tabela_afetada, operacao);
CREATE INDEX idx_log_data_hora ON Log_Auditoria(data_hora);

-- Tabela Historico_Apolice
CREATE TABLE Historico_Apolice (
    id_historico INT AUTO_INCREMENT PRIMARY KEY,
    id_apolice INT NOT NULL,
    data_modificacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    campo_modificado VARCHAR(100) NOT NULL,
    valor_antigo VARCHAR(255),
    valor_novo VARCHAR(255),
    id_usuario_responsavel INT NOT NULL,

    FOREIGN KEY (id_apolice) REFERENCES apolice(id_apolice) ON DELETE CASCADE,
    FOREIGN KEY (id_usuario_responsavel) REFERENCES Usuario(id_usuario),
    
    INDEX idx_hist_apolice_id_apolice (id_apolice),
    INDEX idx_hist_apolice_data_modificacao (data_modificacao),
    INDEX idx_hist_apolice_id_usuario_responsavel (id_usuario_responsavel)
);

-- Tabela Pagamento
CREATE TABLE Pagamento (
    id_pagamento INT AUTO_INCREMENT PRIMARY KEY,
    id_apolice INT NOT NULL,
    valor_pago DECIMAL(15,2) NOT NULL,
    data_pagamento DATE NOT NULL,
    status_pagamento ENUM('Pendente', 'Pago', 'Atrasado', 'Cancelado', 'Reembolsado') NOT NULL DEFAULT 'Pendente',
    
    FOREIGN KEY (id_apolice) REFERENCES apolice(id_apolice) ON DELETE RESTRICT,
    
    INDEX idx_pagamento_id_apolice (id_apolice),
    INDEX idx_pagamento_status (status_pagamento),
    INDEX idx_pagamento_data (data_pagamento)
);

-- ===================================================================
-- INSERÇÕES DE DADOS PRINCIPAIS
-- ===================================================================

-- Inserção de 7 clientes
INSERT INTO cliente (nome, cpf, data_nasc, endereco, telefone, email) VALUES
('Maria Silva Oliveira', '123.456.789-00', '1980-05-15', 'Rua das Flores, 123, Jardim Botânico, São Paulo-SP', '11987654321', 'maria.silva@email.com'),
('João Carlos Santos', '987.654.321-00', '1975-10-20', 'Av. Paulista, 1000, Bela Vista, São Paulo-SP', '11912345678', 'joao.santos@email.com'),
('Ana Carolina Oliveira', '111.222.333-44', '1990-03-25', 'Rua Aurora, 789, Copacabana, Rio de Janeiro-RJ', '21987651234', 'ana.oliveira@email.com'),
('Ricardo Alves Pereira', '234.567.890-12', '1973-11-08', 'Rua Professora Heloísa Carneiro, 210, Pampulha, Belo Horizonte-MG', '31987651234', 'ricardo.alves@email.com'),
('Juliana Santos Silva', '345.678.901-23', '1995-09-17', 'Av. Beira Mar Norte, 1500, Centro, Florianópolis-SC', '48976543210', 'juliana.santos@email.com'),
('Fernando Gomes Machado', '456.789.012-34', '1985-12-03', 'Rua dos Ipês, 456, Jardim Europa, Curitiba-PR', '41965432109', 'fernando.gomes@email.com'),
('Luciana Martins Costa', '567.890.123-45', '1988-07-22', 'Av. Dom Pedro II, 789, Santo Antônio, Recife-PE', '81954321098', 'luciana.martins@email.com');

-- Inserção de 7 seguros
INSERT INTO seguro (tipo_seguro, valor_segurado, detalhes_especificos) VALUES
('Vida', 200000.00, 'Cobertura para morte natural, acidental e invalidez permanente. Inclui assistência funeral no valor de até R$ 5.000,00'),
('Auto', 75000.00, 'Cobertura contra roubo, furto, danos por colisão e incêndio. Inclui assistência 24h e carro reserva por até 15 dias'),
('Residencial', 150000.00, 'Cobertura contra incêndio, roubo, danos estruturais e danos elétricos. Inclui assistência 24h para encanador e eletricista'),
('Saúde', 100000.00, 'Plano completo com cobertura nacional, internação em apartamento privativo, exames e procedimentos cirúrgicos'),
('Viagem', 50000.00, 'Cobertura para assistência médica internacional, extravio de bagagem, cancelamento de viagem e acidentes pessoais'),
('Empresarial', 500000.00, 'Proteção para estabelecimentos comerciais contra incêndio, roubo, danos elétricos e responsabilidade civil'),
('Vida', 350000.00, 'Plano premium com coberturas adicionais para doenças graves, diárias por incapacidade temporária e invalidez funcional');

-- Inserção de 13 apólices
INSERT INTO apolice (data_emissao, valor_premio, status, id_cliente, id_seguro) VALUES
('2023-01-10', 1200.00, 'Ativa', 1, 1),
('2023-02-05', 3200.00, 'Ativa', 1, 2),
('2023-02-15', 2800.00, 'Ativa', 2, 2),
('2023-03-10', 900.00, 'Cancelada', 2, 3),
('2023-03-20', 1100.00, 'Ativa', 3, 3),
('2023-04-15', 4500.00, 'Ativa', 3, 4),
('2023-05-07', 1450.00, 'Ativa', 4, 1),
('2023-06-12', 500.00, 'Vencida', 4, 5),
('2023-07-23', 3900.00, 'Ativa', 5, 4),
('2023-08-30', 600.00, 'Suspensa', 5, 5),
('2023-09-15', 8500.00, 'Ativa', 6, 6),
('2023-10-10', 1300.00, 'Ativa', 6, 3),
('2023-11-05', 2200.00, 'Ativa', 7, 7);

-- Inserção de 7 sinistros
INSERT INTO sinistro (data_ocorrencia, descricao, status, id_apolice) VALUES
('2023-03-15', 'Acidente de carro na rodovia BR-101, km 230. Colisão frontal com danos significativos no veículo, sem feridos graves.', 'Em análise', 3),
('2023-04-20', 'Incêndio na residência por curto-circuito no sistema elétrico da cozinha. Danos em aproximadamente 30% do imóvel.', 'Aprovado', 5),
('2023-06-10', 'Internação hospitalar por apendicite aguda com necessidade de cirurgia de emergência e 3 dias de hospitalização.', 'Pago', 6),
('2023-07-05', 'Furto de equipamentos eletrônicos na residência durante viagem familiar. Ocorrência registrada na delegacia local.', 'Negado', 5),
('2023-08-18', 'Extravio de bagagem durante voo internacional. Registro feito junto à companhia aérea no desembarque.', 'Aberto', 10),
('2023-10-25', 'Alagamento no estabelecimento comercial devido a fortes chuvas, danificando equipamentos e estoque.', 'Em análise', 11),
('2023-12-03', 'Diagnóstico de doença grave com necessidade de tratamento especializado prolongado.', 'Aprovado', 13);

-- Inserção de 7 beneficiários
INSERT INTO beneficiario (nome, cpf, grau_parentesco, id_apolice) VALUES
('Roberto Silva', '444.555.666-77', 'Cônjuge', 1),
('Pedro Santos', '888.999.000-11', 'Filho(a)', 3),
('Carla Oliveira', '222.333.444-55', 'Irmão/Irmã', 5),
('Márcia Alves Pereira', '567.678.789-89', 'Cônjuge', 7),
('Eduardo Martins Silva', '890.901.012-23', 'Pai/Mãe', 9),
('Paula Gomes Machado', '123.234.345-56', 'Cônjuge', 11),
('Miguel Costa Fernandes', '456.567.678-89', 'Filho(a)', 13);

-- ===================================================================
-- INSERÇÕES DAS NOVAS TABELAS
-- ===================================================================

-- Inserção de 8 usuários
INSERT INTO Usuario (nome_completo, login, email, perfil_acesso, ativo) VALUES
('Carlos Roberto Admin', 'cadmin', 'carlos.admin@seguradora.com', 'Administrador', TRUE),
('Ana Paula Analista', 'aanalista', 'ana.analista@seguradora.com', 'Analista Sinistro', TRUE),
('João Silva Vendas', 'jvendas', 'joao.vendas@seguradora.com', 'Agente Vendas', TRUE),
('Maria Consulta', 'mconsulta', 'maria.consulta@seguradora.com', 'Consulta', TRUE),
('Pedro Analista Sinistro', 'psinistro', 'pedro.sinistro@seguradora.com', 'Analista Sinistro', TRUE),
('Luciana Vendas Premium', 'lvendas', 'luciana.vendas@seguradora.com', 'Agente Vendas', TRUE),
('Ricardo Supervisor', 'rsupervisor', 'ricardo.supervisor@seguradora.com', 'Administrador', TRUE),
('Sandra Operacional', 'soperacional', 'sandra.operacional@seguradora.com', 'Consulta', FALSE);

-- Inserção de 15 registros de auditoria
INSERT INTO Log_Auditoria (id_usuario_responsavel, operacao, tabela_afetada, id_registro_afetado, data_hora, observacoes) VALUES
(1, 'CRIAÇÃO', 'cliente', 1, '2023-01-08 09:15:00', 'Cliente Maria Silva cadastrado no sistema'),
(3, 'CRIAÇÃO', 'apolice', 1, '2023-01-10 14:30:00', 'Apólice de vida emitida para Maria Silva'),
(1, 'EDIÇÃO', 'apolice', 4, '2023-03-12 10:45:00', 'Status da apólice alterado para Cancelada'),
(2, 'CRIAÇÃO', 'sinistro', 1, '2023-03-15 16:20:00', 'Sinistro de auto registrado para João Carlos'),
(2, 'EDIÇÃO', 'sinistro', 2, '2023-04-22 11:30:00', 'Status do sinistro alterado para Aprovado'),
(3, 'CRIAÇÃO', 'apolice', 13, '2023-11-05 13:45:00', 'Apólice vida premium emitida para Luciana'),
(1, 'CONSULTA_SENSÍVEL', 'cliente', NULL, '2023-12-01 08:30:00', 'Relatório de clientes com maior valor segurado'),
(2, 'EDIÇÃO', 'sinistro', 3, '2023-06-12 15:45:00', 'Sinistro de saúde aprovado e pago'),
(3, 'CRIAÇÃO', 'beneficiario', 7, '2023-11-06 09:20:00', 'Beneficiário Miguel adicionado à apólice'),
(1, 'EDIÇÃO', 'apolice', 10, '2023-08-31 12:15:00', 'Apólice de viagem suspensa por falta de pagamento'),
(2, 'EDIÇÃO', 'sinistro', 5, '2023-08-20 14:30:00', 'Sinistro de viagem em análise'),
(3, 'CONSULTA_SENSÍVEL', 'pagamento', NULL, '2024-01-15 10:00:00', 'Consulta de pagamentos em atraso'),
(1, 'EXCLUSÃO', 'beneficiario', 3, '2024-02-10 16:45:00', 'Beneficiário removido a pedido do cliente'),
(2, 'CRIAÇÃO', 'sinistro', 7, '2023-12-03 17:30:00', 'Sinistro de doença grave registrado'),
(3, 'EDIÇÃO', 'cliente', 5, '2024-03-20 11:20:00', 'Atualização de endereço da cliente Juliana');

-- Inserção de 12 registros de histórico de apólices
INSERT INTO Historico_Apolice (id_apolice, campo_modificado, valor_antigo, valor_novo, id_usuario_responsavel, data_modificacao) VALUES
(4, 'status', 'Ativa', 'Cancelada', 1, '2023-03-12 10:45:00'),
(10, 'status', 'Ativa', 'Suspensa', 1, '2023-08-31 12:15:00'),
(8, 'status', 'Ativa', 'Vencida', 1, '2023-12-31 23:59:59'),
(1, 'valor_premio', '1200.00', '1250.00', 1, '2024-01-15 14:30:00'),
(2, 'status', 'Ativa', 'Suspensa', 2, '2024-02-20 09:15:00'),
(2, 'status', 'Suspensa', 'Ativa', 2, '2024-02-25 16:45:00'),
(13, 'valor_premio', '2200.00', '2300.00', 3, '2024-03-10 11:20:00'),
(5, 'valor_premio', '1100.00', '1150.00', 1, '2024-04-05 13:30:00'),
(6, 'valor_premio', '4500.00', '4600.00', 3, '2024-04-20 10:15:00'),
(9, 'status', 'Ativa', 'Suspensa', 2, '2024-05-10 14:45:00'),
(11, 'valor_premio', '8500.00', '8700.00', 1, '2024-05-15 16:30:00'),
(12, 'valor_premio', '1300.00', '1350.00', 3, '2024-05-20 12:00:00');

-- Inserção de 18 registros de pagamentos
INSERT INTO Pagamento (id_apolice, valor_pago, data_pagamento, status_pagamento) VALUES
(1, 1200.00, '2023-01-15', 'Pago'),
(1, 1250.00, '2024-01-20', 'Pago'),
(2, 3200.00, '2023-02-10', 'Pago'),
(2, 3200.00, '2024-02-28', 'Atrasado'),
(3, 2800.00, '2023-02-20', 'Pago'),
(3, 2800.00, '2024-02-25', 'Pago'),
(5, 1100.00, '2023-03-25', 'Pago'),
(5, 1150.00, '2024-04-10', 'Pago'),
(6, 4500.00, '2023-04-20', 'Pago'),
(6, 4600.00, '2024-04-25', 'Pendente'),
(7, 1450.00, '2023-05-12', 'Pago'),
(9, 3900.00, '2023-07-28', 'Pago'),
(9, 3900.00, '2024-05-15', 'Atrasado'),
(11, 8500.00, '2023-09-20', 'Pago'),
(11, 8700.00, '2024-05-20', 'Pago'),
(12, 1300.00, '2023-10-15', 'Pago'),
(12, 1350.00, '2024-05-25', 'Pago'),
(13, 2300.00, '2024-03-15', 'Pendente');

-- ===================================================================
-- CONSULTAS SQL ANALÍTICAS E OPERACIONAIS
-- ===================================================================

-- Consulta 1: Top 5 clientes com maior valor total segurado
SELECT
    c.id_cliente,
    c.nome AS nome_cliente,
    SUM(s.valor_segurado) AS valor_total_segurado
FROM
    cliente c
JOIN
    apolice ap ON c.id_cliente = ap.id_cliente
JOIN
    seguro s ON ap.id_seguro = s.id_seguro
WHERE
    ap.status = 'Ativa'
GROUP BY
    c.id_cliente, c.nome
ORDER BY
    valor_total_segurado DESC
LIMIT 5;

-- Consulta 2: Apólices com pagamentos em atraso
SELECT
    ap.id_apolice,
    c.nome AS nome_cliente,
    ap.data_emissao,
    ap.valor_premio,
    ap.status AS status_apolice,
    p.data_pagamento,
    p.valor_pago
FROM
    apolice ap
JOIN
    cliente c ON ap.id_cliente = c.id_cliente
JOIN
    Pagamento p ON ap.id_apolice = p.id_apolice
WHERE
    p.status_pagamento = 'Atrasado';

-- Consulta 3: Sinistros por tipo de seguro nos últimos 6 meses
SELECT
    s.tipo_seguro,
    COUNT(si.id_sinistro) AS quantidade_sinistros,
    AVG(s.valor_segurado) AS valor_medio_segurado
FROM
    sinistro si
JOIN
    apolice ap ON si.id_apolice = ap.id_apolice
JOIN
    seguro s ON ap.id_seguro = s.id_seguro
WHERE
    si.data_ocorrencia >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
GROUP BY
    s.tipo_seguro
ORDER BY
    quantidade_sinistros DESC;

-- Consulta 4: Histórico de alterações de status das apólices
SELECT
    ha.id_apolice,
    c.nome AS nome_cliente,
    ha.data_modificacao,
    ha.valor_antigo AS status_antigo,
    ha.valor_novo AS status_novo,
    u.nome_completo AS usuario_responsavel
FROM
    Historico_Apolice ha
JOIN
    Usuario u ON ha.id_usuario_responsavel = u.id_usuario
JOIN
    apolice ap ON ha.id_apolice = ap.id_apolice
JOIN
    cliente c ON ap.id_cliente = c.id_cliente
WHERE
    ha.campo_modificado = 'status'
    AND ha.data_modificacao >= DATE_SUB(CURDATE(), INTERVAL 3 MONTH)
ORDER BY
    ha.data_modificacao DESC;

-- Consulta 5: Análise financeira por cliente
SELECT
    c.nome AS nome_cliente,
    COUNT(ap.id_apolice) AS total_apolices,
    SUM(ap.valor_premio) AS total_premios,
    SUM(p.valor_pago) AS total_pago,
    SUM(ap.valor_premio) - COALESCE(SUM(p.valor_pago), 0) AS saldo_pendente
FROM
    cliente c
LEFT JOIN
    apolice ap ON c.id_cliente = ap.id_cliente
LEFT JOIN
    Pagamento p ON ap.id_apolice = p.id_apolice AND p.status_pagamento = 'Pago'
GROUP BY
    c.id_cliente, c.nome
HAVING
    total_apolices > 0
ORDER BY
    saldo_pendente DESC;

-- Consulta 6: Relatório de auditoria por usuário
SELECT
    u.nome_completo,
    u.perfil_acesso,
    COUNT(la.id_log) AS total_operacoes,
    COUNT(CASE WHEN la.operacao = 'CRIAÇÃO' THEN 1 END) AS total_criacoes,
    COUNT(CASE WHEN la.operacao = 'EDIÇÃO' THEN 1 END) AS total_edicoes,
    COUNT(CASE WHEN la.operacao = 'EXCLUSÃO' THEN 1 END) AS total_exclusoes,
    MAX(la.data_hora) AS ultima_atividade
FROM
    Usuario u
LEFT JOIN
    Log_Auditoria la ON u.id_usuario = la.id_usuario_responsavel
WHERE
    u.ativo = TRUE
GROUP BY
    u.id_usuario, u.nome_completo, u.perfil_acesso
ORDER BY
    total_operacoes DESC;

-- Consulta 7: Análise de sinistros por status
SELECT
    si.status,
    COUNT(*) AS quantidade,
    AVG(DATEDIFF(CURDATE(), si.data_ocorrencia)) AS dias_medio_pendencia,
    s.tipo_seguro,
    COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() AS percentual_total
FROM
    sinistro si
JOIN
    apolice ap ON si.id_apolice = ap.id_apolice
JOIN
    seguro s ON ap.id_seguro = s.id_seguro
GROUP BY
    si.status, s.tipo_seguro
ORDER BY
    quantidade DESC;

-- ===================================================================
-- DIAGRAMA ER TEXTUAL (RELACIONAMENTOS)
-- ===================================================================

/*
RELACIONAMENTOS DO SISTEMA:

1. CLIENTE (1) -----> (N) APOLICE
  - Um cliente pode ter várias apólices
  - Cada apólice pertence a um cliente

2. SEGURO (1) -----> (N) APOLICE
  - Um tipo de seguro pode estar em várias apólices
  - Cada apólice é de um tipo de seguro

3. APOLICE (1) -----> (N) SINISTRO
  - Uma apólice pode ter vários sinistros
  - Cada sinistro pertence a uma apólice

4. APOLICE (1) -----> (N) BENEFICIARIO
  - Uma apólice pode ter vários beneficiários
  - Cada beneficiário está ligado a uma apólice

5. APOLICE (1) -----> (N) PAGAMENTO
  - Uma apólice pode ter vários pagamentos
  - Cada pagamento pertence a uma apólice

6. APOLICE (1) -----> (N) HISTORICO_APOLICE
  - Uma apólice pode ter várias alterações registradas
  - Cada histórico pertence a uma apólice

7. USUARIO (1) -----> (N) LOG_AUDITORIA
  - Um usuário pode realizar várias operações
  - Cada log de auditoria é de um usuário

8. USUARIO (1) -----> (N) HISTORICO_APOLICE
  - Um usuário pode fazer várias alterações
  - Cada alteração é feita por um usuário

ENTIDADES PRINCIPAIS:
- CLIENTE: Dados pessoais dos segurados
- SEGURO: Tipos e características dos seguros
- APOLICE: Contratos de seguro emitidos
- SINISTRO: Ocorrências cobertas pelo seguro
- BENEFICIARIO: Pessoas que podem receber benefícios
- USUARIO: Usuários do sistema
- PAGAMENTO: Controle financeiro dos prêmios
- LOG_AUDITORIA: Rastreamento de operações
- HISTORICO_APOLICE: Histórico de alterações nas apólices
*/
