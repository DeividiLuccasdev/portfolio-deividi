"""Grava o robô de estoque operando o ERP Full-Stack e gera o MP4 do portfólio.

O ERP, a API e o banco são reais e locais; os produtos são fictícios. A
aprovação do responsável é digitada pela própria gravação.

Pré-requisitos: ERP em 127.0.0.1:5173, API em localhost:3000 com
CRIAR_USUARIO_DEMO=true e um banco VAZIO e descartável; Playwright e Chrome.
    python gravar.py <pasta de saída>
"""

import json
import math
import random
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

from captura import Captura
from codificar import codificar
from robo_estoque import Tela, executar

API = "http://localhost:3000/api"
ERP = "http://127.0.0.1:5173"
PORTA_CDP = 9341
# Conta pública de demonstração, publicada no README do ERP.
EMAIL, SENHA = "demo@example.com", "Demo@2026"

PRODUTOS = [
    ("CAB-014", "Cabo HDMI 2 m", 29.9, 46, 15),
    ("HUB-003", "Hub USB-C 6 portas", 149.9, 18, 8),
    ("MON-021", "Monitor LED 24\"", 749.0, 12, 5),
    ("MOU-007", "Mouse sem fio", 79.9, 34, 12),
    ("SUP-002", "Suporte para notebook", 119.9, 21, 6),
    ("TEC-011", "Teclado USB ABNT2", 89.9, 3, 10),
    ("WEB-005", "Webcam Full HD", 219.9, 4, 8),
]


def api(caminho, dados=None, token=None):
    req = urllib.request.Request(
        API + caminho,
        data=json.dumps(dados).encode() if dados else None,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def preparar():
    token = api("/auth/login", {"email": EMAIL, "senha": SENHA})["token"]
    if api("/produtos", token=token):
        raise SystemExit("O banco já tem produtos. Use um banco vazio e descartável.")
    for codigo, nome, preco, estoque, minimo in PRODUTOS:
        api("/produtos", {"codigo": codigo, "nome": nome, "preco": preco,
                          "estoque": estoque, "estoqueMinimo": minimo}, token)


class TelaGravada(Tela):
    def __init__(self, page, marcas):
        self.marcas = marcas
        self.page, self.x, self.y = page, 900.0, 760.0
        self.sorteio = random.Random(7)
        page.evaluate("([x,y])=>mover(x,y)", [self.x, self.y])

    def pausa(self, s):
        self.page.wait_for_timeout(s * 1000)

    def log(self, texto, tipo="info"):
        self.marcas.append((time.time(), texto))
        self.page.evaluate("a=>linha(...a)", [time.strftime("%H:%M:%S"), texto, tipo])

    def ir(self, alvo):
        # Traz o alvo para a área visível com rolagem gradual, como a roda do mouse.
        for _ in range(60):
            c = alvo.bounding_box()
            meio = c["y"] + c["height"] / 2
            if 190 < meio < 930:
                break
            self.page.mouse.move(self.x, self.y)
            self.page.mouse.wheel(0, 45 if meio >= 930 else -45)
            self.pausa(0.016)
        self.pausa(0.12)
        c = alvo.bounding_box()
        fx = c["x"] + min(c["width"] * 0.5, 190) + self.sorteio.uniform(-6, 6)
        fy = c["y"] + c["height"] / 2 + self.sorteio.uniform(-3, 3)
        ix, iy = self.x, self.y
        dist = math.hypot(fx - ix, fy - iy)
        dur = 0.22 + dist / 2200
        curva = min(dist * 0.06, 34)
        t0 = time.monotonic()
        while (t := (time.monotonic() - t0) / dur) < 1:
            e = t * t * (3 - 2 * t)
            self.x = ix + (fx - ix) * e
            self.y = iy + (fy - iy) * e - math.sin(math.pi * e) * curva
            self.page.mouse.move(self.x, self.y)
            self.page.evaluate("([x,y])=>mover(x,y)", [self.x, self.y])
            self.pausa(0.008)
        self.x, self.y = fx, fy
        self.page.mouse.move(fx, fy)
        self.page.evaluate("([x,y])=>mover(x,y)", [fx, fy])

    def clicar(self, alvo):
        self.ir(alvo)
        self.pausa(0.12)
        self.page.evaluate("([x,y])=>clique(x,y)", [self.x, self.y])
        self.page.mouse.click(self.x, self.y)
        self.pausa(0.35)

    def digitar(self, alvo, texto):
        self.clicar(alvo)
        for letra in texto:
            self.page.keyboard.type(letra)
            self.pausa(self.sorteio.uniform(0.025, 0.075))
        self.pausa(0.2)

    def escolher(self, alvo, valor):
        self.ir(alvo)
        self.page.evaluate("([x,y])=>clique(x,y)", [self.x, self.y])
        alvo.focus()
        alvo.select_option(valor)
        self.pausa(0.5)

    def ler_linha(self, linha, em_falta):
        self.ir(linha)
        cor = "rgba(240,185,90,.16)" if em_falta else "rgba(255,255,255,.06)"
        linha.evaluate("(e,c)=>{e.style.transition='background .2s';e.style.background=c}", cor)
        self.pausa(0.75 if em_falta else 0.3)
        if not em_falta:
            linha.evaluate("e=>e.style.background=''")

    def aprovar(self, pergunta):
        self.page.evaluate("a=>linha(...a)", ["", f"{pergunta} [s/N] ", "cmd"])
        self.pausa(2.2)
        self.page.evaluate("tecla('s')")
        self.pausa(0.6)
        self.log("Aprovado pelo responsável", "ok")
        return True


def main(saida: Path):
    preparar()
    saida.mkdir(parents=True, exist_ok=True)
    marcas = []
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", args=[f"--remote-debugging-port={PORTA_CDP}"])
        page = nav.new_page(viewport={"width": 1920, "height": 1080}, locale="pt-BR")
        page.set_default_timeout(8000)
        # O palco usa a mesma origem do ERP: num iframe de outra origem o Chrome
        # restringe o acesso à rede local e ao localStorage.
        palco = (Path(__file__).parent / "palco.html").read_text("utf-8")
        page.route("**/__palco", lambda r: r.fulfill(body=palco, content_type="text/html; charset=utf-8"))
        page.goto(ERP + "/__palco")
        erp = page.frame(name="erp")
        erp.goto(ERP)
        tela = TelaGravada(page, marcas)
        page.evaluate("linha('','PS C:\\\\robos> ','cmd')")
        page.wait_for_timeout(500)

        with Captura(PORTA_CDP) as captura:
            try:
                tela.pausa(0.6)
                for letra in "python robo_estoque.py":
                    page.evaluate("c=>tecla(c)", letra)
                    tela.pausa(0.04)
                tela.pausa(0.5)
                assert executar(erp, tela, EMAIL, SENHA) == 2
                tela.pausa(0.8)
                tela.clicar(erp.get_by_role("button", name="Dashboard", exact=True))
                tela.pausa(2.6)
            except Exception:
                page.screenshot(path=saida / "falha.png")
                raise
        nav.close()

        t0 = captura.quadros[0][0]
        lista = [(t - t0, img) for t, img in captura.quadros]
        dur = codificar(p, lista, saida / "automacao-estoque.mp4")
    for t, texto in marcas:
        print(f"{t - t0:6.2f}  {texto}")
    print(f"{len(lista)} quadros, {dur:.1f} s")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
