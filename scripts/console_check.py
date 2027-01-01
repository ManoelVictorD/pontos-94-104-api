"""Console-check real da demo: console silencioso e estados exercidos.

Sobe a demo local, escuta console e pageerror no navegador e exercita
os estados carregando (loading), vazio (empty) e erro (error) da
interface, além do exemplo inicial calculado. Qualquer erro de console
ou estado quebrado reprova com saida 1.
"""

from __future__ import annotations

import functools
import http.server
import os
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def main() -> int:
    from playwright.sync_api import sync_playwright

    manipulador = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(RAIZ / "demo")
    )
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), manipulador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{servidor.server_port}/index.html"
    problemas: list[str] = []
    with sync_playwright() as playwright:
        executavel = os.environ.get("QA_CHROMIUM_PATH")
        navegador = playwright.chromium.launch(executable_path=executavel or None)
        pagina = navegador.new_page(viewport={"width": 390, "height": 844})
        erros: list[str] = []
        pagina.on("console", lambda msg: erros.append(msg.text) if msg.type == "error" else None)
        pagina.on("pageerror", lambda exc: erros.append(str(exc)))
        pagina.goto(url)
        pagina.wait_for_timeout(300)

        # estado carregando: presente no HTML, some após o primeiro cálculo
        carregando = pagina.evaluate(
            "() => { const el = document.getElementById('carregando');"
            " return {existe: !!el, oculto: !!el && el.hidden,"
            " ocupado: document.querySelector('.resultado').getAttribute('aria-busy')}; }"
        )
        if not carregando["existe"] or not carregando["oculto"]:
            problemas.append(f"estado carregando não resolveu: {carregando}")
        if carregando["ocupado"] != "false":
            problemas.append(f"aria-busy não liberou após carregar: {carregando}")
        pontos = pagina.text_content("#pontos")
        if pontos != "93,98":
            problemas.append(f"exemplo inicial não calculou: {pontos}")

        # estado vazio: sem contribuicao e sem projecao nao inventa data
        pagina.fill("#contribuicao-anos", "0")
        pagina.uncheck("#projeta")
        pagina.wait_for_timeout(200)
        vazio = pagina.text_content("#mais-cedo") or ""
        if "não fecha" not in vazio:
            problemas.append(f"estado vazio sem proxima acao legivel: {vazio[:120]}")

        # estado erro: anos fora do intervalo mostra alerta e preserva o digitado
        pagina.fill("#contribuicao-anos", "99")
        pagina.wait_for_timeout(200)
        erro_visivel = pagina.evaluate(
            "() => !document.getElementById('erro').hidden"
            " && document.getElementById('contribuicao-anos').value === '99'"
        )
        if not erro_visivel:
            problemas.append("estado erro não mostrou alerta preservando o digitado")

        if erros:
            problemas.append(f"console com erros: {erros}")
        navegador.close()
        servidor.shutdown()
    if problemas:
        print("CONSOLE-CHECK REPROVADO:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("console-check OK: console silencioso, carregando, vazio e erro exercidos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
