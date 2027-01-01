"""Linha de comando: mesmo núcleo da API e da demo, saida JSON."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .config import Config
from .core.dados import carregar_frescor, carregar_regra
from .core.pontos import ErroDeEntrada, consultar, entrada_de_dict, mudancas_desde


def _imprimir(dados: Any) -> None:
    print(json.dumps(dados, ensure_ascii=False, indent=2))


def _ler_entrada(caminho: str | None) -> dict[str, Any]:
    texto = sys.stdin.read() if caminho in (None, "-") else open(caminho, encoding="utf-8").read()
    try:
        dados = json.loads(texto)
    except json.JSONDecodeError:
        raise ErroDeEntrada("entrada: JSON inválido") from None
    if not isinstance(dados, dict):
        raise ErroDeEntrada("entrada: objeto JSON obrigatório")
    return dados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pontos-94-104-api",
        description=(
            "Regra de pontos 94/104 e idade minima progressiva da EC 103/2019 "
            "por sexo, nascimento e tempo de contribuicao em dias. "
            "Nao substitui o Meu INSS."
        ),
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    p_consultar = sub.add_parser("consultar", help="consulta a regra de pontos 94/104")
    p_consultar.add_argument("--entrada", help="arquivo JSON; sem ele, le da entrada padrão")
    p_consultar.add_argument("--sexo")
    p_consultar.add_argument("--data-nascimento")
    p_consultar.add_argument("--tempo-contribuicao-dias", type=int)
    p_consultar.add_argument("--data-referencia")
    p_consultar.add_argument("--sem-projecao", action="store_true")

    p_mudancas = sub.add_parser("mudancas", help="lista mudanças de regra desde a versão")
    p_mudancas.add_argument("--desde", help="versão AAAA.MM.DD, por exemplo 2026.12.31")

    sub.add_parser("regra", help="mostra a regra com fonte e frescor")
    sub.add_parser("fontes", help="lista as fontes com data de conferência")
    sub.add_parser("servir", help="sobe a API HTTP (uvicorn)")

    args = parser.parse_args(argv)
    try:
        if args.comando == "consultar":
            if args.sexo:
                dados = {
                    "sexo": args.sexo,
                    "data_nascimento": args.data_nascimento,
                    "tempo_contribuicao_dias": args.tempo_contribuicao_dias,
                    "data_referencia": args.data_referencia,
                    "projeta_contribuicao": not args.sem_projecao,
                }
                dados = {chave: valor for chave, valor in dados.items() if valor is not None}
            else:
                dados = _ler_entrada(args.entrada)
            resultado = consultar(entrada_de_dict(dados))
            resultado["frescor"] = carregar_frescor()
            _imprimir(resultado)
        elif args.comando == "mudancas":
            _imprimir(mudancas_desde(args.desde))
        elif args.comando == "regra":
            dados_regra = carregar_regra()
            _imprimir(
                {
                    "regra": dados_regra["regra"],
                    "fontes": dados_regra["fontes"],
                    "frescor": carregar_frescor(),
                }
            )
        elif args.comando == "fontes":
            _imprimir({"fontes": carregar_regra()["fontes"], "frescor": carregar_frescor()})
        elif args.comando == "servir":
            import uvicorn

            config = Config.do_ambiente()
            uvicorn.run("pontos_94_104_api.app:app", host=config.host, port=config.porta)
    except ErroDeEntrada as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    except ValueError as exc:
        print(
            json.dumps({"erro": {"codigo": "entrada_invalida", "mensagem": str(exc)}}),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
