import pytest

from pontos_94_104_api.core.pontos import (
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    idade_minima_meses,
    mudancas_desde,
    pontos_exigidos,
)


def consulta(**kw):
    base = {
        "sexo": "feminino",
        "data_nascimento": "1967-01-01",
        "tempo_contribuicao_dias": 34 * 365,
        "data_referencia": "2027-01-01",
    }
    base.update(kw)
    return consultar(entrada_de_dict(base))


def test_exigencias_2026_e_2027():
    assert pontos_exigidos("feminino", 2026) == 93
    assert pontos_exigidos("feminino", 2027) == 94
    assert pontos_exigidos("masculino", 2026) == 103
    assert pontos_exigidos("masculino", 2027) == 104
    assert idade_minima_meses("feminino", 2027) == 720
    assert idade_minima_meses("masculino", 2027) == 780
    assert pontos_exigidos("feminino", 2040) == 100
    assert pontos_exigidos("masculino", 2040) == 105
    with pytest.raises(ErroDeEntrada):
        pontos_exigidos("x", 2027)
    with pytest.raises(ErroDeEntrada):
        idade_minima_meses("x", 2027)


def test_fechou_2026_e_fecha_2027():
    r = consulta()
    assert r["regra_2026"]["fechada_ate_2026_12_31"] is True
    assert r["regra_2027"]["pontos_exigidos"] == 94
    assert r["regra_2027"]["data_fechamento"] == "2027-01-05"
    assert r["idade_progressiva"]["data_fechamento"] == "2027-01-01"
    assert r["fechamento_mais_cedo"]["via"] == "idade_progressiva"
    assert r["pontos_atuais"] == pytest.approx(93.9787, abs=0.001)


def test_homem_nao_fechou_2026():
    r = consulta(sexo="masculino", data_nascimento="1962-06-15", tempo_contribuicao_dias=38 * 365)
    assert r["regra_2026"]["fechada_ate_2026_12_31"] is True or r["pontos_atuais"] > 100
    r2 = consulta(sexo="masculino", data_nascimento="1965-01-01", tempo_contribuicao_dias=35 * 365)
    assert r2["regra_2026"]["fechada_ate_2026_12_31"] is False
    assert any("2026 nao fechou" in a for a in r2["avisos"])
    assert r2["data_fechamento_pontos"] is not None


def test_sem_projecao_e_falta_contribuicao():
    r = consulta(
        sexo="masculino",
        data_nascimento="1963-01-01",
        tempo_contribuicao_dias=20 * 365,
        projeta_contribuicao=False,
    )
    assert r["falta_contribuicao_dias"] > 0
    assert r["data_fechamento_pontos"] is None
    assert any("sem novas contribuicoes" in a for a in r["avisos"])


def test_entrada_invalida():
    for dados in (
        {"sexo": "x", "data_nascimento": "1967-01-01", "tempo_contribuicao_dias": 100},
        {"sexo": "feminino", "data_nascimento": "10/03/1967", "tempo_contribuicao_dias": 100},
        {"sexo": "feminino", "data_nascimento": "1967-01-01", "tempo_contribuicao_dias": True},
        {"sexo": "feminino", "data_nascimento": "1967-01-01", "tempo_contribuicao_dias": -1},
        {"sexo": "feminino", "data_nascimento": "2015-01-01", "tempo_contribuicao_dias": 100},
        {
            "sexo": "feminino",
            "data_nascimento": "1967-01-01",
            "tempo_contribuicao_dias": 100,
            "extra": 1,
        },
        {"sexo": "feminino", "data_nascimento": "1967-01-01"},
        "lixo",
    ):
        with pytest.raises(ErroDeEntrada):
            entrada_de_dict(dados)
    with pytest.raises(ErroDeEntrada):
        consulta(data_referencia="2010-01-01")
    with pytest.raises(ErroDeEntrada):
        consulta(projeta_contribuicao="sim")


def test_mudancas_desde():
    assert len(mudancas_desde(None)["mudancas"]) == 3
    assert mudancas_desde("2026.12.31")["mudancas"][0]["versao_dados"] == "2027.01.01"
    with pytest.raises(ErroDeEntrada):
        mudancas_desde("ontem")
