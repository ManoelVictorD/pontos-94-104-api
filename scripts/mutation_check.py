"""Mutacao dirigida: cada mutante precisa quebrar a bateria de expectativas."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BATERIA = """
import sys
sys.path.insert(0, sys.argv[1])
from pontos_94_104_api.core.pontos import (
    consultar,
    entrada_de_dict,
    idade_minima_meses,
    pontos_exigidos,
)
assert pontos_exigidos("feminino", 2027) == 94
assert pontos_exigidos("masculino", 2027) == 104
assert idade_minima_meses("feminino", 2027) == 720
assert idade_minima_meses("masculino", 2027) == 780
r = consultar(entrada_de_dict({"sexo": "feminino", "data_nascimento": "1967-01-01",
    "tempo_contribuicao_dias": 12410, "data_referencia": "2027-01-01"}))
assert r["regra_2026"]["fechada_ate_2026_12_31"] is True, r
assert r["contribuicao_minima_anos"] == 30, r
print("bateria OK")
"""


def rodar_bateria(src: Path) -> bool:
    processo = subprocess.run(
        [sys.executable, "-c", BATERIA, str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return processo.returncode == 0


def main() -> int:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    if not rodar_bateria(RAIZ / "src"):
        print("bateria falha no código original: mutação sem sentido")
        return 1
    mortos = 0
    for mutante in config["mutantes"]:
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            shutil.copytree(RAIZ / "src", destino / "src")
            shutil.copytree(RAIZ / "data", destino / "data")
            arquivo = destino / mutante["arquivo"]
            texto = arquivo.read_text(encoding="utf-8")
            if mutante["de"] not in texto:
                print(f"mutante {mutante['nome']}: alvo não encontrado")
                return 1
            arquivo.write_text(texto.replace(mutante["de"], mutante["para"], 1), encoding="utf-8")
            if rodar_bateria(destino / "src"):
                print(f"mutante SOBREVIVEU: {mutante['nome']}")
            else:
                mortos += 1
                print(f"mutante morto: {mutante['nome']}")
    total = len(config["mutantes"])
    placar = round(100 * mortos / total)
    print(f"mutação: {mortos}/{total} mortos, placar {placar}, break {config['break']}")
    return 0 if placar >= config["break"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
