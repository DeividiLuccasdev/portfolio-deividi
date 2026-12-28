"""Captura a tela por uma segunda conexão CDP, em outra thread, para que o
recebimento dos quadros não atrase os movimentos do robô."""

import asyncio
import base64
import threading

from playwright.async_api import async_playwright


class Captura:
    def __init__(self, porta: int):
        self.porta, self.quadros, self.erro = porta, [], None
        self.pronta, self.parar = threading.Event(), threading.Event()
        self.thread = threading.Thread(target=self._rodar, daemon=True)

    def __enter__(self):
        self.thread.start()
        if not self.pronta.wait(10) or self.erro:
            raise RuntimeError(f"A captura não iniciou: {self.erro}")
        return self

    def __exit__(self, *_):
        self.parar.set()
        self.thread.join(10)

    def _rodar(self):
        try:
            asyncio.run(self._gravar())
        except Exception as erro:
            self.erro = erro
            self.pronta.set()

    async def _gravar(self):
        async with async_playwright() as p:
            nav = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{self.porta}")
            pagina = next(g for c in nav.contexts for g in c.pages if "__palco" in g.url)
            cdp = await pagina.context.new_cdp_session(pagina)

            def quadro(ev):
                self.quadros.append((ev["metadata"]["timestamp"], base64.b64decode(ev["data"])))
                asyncio.ensure_future(
                    cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))

            cdp.on("Page.screencastFrame", quadro)
            await cdp.send("Page.startScreencast", {
                "format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080})
            self.pronta.set()
            while not self.parar.is_set():
                await asyncio.sleep(0.05)
            await cdp.send("Page.stopScreencast")
            await asyncio.sleep(0.2)
