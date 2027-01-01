"""Falha alto quando o frescor dos dados vence: regra velha não passa calada."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pontos_94_104_api.core.dados import carregar_frescor, frescor_vencido  # noqa: E402

if __name__ == "__main__":
    frescor = carregar_frescor()
    print(f"frescor: atualizado em {frescor['atualizado_em']}, válido até {frescor['valido_ate']}")
    if frescor_vencido():
        print(
            "FRESCOR VENCIDO: reconferir os arts. 15 e 16 da EC 103/2019 "
            "e atualizar data/frescor.json"
        )
        raise SystemExit(1)
    print("frescor OK")
