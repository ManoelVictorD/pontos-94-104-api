from fastapi.testclient import TestClient

from pontos_94_104_api.app import criar_app
from pontos_94_104_api.config import Config

CORPO = {
    "sexo": "feminino",
    "data_nascimento": "1967-01-01",
    "tempo_contribuicao_dias": 12410,
    "data_referencia": "2027-01-01",
}


def cliente(**kwargs) -> TestClient:  # type: ignore[no-untyped-def]
    return TestClient(criar_app(Config(limite_requisicoes_minuto=1000, **kwargs)))


def test_health_e_consulta_post_e_get() -> None:
    api = cliente()
    assert api.get("/health").json()["servico"] == "pontos-94-104-api"
    resposta = api.post("/v1/pontos", json=CORPO)
    assert resposta.status_code == 200
    assert resposta.json()["regra_2027"]["pontos_exigidos"] == 94
    assert resposta.json()["frescor"]["valido_ate"] == "2027-02-28"
    assert resposta.headers["x-content-type-options"] == "nosniff"
    via_get = api.get(
        "/v1/pontos",
        params={
            "sexo": "masculino",
            "data_nascimento": "1962-06-15",
            "tempo_contribuicao_dias": 13870,
            "data_referencia": "2027-01-01",
        },
    )
    assert via_get.json()["regra_2027"]["pontos_exigidos"] == 104


def test_regra_fontes_metodologia_mudancas_e_etag() -> None:
    api = cliente()
    regra = api.get("/v1/regra")
    assert regra.json()["regra"]["pontos_2027_feminino"] == 94
    assert "public" in regra.headers["cache-control"]
    etag = regra.headers["etag"]
    assert api.get("/v1/regra", headers={"if-none-match": etag}).status_code == 304
    fontes = api.get("/v1/fontes").json()["fontes"]
    assert any(fonte["id"] == "ec-103-2019-art-15-16" for fonte in fontes)
    assert api.get("/v1/metodologia").json()["modelo_declarado"]
    mudancas = api.get("/v1/mudancas", params={"desde": "2019.01.01"}).json()
    assert len(mudancas["mudancas"]) == 3
    # segunda leitura da regra vem do cache e aparece na auditoria
    api.get("/v1/regra")
    resumo = api.get("/v1/auditoria/resumo").json()
    assert resumo["cache"]["acertos"] >= 1
    assert resumo["contagens"]


def test_openapi_publicado() -> None:
    api = cliente()
    esquema = api.get("/openapi.json").json()
    assert "/v1/pontos" in esquema["paths"]
    assert "/v1/webhooks" in esquema["paths"]
    assert api.get("/docs").status_code == 200


def test_erros_sem_eco_e_limites() -> None:
    api = cliente()
    inválida = api.post("/v1/pontos", json={**CORPO, "sexo": "segredo-xyz"})
    assert inválida.status_code == 422
    assert "segredo-xyz" not in inválida.text
    assert api.get("/v1/inexistente").status_code == 404
    assert api.delete("/v1/regra").status_code == 405
    pequena = cliente(tamanho_maximo_corpo_bytes=1024)
    grande = pequena.post("/v1/pontos", content=b"x" * 4096, headers={"content-length": "4096"})
    assert grande.status_code == 413
    limitada = TestClient(criar_app(Config(limite_requisicoes_minuto=2)))
    limitada.get("/health")
    limitada.get("/health")
    assert limitada.get("/health").status_code == 429


def test_webhook_registro_sem_segredo_e_erro() -> None:
    api = cliente()
    registro = api.post(
        "/v1/webhooks",
        json={
            "url": "https://exemplo.com.br/hooks/pontos",
            "eventos": ["regra.atualizada"],
            "segredo": "segredo-de-teste-123456",
        },
    )
    assert registro.status_code == 201
    assert "segredo-de-teste" not in registro.text
    assinatura_id = registro.json()["assinatura"]["id"]
    lista = api.get("/v1/webhooks").json()["assinaturas"]
    assert lista[0]["id"] == assinatura_id
    assert api.post("/v1/webhooks/inexistente/disparar-teste").status_code == 404
    assert api.post("/v1/webhooks/inexistente/disparar-mudancas").status_code == 404
    recusado = api.post(
        "/v1/webhooks",
        json={"url": "http://127.0.0.1/hook", "eventos": ["regra.teste"], "segredo": "x" * 20},
    )
    assert recusado.status_code == 422


def test_engano_de_cache_e_confusao_de_caminho() -> None:
    """ESP-11: sufixo estatico em rota com valor nunca vira cache publico."""
    api = cliente()
    consulta = api.post("/v1/pontos", json=CORPO)
    assert consulta.headers["cache-control"] == "no-store"
    for caminho in ("/v1/pontos.css", "/v1/webhooks.css", "/v1/pontos/extra.css"):
        resposta = api.get(caminho)
        assert resposta.status_code == 404, caminho
        assert resposta.headers["cache-control"] == "no-store", caminho
    # Cache publico fica so na regra publica, sem valor de consulta.
    assert "public" in api.get("/v1/regra").headers["cache-control"]
