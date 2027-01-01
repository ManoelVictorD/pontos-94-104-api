"""Contrato de dados executado como teste, além do passo no CI."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _modulo():  # type: ignore[no-untyped-def]
    spec = importlib.util.spec_from_file_location(
        "contrato_dados", RAIZ / "scripts" / "contrato_dados.py"
    )
    assert spec is not None and spec.loader is not None
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_contrato_de_dados_passa_nos_arquivos_versionados() -> None:
    assert _modulo().validar() == []


def test_contrato_de_dados_pega_exigencia_quebrada(tmp_path: Path) -> None:
    (tmp_path / "data").mkdir()
    regra = json.loads((RAIZ / "data" / "regra-pontos.json").read_text(encoding="utf-8"))
    regra["regra"]["pontos_2027_feminino"] = 93
    (tmp_path / "data" / "regra-pontos.json").write_text(json.dumps(regra), encoding="utf-8")
    (tmp_path / "data" / "frescor.json").write_text(
        (RAIZ / "data" / "frescor.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    problemas = _modulo().validar(tmp_path)
    assert any("pontos_2027_feminino" in problema for problema in problemas)
