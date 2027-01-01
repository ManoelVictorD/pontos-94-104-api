"""Carregamento e validação dos dados da regra e do frescor.

Dado sem fonte, sem data de conferência ou com exigência divergente do
núcleo reprova na carga: a API não sobe com dado que não da para auditar.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .pontos import VIGENCIA_DESDE, idade_minima_meses, pontos_exigidos


def diretorio_dados() -> Path:
    configurado = os.environ.get("PONTOS_94_104_DADOS")
    if configurado:
        return Path(configurado)
    return Path(__file__).resolve().parents[3] / "data"


def _ler_json(nome: str) -> dict[str, Any]:
    caminho = diretorio_dados() / nome
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: objeto JSON obrigatório")
    return dados


def carregar_regra() -> dict[str, Any]:
    dados = _ler_json("regra-pontos.json")
    regra = dados.get("regra")
    if not isinstance(regra, dict):
        raise ValueError("regra-pontos.json: bloco regra obrigatório")
    if regra.get("pontos_2027_feminino") != pontos_exigidos("feminino", 2027):
        raise ValueError("regra-pontos.json: pontos 2027 feminino diverge do nucleo")
    if regra.get("pontos_2027_masculino") != pontos_exigidos("masculino", 2027):
        raise ValueError("regra-pontos.json: pontos 2027 masculino diverge do nucleo")
    if regra.get("idade_minima_2027_feminino_meses") != idade_minima_meses("feminino", 2027):
        raise ValueError("regra-pontos.json: idade minima 2027 feminino diverge do nucleo")
    if regra.get("idade_minima_2027_masculino_meses") != idade_minima_meses("masculino", 2027):
        raise ValueError("regra-pontos.json: idade minima 2027 masculino diverge do nucleo")
    if regra.get("vigencia_desde") != VIGENCIA_DESDE.isoformat():
        raise ValueError("regra-pontos.json: vigencia diverge do nucleo")
    fontes = dados.get("fontes")
    if not isinstance(fontes, list) or not fontes:
        raise ValueError("regra-pontos.json: fontes obrigatorias")
    for fonte in fontes:
        for campo in ("id", "nome", "assunto", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                raise ValueError(f"regra-pontos.json: fonte sem {campo}")
        date.fromisoformat(str(fonte["data_fonte"]))
        date.fromisoformat(str(fonte["data_conferencia"]))
    return dados


def carregar_frescor() -> dict[str, Any]:
    dados = _ler_json("frescor.json")
    atualizado = date.fromisoformat(str(dados["atualizado_em"]))
    validade = int(dados["validade_dias"])
    if validade <= 0:
        raise ValueError("frescor.json: validade_dias positiva obrigatória")
    dados["valido_ate"] = (atualizado + timedelta(days=validade)).isoformat()
    return dados


def frescor_vencido(hoje: date | None = None) -> bool:
    frescor = carregar_frescor()
    return (hoje or date.today()) > date.fromisoformat(str(frescor["valido_ate"]))
