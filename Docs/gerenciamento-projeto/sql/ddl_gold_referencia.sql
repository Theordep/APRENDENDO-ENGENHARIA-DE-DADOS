-- =============================================================================
-- EntregaSATC — DDL de Referência Camada Gold
-- Uso: consumo via dashboard (Postgres espelho) ou documentação
-- Formato físico no lake: Delta Lake (bucket gold no MinIO)
-- Documentação: Docs/gerenciamento-projeto/06-modelo-dimensional-gold.md
-- =============================================================================

-- Database sugerido para espelho de consumo: entregasatc_consumo

-- -----------------------------------------------------------------------------
-- Dimensão Tempo
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_tempo (
    sk_tempo           INT PRIMARY KEY,          -- formato YYYYMMDD
    data               DATE NOT NULL UNIQUE,
    ano                INT NOT NULL,
    mes                INT NOT NULL,
    nome_mes           VARCHAR(15) NOT NULL,
    dia                INT NOT NULL,
    nome_dia_semana    VARCHAR(15) NOT NULL,
    numero_dia_semana  INT NOT NULL,
    trimestre          INT NOT NULL,
    semestre           INT NOT NULL
);

-- -----------------------------------------------------------------------------
-- Dimensão Cliente (SCD Tipo 2)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_cliente (
    sk_cliente         SERIAL PRIMARY KEY,
    nk_cliente         INT NOT NULL,
    nome               VARCHAR(150) NOT NULL,
    email              VARCHAR(180),
    cidade             VARCHAR(100),
    bairro             VARCHAR(100),
    logradouro         VARCHAR(200),
    dt_inicio          DATE NOT NULL,
    dt_fim             DATE NOT NULL DEFAULT '9999-12-31',
    flag_atual         BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_dim_cliente_nk ON dim_cliente (nk_cliente);
CREATE INDEX IF NOT EXISTS idx_dim_cliente_atual ON dim_cliente (nk_cliente, flag_atual);

-- -----------------------------------------------------------------------------
-- Dimensão Restaurante (SCD Tipo 2)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_restaurante (
    sk_restaurante     SERIAL PRIMARY KEY,
    nk_restaurante     INT NOT NULL,
    nome               VARCHAR(120) NOT NULL,
    categoria          VARCHAR(80),
    taxa_comissao      DECIMAL(5, 2),
    status             VARCHAR(20),
    dt_inicio          DATE NOT NULL,
    dt_fim             DATE NOT NULL DEFAULT '9999-12-31',
    flag_atual         BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE INDEX IF NOT EXISTS idx_dim_restaurante_nk ON dim_restaurante (nk_restaurante);

-- -----------------------------------------------------------------------------
-- Dimensão Entregador (SCD Tipo 1)
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_entregador (
    sk_entregador      SERIAL PRIMARY KEY,
    nk_entregador      INT NOT NULL UNIQUE,
    nome               VARCHAR(150) NOT NULL,
    veiculo            VARCHAR(20),
    zona               VARCHAR(100)
);

-- -----------------------------------------------------------------------------
-- Dimensão Pagamento
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS dim_pagamento (
    sk_pagamento       SERIAL PRIMARY KEY,
    forma_pagamento    VARCHAR(20) NOT NULL,
    status_pagamento   VARCHAR(20) NOT NULL,
    UNIQUE (forma_pagamento, status_pagamento)
);

-- -----------------------------------------------------------------------------
-- Fato Pedidos
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS fato_pedidos (
    sk_fato_pedido     BIGSERIAL PRIMARY KEY,
    nk_pedido          BIGINT NOT NULL UNIQUE,
    sk_tempo           INT NOT NULL REFERENCES dim_tempo (sk_tempo),
    sk_cliente         INT NOT NULL REFERENCES dim_cliente (sk_cliente),
    sk_restaurante     INT NOT NULL REFERENCES dim_restaurante (sk_restaurante),
    sk_entregador      INT NOT NULL REFERENCES dim_entregador (sk_entregador),
    sk_pagamento       INT NOT NULL REFERENCES dim_pagamento (sk_pagamento),
    qtd_itens          INT NOT NULL DEFAULT 0,
    valor_itens        DECIMAL(10, 2) NOT NULL,
    taxa_entrega       DECIMAL(10, 2) NOT NULL,
    desconto           DECIMAL(10, 2) NOT NULL,
    valor_total        DECIMAL(10, 2) NOT NULL,
    tempo_entrega_min  INT,
    nota_avaliacao     DECIMAL(2, 1),
    flag_cancelado     BOOLEAN NOT NULL DEFAULT FALSE,
    dt_carga           TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_fato_pedidos_tempo ON fato_pedidos (sk_tempo);
CREATE INDEX IF NOT EXISTS idx_fato_pedidos_cliente ON fato_pedidos (sk_cliente);

-- -----------------------------------------------------------------------------
-- Checkpoint — carga incremental
-- -----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS checkpoint_fato_pedidos (
    nome_processo            VARCHAR(60) PRIMARY KEY DEFAULT 'fato_pedidos',
    ultima_data_processada   DATE,
    ultimo_id_processado     BIGINT,
    atualizado_em            TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO checkpoint_fato_pedidos (nome_processo, ultima_data_processada, ultimo_id_processado)
VALUES ('fato_pedidos', '2020-01-01', 0)
ON CONFLICT (nome_processo) DO NOTHING;
