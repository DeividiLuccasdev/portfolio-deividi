"""Robô de reposição de estoque para o ERP Full-Stack.

Entra no ERP pelo navegador, lê a tabela de estoque, encontra os produtos no
mínimo ou abaixo dele, propõe a reposição e só lança as entradas depois da
aprovação do responsável.

Uso (ERP rodando localmente, com o usuário de demonstração):
    set ERP_EMAIL=...  &  set ERP_SENHA=...
    python robo_estoque.py --url http://127.0.0.1:5173
"""

import argparse
import os
import time
from dataclasses import dataclass


@dataclass
class Item:
    codigo: str
    nome: str
    saldo: int
    minimo: int

    @property
    def em_falta(self) -> bool:
        # Mesma regra do ERP: saldo igual ao mínimo já conta como estoque baixo.
        return self.saldo <= self.minimo

    @property
    def repor(self) -> int:
        # Política de reposição: voltar ao dobro do mínimo.
        return self.minimo * 2 - self.saldo


class Tela:
    """Interações com a página. A gravação do vídeo troca esta classe por uma
    que também mostra o cursor; a lógica do robô é a mesma."""

    def log(self, texto: str, tipo: str = "info"):
        print(f"{time.strftime('%H:%M:%S')}  {texto}")

    def clicar(self, alvo):
        alvo.click()

    def digitar(self, alvo, texto: str):
        alvo.fill(texto)

    def escolher(self, alvo, valor: str):
        alvo.select_option(valor)

    def ler_linha(self, linha, em_falta: bool):
        pass

    def aprovar(self, pergunta: str) -> bool:
        return input(f"{pergunta} [s/N] ").strip().lower() == "s"


def entrar(pagina, tela: Tela, email: str, senha: str):
    tela.log("Entrando no ERP")
    tela.digitar(pagina.get_by_placeholder("Digite seu e-mail"), email)
    tela.digitar(pagina.get_by_placeholder("Digite sua senha"), senha)
    tela.clicar(pagina.get_by_role("button", name="Entrar", exact=True))
    pagina.get_by_role("heading", name="Dashboard").wait_for()
    tela.log("Sessão iniciada", "ok")


def tabela_estoque(pagina):
    return pagina.locator("table").filter(has_text="Mínimo").locator("tbody tr")


def ler_estoque(pagina, tela: Tela) -> list[Item]:
    tela.clicar(pagina.get_by_role("button", name="Estoque", exact=True))
    linhas = tabela_estoque(pagina)
    linhas.first.wait_for()
    tela.log(f"Lendo {linhas.count()} produtos")

    itens = []
    for i in range(linhas.count()):
        linha = linhas.nth(i)
        codigo, nome, saldo, minimo, _ = linha.locator("td").all_inner_texts()
        item = Item(codigo.strip(), nome.strip(), int(saldo), int(minimo))
        tela.ler_linha(linha, item.em_falta)
        tela.log(
            f"{item.codigo}  saldo {item.saldo:>2}  mín {item.minimo:>2}",
            "falta" if item.em_falta else "linha",
        )
        itens.append(item)
    return itens


def lancar_entrada(pagina, tela: Tela, item: Item):
    produto, tipo = pagina.locator("form select").all()
    valor = produto.locator("option").filter(has_text=item.nome).get_attribute("value")
    tela.escolher(produto, valor)
    tela.escolher(tipo, "entrada")
    tela.digitar(pagina.locator("form input[type=number]"), str(item.repor))
    tela.digitar(pagina.locator("form input[type=text]"), "Reposição automática")
    tela.clicar(pagina.get_by_role("button", name="Registrar movimentação"))
    pagina.get_by_text("Entrada registrada com sucesso.").wait_for()

    # Não confia só na mensagem: confere o novo saldo na tabela.
    esperado = item.saldo + item.repor
    linha = tabela_estoque(pagina).filter(has_text=item.codigo)
    tela.ler_linha(linha, False)
    saldo = int(linha.locator("td").nth(2).inner_text())
    if saldo != esperado:
        raise RuntimeError(f"{item.codigo}: saldo {saldo}, esperado {esperado}")
    tela.log(f"{item.codigo}  {item.saldo} → {saldo}  conferido", "ok")


def executar(pagina, tela: Tela, email: str, senha: str) -> int:
    inicio = time.monotonic()
    entrar(pagina, tela, email, senha)
    faltas = [item for item in ler_estoque(pagina, tela) if item.em_falta]
    if not faltas:
        tela.log("Nenhum produto em falta", "ok")
        return 0

    tela.log(f"{len(faltas)} produtos no mínimo ou abaixo")
    for item in faltas:
        tela.log(f"{item.codigo}  repor {item.repor} un.", "falta")
    if not tela.aprovar("Aprovar reposição?"):
        tela.log("Reposição recusada; nada foi lançado")
        return 0

    for item in faltas:
        lancar_entrada(pagina, tela, item)
    tela.log(f"{len(faltas)} entradas em {time.monotonic() - inicio:.0f} s", "ok")
    return len(faltas)


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    args = argparse.ArgumentParser()
    args.add_argument("--url", default="http://127.0.0.1:5173")
    url = args.parse_args().url
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=False)
        pagina = navegador.new_page()
        pagina.goto(url)
        executar(pagina, Tela(), os.environ["ERP_EMAIL"], os.environ["ERP_SENHA"])
        navegador.close()
