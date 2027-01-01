import io
import json
import subprocess
import time
from datetime import date
from pathlib import Path

import pytest

from pontos_94_104_api.cli import main
from pontos_94_104_api.config import Config
from pontos_94_104_api.core import dados as modulo_dados
from pontos_94_104_api.core.dados import carregar_frescor, carregar_regra, frescor_vencido
from pontos_94_104_api.core.pontos import consultar, entrada_de_dict

RAIZ = Path(__file__).resolve().parents[1]
CORPO = {
    "sexo": "feminino",
    "data_nascimento": "1967-01-01",
    "tempo_contribuicao_dias": 12410,
    "data_referencia": "2027-01-01",
}


def test_cli_consultar_flags_arquivo_e_stdin(tmp_path: Path, capsys, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    assert (
        main(
            [
                "consultar",
                "--sexo",
                "feminino",
                "--data-nascimento",
                "1967-01-01",
                "--tempo-contribuicao-dias",
                "12410",
                "--data-referencia",
                "2027-01-01",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["pontos_exigidos_ano_referencia"] == 94
    entrada = tmp_path / "entrada.json"
    entrada.write_text(json.dumps(CORPO), encoding="utf-8")
    assert main(["consultar", "--entrada", str(entrada)]) == 0
    capsys.readouterr()
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(CORPO)))
    assert main(["consultar"]) == 0
    capsys.readouterr()
    monkeypatch.setattr("sys.stdin", io.StringIO("não-json"))
    assert main(["consultar"]) == 2
    capsys.readouterr()
    assert main(["mudancas", "--desde", "2026.12.31"]) == 0
    assert len(json.loads(capsys.readouterr().out)["mudancas"]) == 1
    assert main(["regra"]) == 0
    capsys.readouterr()
    assert main(["fontes"]) == 0
    capsys.readouterr()


def test_dados_frescor_e_config(monkeypatch: pytest.MonkeyPatch) -> None:
    dados = carregar_regra()
    assert dados["regra"]["pontos_2027_feminino"] == 94
    assert all(fonte["fonte"] and fonte["data_conferencia"] for fonte in dados["fontes"])
    frescor = carregar_frescor()
    assert frescor["valido_ate"] == "2027-02-28"
    assert frescor_vencido(date(2027, 2, 28)) is False
    assert frescor_vencido(date(2027, 3, 1)) is True
    monkeypatch.setenv("PONTOS_94_104_PORTA", "9000")
    assert Config.do_ambiente().porta == 9000
    monkeypatch.setenv("PONTOS_94_104_PORTA", "abc")
    with pytest.raises(ValueError):
        Config.do_ambiente()
    monkeypatch.setenv("PONTOS_94_104_PORTA", "70000")
    with pytest.raises(ValueError):
        Config.do_ambiente()


def test_dados_invalidos_reprovam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "regra-pontos.json").write_text(
        '{"regra": {"pontos_2027_feminino": 9}}', encoding="utf-8"
    )
    monkeypatch.setenv("PONTOS_94_104_DADOS", str(tmp_path))
    with pytest.raises(ValueError):
        modulo_dados.carregar_regra()
    (tmp_path / "frescor.json").write_text(
        '{"atualizado_em": "2026-12-22", "validade_dias": 0}', encoding="utf-8"
    )
    with pytest.raises(ValueError):
        modulo_dados.carregar_frescor()


def test_contrato_demo_igual_api() -> None:
    casos = [
        CORPO,
        {
            **CORPO,
            "sexo": "masculino",
            "data_nascimento": "1962-06-15",
            "tempo_contribuicao_dias": 13870,
        },
        {**CORPO, "data_nascimento": "1968-06-15", "tempo_contribuicao_dias": 11680},
        {**CORPO, "projeta_contribuicao": False},
    ]
    script = (
        "const {consultar}=require(process.argv[1]);"
        "const casos=JSON.parse(process.argv[2]);"
        "console.log(JSON.stringify(casos.map(c=>consultar({sexo:c.sexo,"
        "dataNascimento:c.data_nascimento,tempoContribuicaoDias:c.tempo_contribuicao_dias,"
        "dataReferencia:c.data_referencia,projetaContribuicao:c.projeta_contribuicao}))));"
    )
    processo = subprocess.run(
        ["node", "-e", script, str(RAIZ / "demo" / "app.js"), json.dumps(casos)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    demo = json.loads(processo.stdout)
    for caso, resultado_demo in zip(casos, demo, strict=True):
        esperado = consultar(entrada_de_dict(caso))
        for campo in (
            "pontos_atuais",
            "pontos_exigidos_ano_referencia",
            "data_fechamento_pontos",
        ):
            assert resultado_demo[campo] == esperado[campo], (caso, campo)
        assert resultado_demo["regra_2026"] == esperado["regra_2026"]
        assert resultado_demo["regra_2027"] == esperado["regra_2027"]
        assert resultado_demo["fechamento_mais_cedo"] == esperado["fechamento_mais_cedo"]


def test_snapshot_janeiro_2027() -> None:
    esperado = json.loads(
        (RAIZ / "tests" / "snapshots" / "janeiro-2027.json").read_text(encoding="utf-8")
    )
    resultado = consultar(entrada_de_dict(CORPO))
    for campo, valor in esperado.items():
        assert resultado[campo] == valor


def test_sem_residuo_nem_travessao_nos_materiais() -> None:
    proibidos = ["limite" + "-pix", "limite" + "_pix", "resolucao" + "-639", chr(8212)]
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in {
            ".md",
            ".py",
            ".js",
            ".html",
            ".css",
            ".json",
            ".yml",
        }:
            if any(p in str(caminho) for p in ("visual-baselines", "node_modules", "reports")):
                continue
            texto = caminho.read_text(encoding="utf-8", errors="ignore").lower()
            for termo in proibidos:
                assert termo not in texto, f"{termo} em {caminho.relative_to(RAIZ)}"


def test_performance_nucleo_e_mutacao_configurada() -> None:
    entrada = entrada_de_dict(CORPO)
    início = time.perf_counter()
    for _ in range(500):
        consultar(entrada)
    assert (time.perf_counter() - início) * 1000 / 500 < 50
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    assert config["break"] >= 80
    assert config["mutantes"]


def test_demo_ids_referenciados_existem_e_rotas_sem_acento() -> None:
    import re

    html = (RAIZ / "demo" / "index.html").read_text(encoding="utf-8")
    js = (RAIZ / "demo" / "app.js").read_text(encoding="utf-8")
    ids_html = set(re.findall(r'id="([^"]+)"', html))
    referenciados = set(re.findall(r'\$\("([^"]+)"\)', js))
    assert referenciados <= ids_html, referenciados - ids_html
    assert all(identificador.isascii() for identificador in ids_html)
    assert "/v1/alíquota" not in html and "/v1/mudanças" not in html
    assert "/v1/pontos" in html and "/v1/mudancas" in html
