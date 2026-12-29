"""Baixa do OneFeed (só leitura, pela tela) o relatório "Uso de Ingredientes" e o painel de relatórios, um dia por vez.

Grava em onemilc/ (fora do git): uso_ingred_AAAA-MM-DD.txt (texto da tabela) e painel_AAAA-MM-DD.json (MS/cab, MN e
custo/cab por grupo de lotes). Depois, scripts/ingredientes_eficiencia.py junta tudo em dados/.
Login com FEED_USER / FEED_PASS do ambiente; nada de sessão ou token é guardado.

Uso:
    python3 scripts/baixa_uso_ingredientes.py                 # dias dos últimos 30 que ainda faltam em dados/
    python3 scripts/baixa_uso_ingredientes.py AAAA-MM-DD ...  # dias escolhidos
"""
import sys, os, asyncio, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baixa_alimentacao as b
from playwright.async_api import async_playwright
dias = sys.argv[1:]
if not dias:
    feitos = set(json.load(open("dados/uso_ingredientes.json"))) if os.path.exists("dados/uso_ingredientes.json") else set()
    hoje = dt.date.today()
    dias = [str(hoje - dt.timedelta(days=k)) for k in range(30, 0, -1) if str(hoje - dt.timedelta(days=k)) not in feitos]
import re
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


async def escolhe(pg, k, data):
    await pg.locator("input[type=text]").nth(k).click(); await pg.wait_for_timeout(1200)
    cab = pg.locator("xpath=//div[not(*) and contains(normalize-space(.), ' de 20')]").last
    alvo = f"{MESES[data.month - 1]} de {data.year}"
    for _ in range(14):
        atual = (await cab.inner_text()).strip()
        if atual == alvo:
            break
        m, a = atual.split(" de "); idx = int(a) * 12 + MESES.index(m)
        volta = idx > data.year * 12 + data.month - 1
        seta = cab.locator("xpath=preceding::button[1]" if volta else "xpath=following::button[1]")
        await seta.click(); await pg.wait_for_timeout(800)
    await pg.locator(f"xpath=//button[.//span[normalize-space(text())='{data.day}']]").last.click()
    await pg.wait_for_timeout(1200)
async def main():
    async with async_playwright() as p:
        br = await b.navegador(p)
        pg = await (await br.new_context(viewport={"width": 1500, "height": 1000})).new_page()
        capt = {}
        async def guarda(r):
            u = r.url
            if "reports/dashboard" in u or u.split("?")[0].endswith("/api/penTypeGroups"):
                try: capt[u] = await r.json()
                except Exception: pass
        pg.on("response", lambda r: asyncio.ensure_future(guarda(r)))
        await pg.goto("https://onemilc.com/login", wait_until="load"); await pg.wait_for_timeout(4000)
        try: await pg.click("text=I agree", timeout=5000)
        except Exception: pass
        await pg.fill("input[type=text]", b.usuario_feed())
        await pg.fill("input[type=password]", os.environ["FEED_PASS"])
        await pg.click("button:has-text('SIGN IN')"); await pg.wait_for_timeout(8000)
        for d in dias:
            dd = dt.date.fromisoformat(d).strftime("%d/%m/%Y")
            for tent in range(2):
                try:
                    await pg.goto("https://onemilc.com/feed/ingredient-usage", wait_until="load"); await pg.wait_for_timeout(8000)
                    await pg.click("text=Ontem"); await pg.wait_for_timeout(1500)
                    await pg.click("text=Personalizado"); await pg.wait_for_timeout(1500)
                    for k in (0, 1):
                        await escolhe(pg, k, dt.date.fromisoformat(d))
                    vals = [await pg.locator("input[type=text]").nth(k).input_value() for k in (0, 1)]
                    if vals != [dd, dd]:
                        raise RuntimeError(f"datas erradas {vals}")
                    await pg.click("text=Apply"); await pg.wait_for_timeout(9000)
                    for _ in range(4):
                        await pg.mouse.move(800, 600); await pg.mouse.wheel(0, 3000); await pg.wait_for_timeout(1500)
                    txt = ""
                    for fr in pg.frames:
                        try: txt += "\n=====FRAME " + fr.url.split("?")[0] + "\n" + await fr.inner_text("body")
                        except Exception: pass
                    if "Desagregação do Uso (MN)" not in txt:
                        raise RuntimeError("tabela não apareceu")
                    open(f"onemilc/uso_ingred_{d}.txt", "w").write(txt)
                    i = txt.find("Total para"); print(d, txt[i:i + 40].replace("\n", " "), flush=True)
                    # painel de relatórios (consumo MS/cab, uso MN e custo/cab por grupo de lotes) do mesmo dia
                    capt.clear()
                    await pg.goto("https://onemilc.com/feed/reports", wait_until="load"); await pg.wait_for_timeout(8000)
                    capt.clear()
                    await pg.click("text=Ontem"); await pg.wait_for_timeout(1500)
                    await pg.click("text=Personalizado"); await pg.wait_for_timeout(1500)
                    for k in (0, 1):
                        await escolhe(pg, k, dt.date.fromisoformat(d))
                    await pg.click("text=Apply"); await pg.wait_for_timeout(8000)
                    dash = [j for u, j in capt.items() if "reports/dashboard" in u]
                    if dash:
                        json.dump(dash[-1], open(f"onemilc/painel_{d}.json", "w"))
                    else:
                        print(d, "painel não capturado", flush=True)
                    break
                except Exception as e:
                    print(d, "falhou", tent, str(e)[:100], flush=True)
        await br.close()
asyncio.run(main())
