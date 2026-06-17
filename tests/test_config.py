from entregasatc.config import BUCKETS, OLTP_TABLES


def test_buckets_medalhao():
    assert BUCKETS["landing"] == "landing-zone"
    assert BUCKETS["gold"] == "gold"


def test_origem_minimo_10_tabelas():
    assert len(OLTP_TABLES) >= 10
