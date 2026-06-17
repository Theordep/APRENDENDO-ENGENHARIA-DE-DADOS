#!/usr/bin/env python3
"""Gera massa de dados fictícia para o banco origem EntregaSATC."""

from __future__ import annotations

import os
import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from faker import Faker
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

ROOT = Path(__file__).resolve().parents[1]
DDL_PATH = ROOT / "Docs/gerenciamento-projeto/sql/ddl_origem_postgresql.sql"

DEFAULT_DATABASE_URL = (
    "postgresql://entregasatc:entregasatc_dev@localhost:5433/entregasatc"
)

CATEGORIAS = [
    ("Pizza", "Pizzarias e massas"),
    ("Japonesa", "Sushi e temaki"),
    ("Lanches", "Hamburguerias e sanduíches"),
    ("Brasileira", "Comida caseira"),
    ("Saudável", "Saladas e bowls"),
    ("Doces", "Sobremesas e açaí"),
    ("Árabe", "Esfiha e quibe"),
    ("Italiana", "Massas e risotos"),
    ("Chinesa", "Yakisoba e dim sum"),
    ("Vegetariana", "Opções sem carne"),
]

BAIRROS = [
    ("Centro", 4.99),
    ("Michel", 5.99),
    ("São Luiz", 6.49),
    ("Próspera", 5.49),
    ("Pinheirinho", 7.99),
    ("Milanese", 6.99),
    ("Cidade Nova", 5.99),
    ("Argentina", 6.49),
    ("Nossa Senhora da Salete", 7.49),
    ("Santa Bárbara", 8.49),
]

STATUS_PEDIDO = ["ENTREGUE", "ENTREGUE", "ENTREGUE", "ENTREGUE", "CANCELADO", "EM_TRANSITO", "PREPARANDO"]
FORMAS_PAGAMENTO = ["PIX", "CARTAO", "DINHEIRO"]


def get_engine() -> Engine:
    url = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    return create_engine(url, future=True)


def apply_ddl(engine: Engine) -> None:
    raw = DDL_PATH.read_text(encoding="utf-8")
    lines = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        lines.append(line)
    ddl = "\n".join(lines)
    statements = [s.strip() for s in ddl.split(";") if s.strip()]
    with engine.begin() as conn:
        for statement in statements:
            if statement.upper().startswith("CREATE"):
                conn.execute(text(statement))


def seed_categorias(conn) -> None:
    conn.execute(
        text(
            "INSERT INTO categorias_restaurante (nome, descricao) VALUES (:nome, :descricao)"
        ),
        [{"nome": n, "descricao": d} for n, d in CATEGORIAS],
    )


def seed_zonas(conn) -> None:
    conn.execute(
        text(
            "INSERT INTO zonas_entrega (nome_bairro, cidade, taxa_entrega) "
            "VALUES (:nome_bairro, 'Criciúma', :taxa_entrega)"
        ),
        [{"nome_bairro": b, "taxa_entrega": t} for b, t in BAIRROS],
    )


def seed_cupons(conn, fake: Faker) -> list[int]:
    cupons = []
    for i in range(30):
        cupons.append(
            {
                "codigo": f"CUPOM{100 + i}",
                "descricao": fake.sentence(nb_words=4),
                "percentual": random.choice([5, 10, 15, None]),
                "valor_fixo": random.choice([None, 5, 10, 15]),
                "dt_inicio": fake.date_between(start_date="-3y", end_date="-1y"),
                "dt_fim": fake.date_between(start_date="-1y", end_date="+1y"),
                "ativo": random.random() > 0.2,
            }
        )
    conn.execute(
        text(
            """
            INSERT INTO cupons (codigo, descricao, percentual, valor_fixo, dt_inicio, dt_fim, ativo)
            VALUES (:codigo, :descricao, :percentual, :valor_fixo, :dt_inicio, :dt_fim, :ativo)
            """
        ),
        cupons,
    )
    return [row[0] for row in conn.execute(text("SELECT id_cupom FROM cupons ORDER BY id_cupom"))]


def seed_restaurantes(conn, fake: Faker) -> list[int]:
    rows = []
    for i in range(50):
        rows.append(
            {
                "id_categoria": random.randint(1, len(CATEGORIAS)),
                "id_zona": random.randint(1, len(BAIRROS)),
                "nome_fantasia": f"{fake.company()} {random.choice(['Grill', 'Kitchen', 'Express', 'Food'])}",
                "razao_social": fake.company(),
                "cnpj": fake.cnpj(),
                "taxa_comissao": round(random.uniform(10, 25), 2),
                "status": random.choice(["ATIVO", "ATIVO", "ATIVO", "INATIVO"]),
            }
        )
    conn.execute(
        text(
            """
            INSERT INTO restaurantes
            (id_categoria, id_zona, nome_fantasia, razao_social, cnpj, taxa_comissao, status)
            VALUES
            (:id_categoria, :id_zona, :nome_fantasia, :razao_social, :cnpj, :taxa_comissao, :status)
            """
        ),
        rows,
    )
    return [row[0] for row in conn.execute(text("SELECT id_restaurante FROM restaurantes ORDER BY id_restaurante"))]


def seed_cardapio(conn, restaurante_ids: list[int], fake: Faker) -> list[dict]:
    itens = []
    for rid in restaurante_ids:
        for _ in range(random.randint(4, 8)):
            itens.append(
                {
                    "id_restaurante": rid,
                    "nome_item": fake.catch_phrase()[:120],
                    "descricao": fake.text(max_nb_chars=120),
                    "preco": round(random.uniform(12, 89), 2),
                    "disponivel": random.random() > 0.05,
                }
            )
    conn.execute(
        text(
            """
            INSERT INTO cardapio (id_restaurante, nome_item, descricao, preco, disponivel)
            VALUES (:id_restaurante, :nome_item, :descricao, :preco, :disponivel)
            """
        ),
        itens,
    )
    rows = conn.execute(
        text("SELECT id_item, id_restaurante, preco FROM cardapio ORDER BY id_item")
    )
    return [{"id_item": r[0], "id_restaurante": r[1], "preco": float(r[2])} for r in rows]


def seed_clientes(conn, fake: Faker, n: int = 800) -> list[int]:
    rows = [
        {
            "nome": fake.name(),
            "email": fake.unique.email(),
            "telefone": fake.phone_number()[:20],
            "cpf": fake.cpf(),
        }
        for _ in range(n)
    ]
    conn.execute(
        text(
            "INSERT INTO clientes (nome, email, telefone, cpf) "
            "VALUES (:nome, :email, :telefone, :cpf)"
        ),
        rows,
    )
    return [row[0] for row in conn.execute(text("SELECT id_cliente FROM clientes ORDER BY id_cliente"))]


def seed_enderecos(conn, cliente_ids: list[int], fake: Faker) -> None:
    rows = []
    for cid in cliente_ids:
        qtd = random.choice([1, 1, 1, 2])
        for idx in range(qtd):
            rows.append(
                {
                    "id_cliente": cid,
                    "logradouro": fake.street_name(),
                    "numero": str(random.randint(1, 2500)),
                    "bairro": random.choice(BAIRROS)[0],
                    "cidade": "Criciúma",
                    "cep": fake.postcode(),
                    "complemento": f"Apto {random.randint(1, 200)}" if random.random() > 0.6 else None,
                    "principal": idx == 0,
                }
            )
    conn.execute(
        text(
            """
            INSERT INTO enderecos_cliente
            (id_cliente, logradouro, numero, bairro, cidade, cep, complemento, principal)
            VALUES
            (:id_cliente, :logradouro, :numero, :bairro, :cidade, :cep, :complemento, :principal)
            """
        ),
        rows,
    )


def seed_entregadores(conn, fake: Faker, n: int = 100) -> list[int]:
    rows = [
        {
            "id_zona": random.randint(1, len(BAIRROS)),
            "nome": fake.name(),
            "cpf": fake.cpf(),
            "telefone": fake.phone_number()[:20],
            "veiculo": random.choice(["MOTO", "MOTO", "BICICLETA", "CARRO"]),
            "status": random.choice(["ATIVO", "ATIVO", "INATIVO"]),
        }
        for _ in range(n)
    ]
    conn.execute(
        text(
            """
            INSERT INTO entregadores (id_zona, nome, cpf, telefone, veiculo, status)
            VALUES (:id_zona, :nome, :cpf, :telefone, :veiculo, :status)
            """
        ),
        rows,
    )
    return [row[0] for row in conn.execute(text("SELECT id_entregador FROM entregadores ORDER BY id_entregador"))]


def random_pedido_datetime(fake: Faker) -> datetime:
  start = datetime(2023, 1, 1)
  end = datetime(2026, 6, 10, 23, 59, 59)
  return fake.date_time_between(start_date=start, end_date=end)


def seed_pedidos_e_relacionados(
    conn,
    fake: Faker,
    cliente_ids: list[int],
    restaurante_ids: list[int],
    entregador_ids: list[int],
    cupom_ids: list[int],
    cardapio_por_restaurante: dict[int, list[dict]],
    n_pedidos: int = 12000,
) -> None:
    pedidos_batch: list[dict] = []
    for _ in range(n_pedidos):
        data_pedido = random_pedido_datetime(fake)
        status = random.choice(STATUS_PEDIDO)
        pedidos_batch.append(
            {
                "id_cliente": random.choice(cliente_ids),
                "id_restaurante": random.choice(restaurante_ids),
                "id_entregador": random.choice(entregador_ids),
                "id_cupom": random.choice(cupom_ids + [None] * 8),
                "data_pedido": data_pedido,
                "status": status,
            }
        )

    conn.execute(
        text(
            """
            INSERT INTO pedidos
            (id_cliente, id_restaurante, id_entregador, id_cupom, data_pedido, status,
             valor_itens, taxa_entrega, desconto, valor_total, tempo_entrega_min, data_entrega)
            VALUES
            (:id_cliente, :id_restaurante, :id_entregador, :id_cupom, :data_pedido, :status,
             0, 0, 0, 0, NULL, NULL)
            """
        ),
        pedidos_batch,
    )
    inserted = conn.execute(
        text("SELECT id_pedido, id_restaurante, data_pedido, status FROM pedidos ORDER BY id_pedido")
    ).fetchall()

    itens_rows: list[dict] = []
    pagamentos_rows: list[dict] = []
    avaliacoes_rows: list[dict] = []
    pedido_updates: list[dict] = []

    for id_pedido, id_restaurante, data_pedido, status in inserted:
        menu = cardapio_por_restaurante.get(id_restaurante, [])
        if not menu:
            menu = [m for items in cardapio_por_restaurante.values() for m in items[:3]]

        qtd_itens_pedido = random.randint(1, 5)
        valor_itens = Decimal("0")
        for _ in range(qtd_itens_pedido):
            item = random.choice(menu)
            qtd = random.randint(1, 3)
            preco = Decimal(str(item["preco"]))
            subtotal = preco * qtd
            valor_itens += subtotal
            itens_rows.append(
                {
                    "id_pedido": id_pedido,
                    "id_item": item["id_item"],
                    "quantidade": qtd,
                    "preco_unitario": preco,
                    "subtotal": subtotal,
                }
            )

        taxa_entrega = Decimal(str(round(random.uniform(4.99, 12.99), 2)))
        desconto = Decimal("0")
        if random.random() < 0.15:
            desconto = Decimal(str(round(float(valor_itens) * random.uniform(0.05, 0.15), 2)))
        valor_total = valor_itens + taxa_entrega - desconto

        tempo_entrega = None
        data_entrega = None
        if status == "ENTREGUE":
            tempo_entrega = random.randint(18, 75)
            data_entrega = data_pedido + timedelta(minutes=tempo_entrega)
        elif status == "EM_TRANSITO":
            tempo_entrega = random.randint(20, 50)

        pedido_updates.append(
            {
                "id_pedido": id_pedido,
                "valor_itens": valor_itens,
                "taxa_entrega": taxa_entrega,
                "desconto": desconto,
                "valor_total": valor_total,
                "tempo_entrega_min": tempo_entrega,
                "data_entrega": data_entrega,
            }
        )

        pagamentos_rows.append(
            {
                "id_pedido": id_pedido,
                "forma_pagamento": random.choice(FORMAS_PAGAMENTO),
                "status_pagamento": "ESTORNADO" if status == "CANCELADO" else "APROVADO",
                "valor_pago": valor_total,
                "dt_pagamento": data_pedido,
            }
        )

        if status == "ENTREGUE" and random.random() > 0.12:
            nota = round(random.uniform(3.0, 5.0), 1)
            avaliacoes_rows.append(
                {
                    "id_pedido": id_pedido,
                    "nota_restaurante": nota,
                    "nota_entrega": round(max(1.0, min(5.0, nota + random.uniform(-0.5, 0.5))), 1),
                    "nota_geral": nota,
                    "comentario": fake.sentence(nb_words=8)[:500],
                    "dt_avaliacao": data_entrega or data_pedido,
                }
            )

    conn.execute(
        text(
            """
            UPDATE pedidos SET
                valor_itens = :valor_itens,
                taxa_entrega = :taxa_entrega,
                desconto = :desconto,
                valor_total = :valor_total,
                tempo_entrega_min = :tempo_entrega_min,
                data_entrega = :data_entrega
            WHERE id_pedido = :id_pedido
            """
        ),
        pedido_updates,
    )

    conn.execute(
        text(
            """
            INSERT INTO itens_pedido
            (id_pedido, id_item, quantidade, preco_unitario, subtotal)
            VALUES (:id_pedido, :id_item, :quantidade, :preco_unitario, :subtotal)
            """
        ),
        itens_rows,
    )

    conn.execute(
        text(
            """
            INSERT INTO pagamentos
            (id_pedido, forma_pagamento, status_pagamento, valor_pago, dt_pagamento)
            VALUES (:id_pedido, :forma_pagamento, :status_pagamento, :valor_pago, :dt_pagamento)
            """
        ),
        pagamentos_rows,
    )

    if avaliacoes_rows:
        conn.execute(
            text(
                """
                INSERT INTO avaliacoes
                (id_pedido, nota_restaurante, nota_entrega, nota_geral, comentario, dt_avaliacao)
                VALUES
                (:id_pedido, :nota_restaurante, :nota_entrega, :nota_geral, :comentario, :dt_avaliacao)
                """
            ),
            avaliacoes_rows,
        )


def print_counts(engine: Engine) -> None:
    tables = [
        "categorias_restaurante",
        "zonas_entrega",
        "cupons",
        "restaurantes",
        "cardapio",
        "clientes",
        "enderecos_cliente",
        "entregadores",
        "pedidos",
        "itens_pedido",
        "pagamentos",
        "avaliacoes",
    ]
    print("\n=== Contagem de registros ===")
    with engine.connect() as conn:
        for table in tables:
            count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
            print(f"  {table:25} {count:>8}")
        print("\n=== Pedidos por ano ===")
        rows = conn.execute(
            text(
                """
                SELECT EXTRACT(YEAR FROM data_pedido)::INT AS ano, COUNT(*) AS total
                FROM pedidos GROUP BY 1 ORDER BY 1
                """
            )
        ).fetchall()
        for ano, total in rows:
            print(f"  {ano}: {total}")


def main() -> int:
    fake = Faker("pt_BR")
    Faker.seed(42)
    random.seed(42)

    print(f"Projeto: {ROOT}")
    print(f"DDL: {DDL_PATH}")

    engine = get_engine()
    print("Aplicando DDL...")
    apply_ddl(engine)

    print("Gerando dados...")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE avaliacoes, pagamentos, itens_pedido, pedidos, "
                          "enderecos_cliente, entregadores, clientes, cardapio, restaurantes, "
                          "cupons, zonas_entrega, categorias_restaurante RESTART IDENTITY CASCADE"))
        seed_categorias(conn)
        seed_zonas(conn)
        cupom_ids = seed_cupons(conn, fake)
        restaurante_ids = seed_restaurantes(conn, fake)
        cardapio = seed_cardapio(conn, restaurante_ids, fake)
        cardapio_por_restaurante: dict[int, list[dict]] = {}
        for item in cardapio:
            cardapio_por_restaurante.setdefault(item["id_restaurante"], []).append(item)
        cliente_ids = seed_clientes(conn, fake)
        seed_enderecos(conn, cliente_ids, fake)
        entregador_ids = seed_entregadores(conn, fake)
        seed_pedidos_e_relacionados(
            conn,
            fake,
            cliente_ids,
            restaurante_ids,
            entregador_ids,
            cupom_ids,
            cardapio_por_restaurante,
            n_pedidos=12000,
        )

    print_counts(engine)
    print("\nSeed concluído com sucesso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
