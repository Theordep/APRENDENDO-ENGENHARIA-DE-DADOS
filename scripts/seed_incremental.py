#!/usr/bin/env python3
"""Insere pedidos novos para demonstração de carga incremental na A3."""

from __future__ import annotations

import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from faker import Faker
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from entregasatc.config import sqlalchemy_url  # noqa: E402

N_PEDIDOS = int(sys.argv[1]) if len(sys.argv) > 1 else 80


def main() -> int:
    fake = Faker("pt_BR")
    engine = create_engine(sqlalchemy_url())

    with engine.begin() as conn:
        clientes = [r[0] for r in conn.execute(text("SELECT id_cliente FROM clientes LIMIT 500"))]
        restaurantes = [r[0] for r in conn.execute(text("SELECT id_restaurante FROM restaurantes"))]
        entregadores = [r[0] for r in conn.execute(text("SELECT id_entregador FROM entregadores"))]
        cardapio = conn.execute(
            text("SELECT id_item, id_restaurante, preco FROM cardapio")
        ).fetchall()

    menu_por_rest: dict[int, list] = {}
    for id_item, id_rest, preco in cardapio:
        menu_por_rest.setdefault(id_rest, []).append((id_item, float(preco)))

    pedidos = []
    base_date = datetime.now() - timedelta(hours=2)
    for i in range(N_PEDIDOS):
        id_rest = random.choice(restaurantes)
        pedidos.append(
            {
                "id_cliente": random.choice(clientes),
                "id_restaurante": id_rest,
                "id_entregador": random.choice(entregadores),
                "id_cupom": None,
                "data_pedido": base_date + timedelta(minutes=i * 3),
                "status": "ENTREGUE",
            }
        )

    with engine.begin() as conn:
        for p in pedidos:
            result = conn.execute(
                text(
                    """
                    INSERT INTO pedidos
                    (id_cliente, id_restaurante, id_entregador, id_cupom, data_pedido, status,
                     valor_itens, taxa_entrega, desconto, valor_total, tempo_entrega_min, data_entrega)
                    VALUES
                    (:id_cliente, :id_restaurante, :id_entregador, :id_cupom, :data_pedido, :status,
                     0, 0, 0, 0, NULL, NULL)
                    RETURNING id_pedido
                    """
                ),
                p,
            )
            id_pedido = result.scalar_one()
            menu = menu_por_rest.get(p["id_restaurante"], cardapio[:3])
            item_id, preco = random.choice(menu)
            qtd = random.randint(1, 3)
            subtotal = Decimal(str(preco * qtd))
            taxa = Decimal("7.99")
            total = subtotal + taxa
            tempo = random.randint(20, 45)
            data_entrega = p["data_pedido"] + timedelta(minutes=tempo)

            conn.execute(
                text(
                    """
                    INSERT INTO itens_pedido (id_pedido, id_item, quantidade, preco_unitario, subtotal)
                    VALUES (:id_pedido, :id_item, :qtd, :preco, :subtotal)
                    """
                ),
                {
                    "id_pedido": id_pedido,
                    "id_item": item_id,
                    "qtd": qtd,
                    "preco": preco,
                    "subtotal": float(subtotal),
                },
            )
            conn.execute(
                text(
                    """
                    UPDATE pedidos SET valor_itens=:vi, taxa_entrega=:te, valor_total=:vt,
                    tempo_entrega_min=:t, data_entrega=:de WHERE id_pedido=:id
                    """
                ),
                {
                    "vi": float(subtotal),
                    "te": float(taxa),
                    "vt": float(total),
                    "t": tempo,
                    "de": data_entrega,
                    "id": id_pedido,
                },
            )
            conn.execute(
                text(
                    """
                    INSERT INTO pagamentos (id_pedido, forma_pagamento, status_pagamento, valor_pago, dt_pagamento)
                    VALUES (:id_pedido, 'PIX', 'APROVADO', :valor, :dt)
                    """
                ),
                {"id_pedido": id_pedido, "valor": float(total), "dt": p["data_pedido"]},
            )
            conn.execute(
                text(
                    """
                    INSERT INTO avaliacoes (id_pedido, nota_restaurante, nota_entrega, nota_geral, dt_avaliacao)
                    VALUES (:id_pedido, :nota, :nota, :nota, :dt)
                    """
                ),
                {
                    "id_pedido": id_pedido,
                    "nota": round(random.uniform(4.0, 5.0), 1),
                    "dt": data_entrega,
                },
            )

        # Simula SCD2: altera endereço de 5 clientes
        for cid in random.sample(clientes, min(5, len(clientes))):
            conn.execute(
                text("UPDATE enderecos_cliente SET principal=false WHERE id_cliente=:cid"),
                {"cid": cid},
            )
            conn.execute(
                text(
                    """
                    INSERT INTO enderecos_cliente
                    (id_cliente, logradouro, numero, bairro, cidade, cep, principal)
                    VALUES (:cid, :log, '100', :bairro, 'Criciúma', '88800-000', true)
                    """
                ),
                {
                    "cid": cid,
                    "log": fake.street_name(),
                    "bairro": random.choice(["Centro", "Michel", "São Luiz"]),
                },
            )

    print(f"Inseridos {N_PEDIDOS} pedidos incrementais + 5 alterações de endereço (SCD2).")
    print("Execute: uv run python scripts/run_pipeline.py --incremental")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
