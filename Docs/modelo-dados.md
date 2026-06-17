# Modelo de Dados

## Origem (12 tabelas)

`pedidos`, `itens_pedido`, `clientes`, `restaurantes`, `cardapio`, `entregadores`, `pagamentos`, `avaliacoes`, `cupons`, `zonas_entrega`, `categorias_restaurante`, `enderecos_cliente`.

## Gold — Star Schema

- **Fato:** `fato_pedidos`
- **Dimensões:** `dim_tempo`, `dim_cliente`, `dim_restaurante`, `dim_entregador`, `dim_pagamento`

DDL de referência: `Docs/gerenciamento-projeto/sql/`
