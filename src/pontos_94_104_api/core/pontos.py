"""Nucleo da regra de pontos e da idade minima progressiva (EC 103/2019).

Fatos conferidos em 31/12/2026 a partir da analise de mercado do lote:
em 01/01/2027 a regra de pontos (art. 15) sobe para 94 pontos para
mulheres e 104 para homens, e a idade minima progressiva (art. 16)
chega a 60 anos para mulheres e 65 para homens, com contribuicao
minima de 30 e 35 anos. Quem nao fechou a conta ate 31/12/2026 pode
trabalhar meses a mais. Este modulo calcula, sem pedir dado pessoal
identificavel: sexo, data de nascimento e tempo de contribuicao em
dias bastam. Nao substitui o Meu INSS nem orientacao previdenciaria.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

VERSAO_DADOS = "2026.12.31"
VIGENCIA_DESDE = date(2027, 1, 1)
SEXOS = ("feminino", "masculino")
CAMPOS_ACEITOS = {
    "sexo",
    "data_nascimento",
    "tempo_contribuicao_dias",
    "data_referencia",
    "projeta_contribuicao",
}
CONTRIBUICAO_MINIMA_ANOS = {"feminino": 30, "masculino": 35}
# Art. 15: 2019 comeca em 86/96 e sobe 1 ponto por ano ate 100/105.
PONTOS_BASE_2019 = {"feminino": 86, "masculino": 96}
PONTOS_TETO = {"feminino": 100, "masculino": 105}
# Art. 16: 2019 comeca em 56/61 anos e sobe 6 meses por ano ate 62/65.
IDADE_BASE_2019_MESES = {"feminino": 56 * 12, "masculino": 61 * 12}
IDADE_TETO_MESES = {"feminino": 62 * 12, "masculino": 65 * 12}
DIAS_POR_ANO = 365.2425
AVISO = (
    "Resposta de apoio ao planejamento, com recorte declarado e fonte citada. "
    "Nao substitui o Meu INSS nem orientacao previdenciaria: confira o tempo "
    "reconhecido no CNIS antes de protocolar."
)


class ErroDeEntrada(ValueError):
    """Entrada fora do contrato; a mensagem nunca ecoa o valor recebido."""


@dataclass(frozen=True)
class Entrada:
    sexo: str
    data_nascimento: date
    tempo_contribuicao_dias: int
    data_referencia: date = date(2027, 1, 1)
    projeta_contribuicao: bool = True


def pontos_exigidos(sexo: str, ano: int) -> int:
    if sexo not in SEXOS:
        raise ErroDeEntrada(f"sexo: valor obrigatorio entre {', '.join(SEXOS)}")
    return min(PONTOS_TETO[sexo], PONTOS_BASE_2019[sexo] + max(0, ano - 2019))


def idade_minima_meses(sexo: str, ano: int) -> int:
    if sexo not in SEXOS:
        raise ErroDeEntrada(f"sexo: valor obrigatorio entre {', '.join(SEXOS)}")
    return min(IDADE_TETO_MESES[sexo], IDADE_BASE_2019_MESES[sexo] + 6 * max(0, ano - 2019))


def _data(dados: dict[str, Any], campo: str, obrigatoria: bool) -> date | None:
    valor = dados.get(campo)
    if valor is None:
        if obrigatoria:
            raise ErroDeEntrada(f"{campo}: data ISO obrigatoria, por exemplo 1967-03-10")
        return None
    if not isinstance(valor, str):
        raise ErroDeEntrada(f"{campo}: data ISO obrigatoria, por exemplo 1967-03-10")
    try:
        return date.fromisoformat(valor.strip())
    except ValueError:
        raise ErroDeEntrada(f"{campo}: data ISO obrigatoria, por exemplo 1967-03-10") from None


def entrada_de_dict(dados: Any) -> Entrada:
    if not isinstance(dados, dict):
        raise ErroDeEntrada("corpo: objeto JSON obrigatorio")
    desconhecidos = sorted(set(dados) - CAMPOS_ACEITOS)
    if desconhecidos:
        raise ErroDeEntrada(f"campos nao aceitos: {', '.join(desconhecidos)}")
    sexo = dados.get("sexo")
    if sexo not in SEXOS:
        raise ErroDeEntrada(f"sexo: valor obrigatorio entre {', '.join(SEXOS)}")
    nascimento = _data(dados, "data_nascimento", True)
    referencia = _data(dados, "data_referencia", False) or date(2027, 1, 1)
    if nascimento is None:  # pragma: no cover - _data obrigatoria ja recusou
        raise ErroDeEntrada("data_nascimento: data ISO obrigatoria")
    if not date(1920, 1, 1) <= nascimento <= date(2010, 12, 31):
        raise ErroDeEntrada("data_nascimento: ano suportado de 1920 a 2010")
    if not date(2019, 11, 13) <= referencia <= date(2045, 12, 31):
        raise ErroDeEntrada("data_referencia: data suportada de 2019-11-13 a 2045-12-31")
    if nascimento >= referencia:
        raise ErroDeEntrada("data_nascimento: precisa ser anterior a data_referencia")
    tempo = dados.get("tempo_contribuicao_dias")
    if isinstance(tempo, bool) or not isinstance(tempo, int):
        raise ErroDeEntrada("tempo_contribuicao_dias: inteiro obrigatorio, por exemplo 10950")
    if not 0 <= tempo <= 60 * 366:
        raise ErroDeEntrada("tempo_contribuicao_dias: intervalo de 0 a 21960 dias")
    projeta = dados.get("projeta_contribuicao", True)
    if not isinstance(projeta, bool):
        raise ErroDeEntrada("projeta_contribuicao: verdadeiro ou falso")
    return Entrada(sexo, nascimento, tempo, referencia, projeta)


def _contribuicao_em(entrada: Entrada, quando: date) -> int:
    delta = (quando - entrada.data_referencia).days
    if not entrada.projeta_contribuicao:
        return entrada.tempo_contribuicao_dias
    return max(0, entrada.tempo_contribuicao_dias + delta)


def _idade_dias(entrada: Entrada, quando: date) -> int:
    return (quando - entrada.data_nascimento).days


def _pontos_em(entrada: Entrada, quando: date) -> float:
    return (_idade_dias(entrada, quando) + _contribuicao_em(entrada, quando)) / DIAS_POR_ANO


def _contribuicao_minima_dias(sexo: str) -> float:
    return CONTRIBUICAO_MINIMA_ANOS[sexo] * DIAS_POR_ANO


def _fecha_pontos(entrada: Entrada, quando: date, exigencia_fixa: int | None = None) -> bool:
    exigencia = exigencia_fixa or pontos_exigidos(entrada.sexo, quando.year)
    return (
        _contribuicao_em(entrada, quando) >= _contribuicao_minima_dias(entrada.sexo)
        and _pontos_em(entrada, quando) >= exigencia
    )


def _fecha_idade(entrada: Entrada, quando: date) -> bool:
    idade_meses = _idade_dias(entrada, quando) / DIAS_POR_ANO * 12
    return _contribuicao_em(entrada, quando) >= _contribuicao_minima_dias(
        entrada.sexo
    ) and idade_meses >= idade_minima_meses(entrada.sexo, quando.year)


def _primeira_data(entrada: Entrada, inicio: date, criterio: Any) -> date | None:
    quando = inicio
    limite = inicio + timedelta(days=45 * 366)
    while quando <= limite:
        if criterio(quando):
            return quando
        quando += timedelta(days=1)
    return None


def _anos(dias: float) -> float:
    return round(dias / DIAS_POR_ANO, 4)


def consultar(entrada: Entrada) -> dict[str, Any]:
    ref = entrada.data_referencia
    sexo = entrada.sexo
    pontos = _pontos_em(entrada, ref)
    exigencia_ref = pontos_exigidos(sexo, ref.year)
    contribuicao = _contribuicao_em(entrada, ref)
    falta_contribuicao = max(0, round(_contribuicao_minima_dias(sexo) - contribuicao))
    fim_2026 = date(2026, 12, 31)
    pontos_2026 = _pontos_em(entrada, fim_2026)
    fechou_2026 = _fecha_pontos(entrada, fim_2026, pontos_exigidos(sexo, 2026))
    data_2027 = _primeira_data(
        entrada, ref, lambda q: _fecha_pontos(entrada, q, pontos_exigidos(sexo, 2027))
    )
    data_pontos = _primeira_data(entrada, ref, lambda q: _fecha_pontos(entrada, q))
    data_idade = _primeira_data(entrada, ref, lambda q: _fecha_idade(entrada, q))
    candidatas = [d for d in (data_pontos, data_idade) if d is not None]
    mais_cedo = min(candidatas) if candidatas else None
    via = None
    if mais_cedo is not None:
        via = "pontos" if mais_cedo == data_pontos else "idade_progressiva"
    idade_meses_ref = idade_minima_meses(sexo, ref.year)
    avisos = []
    if not fechou_2026:
        avisos.append(
            "A regra de 2026 nao fechou ate 31/12/2026 nesta projecao: vale a "
            "exigencia nova de 01/01/2027."
        )
    if not entrada.projeta_contribuicao:
        avisos.append(
            "Projecao sem novas contribuicoes: so a idade avanca; a data de "
            "fechamento pode nao existir se faltar contribuicao minima."
        )
    if falta_contribuicao:
        avisos.append(
            f"Faltam {falta_contribuicao} dias para a contribuicao minima de "
            f"{CONTRIBUICAO_MINIMA_ANOS[sexo]} anos na data de referencia."
        )
    return {
        "sexo": sexo,
        "data_nascimento": entrada.data_nascimento.isoformat(),
        "data_referencia": ref.isoformat(),
        "projeta_contribuicao": entrada.projeta_contribuicao,
        "idade_anos": _anos(_idade_dias(entrada, ref)),
        "tempo_contribuicao_dias": contribuicao,
        "tempo_contribuicao_anos": _anos(contribuicao),
        "contribuicao_minima_anos": CONTRIBUICAO_MINIMA_ANOS[sexo],
        "falta_contribuicao_dias": falta_contribuicao,
        "pontos_atuais": round(pontos, 4),
        "pontos_exigidos_ano_referencia": exigencia_ref,
        "falta_pontos": round(max(0.0, exigencia_ref - pontos), 4),
        "regra_pontos_fechada_na_referencia": _fecha_pontos(entrada, ref),
        "regra_2026": {
            "pontos_exigidos": pontos_exigidos(sexo, 2026),
            "pontos_em_2026_12_31": round(pontos_2026, 4),
            "fechada_ate_2026_12_31": fechou_2026,
        },
        "regra_2027": {
            "pontos_exigidos": pontos_exigidos(sexo, 2027),
            "data_fechamento": data_2027.isoformat() if data_2027 else None,
        },
        "data_fechamento_pontos": data_pontos.isoformat() if data_pontos else None,
        "idade_progressiva": {
            "idade_minima_meses_ano_referencia": idade_meses_ref,
            "idade_minima_anos_ano_referencia": idade_meses_ref / 12,
            "data_fechamento": data_idade.isoformat() if data_idade else None,
        },
        "fechamento_mais_cedo": {
            "via": via,
            "data": mais_cedo.isoformat() if mais_cedo else None,
        },
        "vigencia": (
            "Regra de pontos de 94 (mulheres) e 104 (homens) desde 01/01/2027; "
            "idade minima progressiva de 60 e 65 anos em 2027."
        ),
        "fundamento": (
            "Emenda Constitucional 103/2019, art. 15 (pontos: idade mais tempo "
            "de contribuicao, minimo de 30 anos para mulheres e 35 para homens) "
            "e art. 16 (idade minima progressiva com a mesma contribuicao minima)."
        ),
        "fontes": ["ec-103-2019-art-15-16", "analise-mercado-2026-12-31"],
        "avisos": [*avisos, AVISO],
        "recorte": (
            "Sexo, nascimento e tempo de contribuicao em dias informados por quem "
            "chama. Fora do recorte: pedagio, aposentadoria especial, professor, "
            "tempo rural, conversao de tempo especial e valor do beneficio."
        ),
        "versao_dados": VERSAO_DADOS,
    }


MUDANCAS = (
    {
        "versao_dados": "2019.11.13",
        "data": "2019-11-13",
        "tipo": "reforma",
        "resumo": "EC 103/2019 publicada: regra de pontos e idade minima progressiva.",
        "fonte": "Emenda Constitucional 103, de 12/11/2019, arts. 15 e 16",
    },
    {
        "versao_dados": "2026.12.31",
        "data": "2026-12-31",
        "tipo": "ultimo_dia_2026",
        "resumo": "Ultimo dia da exigencia de 93 pontos (mulheres) e 103 (homens).",
        "fonte": "EC 103/2019, art. 15, repercutida em 27 a 30/12/2026",
    },
    {
        "versao_dados": "2027.01.01",
        "data": "2027-01-01",
        "tipo": "vigencia_2027",
        "resumo": (
            "Pontos sobem para 94 e 104; idade minima progressiva chega a "
            "60 anos (mulheres) e 65 (homens)."
        ),
        "fonte": "EC 103/2019, arts. 15 e 16, conferidos em 31/12/2026",
    },
)


def mudancas_desde(desde: str | None) -> dict[str, Any]:
    if desde is not None and (
        not isinstance(desde, str) or not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", desde)
    ):
        raise ErroDeEntrada("desde: versao AAAA.MM.DD obrigatoria")
    itens = [m for m in MUDANCAS if desde is None or m["versao_dados"] > desde]
    return {"desde": desde, "mudancas": itens, "versao_dados": VERSAO_DADOS}
