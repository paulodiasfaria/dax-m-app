"""Teste de ponta a ponta no browser (Edge sem janela, perfil temporário)."""
import os
import sys
import tempfile
import threading
from pathlib import Path

tmp = tempfile.mkdtemp()
os.environ["ESTUDO_DB_PATH"] = str(Path(tmp) / "t.db")

from playwright.sync_api import sync_playwright
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import make_server
from werkzeug.wrappers import Response

import app as estudo

# estrutura do conteúdo
assert len(estudo.CONTENT) == 40
assert len(estudo.QUESTION_IDS) == 200
for c in estudo.CONTENT:
    assert len(c["questions"]) == 5, c["id"]
    for q in c["questions"]:
        assert len(set(q["options"])) == 4 and 0 <= q["answer"] < 4, q["id"]

# montada em /estudo, como no PythonAnywhere
server = make_server("127.0.0.1", 5077, DispatcherMiddleware(Response("x", 404), {"/estudo": estudo.app}))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:5077/estudo"
shots = Path(__file__).parent / "mockups"
shots.mkdir(exist_ok=True)


def answer_all(page):
    n = 0
    while page.locator("[data-pick]").count():
        page.locator("[data-pick]").first.click()
        assert page.locator(".opt.ok").count() == 1
        no_overflow(page)
        page.locator("[data-next]").click()
        n += 1
    return n


def no_overflow(page):
    w = page.evaluate("document.documentElement.scrollWidth")
    assert w <= 390, (page.url, w)


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 390, "height": 780})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text + str(m.location)))
    page.goto(URL)  # sem barra final
    page.wait_for_selector("text=Treino de hoje")
    page.screenshot(path=shots / "app-inicio.png")
    no_overflow(page)

    for c in estudo.CONTENT:  # todas as fichas
        page.goto(f"{URL}/#/ficha/{c['id']}")
        page.wait_for_selector("text=Testar este comando")
        no_overflow(page)
    page.goto(f"{URL}/#/ficha/calculate")
    page.screenshot(path=shots / "app-ficha.png")
    page.click("text=Testar este comando")
    assert answer_all(page) == 5

    page.goto(f"{URL}/#/")
    page.click("[data-start=treino]")
    assert answer_all(page) == 8
    page.goto(f"{URL}/#/")
    page.click("[data-start=diagnostico]")
    assert answer_all(page) == 20

    page.goto(f"{URL}/#/testes")
    page.click("[data-set=testN][data-val='30']")
    page.screenshot(path=shots / "app-testes.png")
    page.click("[data-start=misto]")
    page.locator("[data-pick]").first.click()
    page.screenshot(path=shots / "app-pergunta.png")
    page.locator("[data-next]").click()
    assert answer_all(page) == 29

    page.goto(f"{URL}/#/fichas")
    page.fill("#search", "unpivot")
    assert page.locator("#list a").count() == 1
    page.goto(f"{URL}/#/progresso")
    page.wait_for_selector("text=Histórico de testes")
    page.screenshot(path=shots / "app-progresso.png")

    # o progresso vem do servidor: outro "dispositivo" vê o mesmo
    other = browser.new_page()
    other.goto(f"{URL}/#/progresso")
    other.wait_for_selector("text=63 respostas")
    browser.close()

client = estudo.app.test_client()
assert client.post("/api/answers", data="x").status_code == 400
assert client.post("/api/answers", json={"uid": "a", "qid": "nao", "correct": True, "day": "2026-01-01", "ts": 1}).status_code == 400
assert len(client.get("/api/state").json["tests"]) == 4
server.shutdown()
if errors:
    sys.exit(f"erros no browser: {errors}")
print("OK")
