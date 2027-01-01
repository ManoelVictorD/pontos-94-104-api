from datetime import date

from pontos_94_104_api.core.pontos import Entrada, consultar, pontos_exigidos


def test_tabela_pontos_por_ano():
    esperado = {
        ("feminino", 2025): 92,
        ("feminino", 2026): 93,
        ("feminino", 2027): 94,
        ("masculino", 2025): 102,
        ("masculino", 2026): 103,
        ("masculino", 2027): 104,
    }
    for (sexo, ano), pontos in esperado.items():
        assert pontos_exigidos(sexo, ano) == pontos


def test_fechamento_mais_cedo_2027():
    r = consultar(Entrada("feminino", date(1967, 1, 1), 34 * 365, date(2027, 1, 1)))
    assert r["fechamento_mais_cedo"] == {"via": "idade_progressiva", "data": "2027-01-01"}
