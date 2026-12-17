"""Consumo (OneFeed) e ruminação (SenseHub) por lote, por dia – só leitura nos dois sistemas.

OneFeed (https://onemilc.com, login nas variáveis FEED_USER / FEED_PASS):
  - Painel → Consumo de Alimento (Consumo Diário MS e MN por cabeça, Sobras, Contagem), por lote e dia.
SenseHub (https://st.scrdairy.com, login em SENSEHUB_USER / SENSEHUB_PASS / SENSEHUB_FARM):
  - Grupos → grupo → Gráficos tendências → Consistência → ruminação média diária do grupo (min/dia);
  - Grupos → grupo → Gráficos tendências → estresse térmico → ofegação média diária do grupo;
  - Painel → Taxa de saúde (só o valor atual; pedido da usuária em 04/12/2026).

Grava dados/alimentacao.json: {"AAAA-MM-DD": {"lote": {"ms": kg MS/vaca (real, já sem a sobra), "mn": kg MN/vaca,
"sobra": kg MN do lote, "vacas": contagem do OneFeed, "rum": ruminação min/dia, "ofeg": ofegação média diária
do grupo}, "fazenda": {"saude": taxa de saúde do SenseHub (só o valor do dia, guardado a cada coleta)}}} – valores como o próprio sistema calcula
(pedido da usuária em 04/12/2026: "consumo de MS real com a sobra, que vem do sistema" e uma linha só com a sobra).

Uso:
    python3 scripts/baixa_alimentacao.py [7|30]     (período do OneFeed: últimos 7 dias – padrão – ou 30)
"""
import asyncio
import datetime as dt
import json
import os
import re
import sys
from collections import defaultdict

from playwright.async_api import async_playwright

ARQ = "dados/alimentacao.json"
CHROMIUM = "/opt/pw-browsers/chromium"
PERIODO = {"7": "Últimos 7 dias", "30": "Últimos 30 dias"}[next((a for a in sys.argv[1:] if a in ("7", "30")), "7")]
GRUPOS = ["1", "2", "3", "4", "5", "6", "7", "10", "14", "15"]
FUSO = dt.timedelta(hours=-3)  # horário de Brasília


async def navegador(p):
    try:
        return await p.chromium.launch(executable_path=CHROMIUM)
    except Exception:
        return await p.chromium.launch()


def usuario_feed():
    u = os.environ["FEED_USER"]
    # a variável foi salva com "2" no lugar do "@" (fazenda...2hotmail.com); corrige só em memória
    return u if "@" in u else u.replace("2hotmail", "@hotmail")


async def escolhe_periodo(pg, alvo, rotulo=None):
    for chip in ("Hoje", "Ontem", "Últimos 7 dias", "Últimos 30 dias"):
        loc = alvo.get_by_text(chip, exact=True)
        if await loc.count():
            await loc.first.click()
            break
    await pg.wait_for_timeout(1500)
    await alvo.get_by_text(rotulo or PERIODO, exact=True).last.click()
    await pg.wait_for_timeout(9000)


def tabela(txt, inicio="Data"):
    """Lê a tabela do relatório (texto com tabulações): {dia: {nome_do_lote: valor}}."""
    i = txt.find(inicio)
    linhas = [l for l in txt[i:].splitlines() if l.strip()]
    # cabeçalho: um nome de lote por linha (separados por linhas só com tabulação) até a primeira data
    k = next((n for n, l in enumerate(linhas) if re.match(r"\d{4}/\d{2}/\d{2}\t", l)), len(linhas))
    cab = [l.strip() for l in linhas[1:k] if l.strip()]
    out = {}
    for l in linhas[k:]:
        cel = [c.strip() for c in l.split("\t")]
        if not re.match(r"\d{4}/\d{2}/\d{2}$", cel[0]):
            continue
        vals = {}
        for nome, v in zip(cab, cel[1:]):
            v = v.replace(" kg", "").replace(",", "")
            if v and v != "n/a":
                vals[nome] = float(v)
        out[cel[0].replace("/", "-")] = vals
    return out


async def onefeed(p):
    """Relatório 'Consumo de Alimento' do OneFeed: consumo de MS real (fornecido − sobra) por vaca, consumo em MN
    por vaca, sobra (kg MN) e contagem, por lote e dia – exatamente como o sistema calcula."""
    b = await navegador(p)
    ctx = await b.new_context(viewport={"width": 1500, "height": 1000})
    pg = await ctx.new_page()
    await pg.goto("https://onemilc.com/login", wait_until="load")
    await pg.wait_for_timeout(4000)
    try:
        await pg.click("text=I agree", timeout=5000)
    except Exception:
        pass
    await pg.fill("input[type=text]", usuario_feed())
    await pg.fill("input[type=password]", os.environ["FEED_PASS"])
    await pg.click("button:has-text('SIGN IN')")
    await pg.wait_for_timeout(8000)
    if "/login" in pg.url:
        raise SystemExit("OneFeed: login não entrou")
    # nome do lote -> número (lista de lotes)
    await pg.goto("https://onemilc.com/feed/pens", wait_until="load")
    await pg.wait_for_timeout(8000)
    t = (await pg.inner_text("body")).replace("\n", " | ")
    numero = {}
    for n, nome in re.findall(r"(\d+) - ([^|]+?) \| \d+ Animais", t):
        numero[nome.strip()] = n
    await pg.goto("https://onemilc.com/feed/", wait_until="load")
    await pg.wait_for_timeout(7000)
    await pg.locator("text=Ver relatório").nth(1).click()
    await pg.wait_for_timeout(10000)
    fr = lambda: next(f for f in pg.frames if "render/feedIntake" in f.url)
    await escolhe_periodo(pg, pg)
    tabs = {}
    tabs["ms"] = tabela(await fr().inner_text("body"))
    await fr().get_by_text("MN", exact=True).first.click()
    await pg.wait_for_timeout(6000)
    tabs["mn"] = tabela(await fr().inner_text("body"))
    for aba, k in (("Sobras", "sobra"), ("Contagem", "vacas")):
        await fr().get_by_text(aba, exact=True).first.click()
        await pg.wait_for_timeout(6000)
        tabs[k] = tabela(await fr().inner_text("body"))
    await b.close()

    def num(nome):  # nomes do relatório vêm inteiros; na lista de lotes podem vir cortados com "…"
        for k, v in numero.items():
            if nome == k or (k.endswith("…") and nome.startswith(k[:-1])):
                return v
        return None

    dados = defaultdict(lambda: defaultdict(dict))
    for k, tab in tabs.items():
        for dia, vals in tab.items():
            for nome, v in vals.items():
                n = num(nome)
                if n:
                    dados[dia][n][k] = v
    print(f"OneFeed: {len(dados)} dias" + (f" ({min(dados)} a {max(dados)}); lotes sem número: "
          f"{sorted({nm for t in tabs.values() for d in t.values() for nm in d if not num(nm)})}" if dados else ""))
    return dados


async def sensehub(p):
    b = await navegador(p)
    ctx = await b.new_context(viewport={"width": 1500, "height": 1000})
    pg = await ctx.new_page()
    ultimo = {}

    async def on_resp(r):
        for chave, trecho in (("j", "/graphs/5"), ("of", "/graphs/7?"), ("kpi", "dashboardkpis")):
            if trecho in r.url:
                try:
                    ultimo[chave] = await r.json()
                except Exception:
                    pass

    pg.on("response", lambda r: asyncio.ensure_future(on_resp(r)))
    await pg.goto("https://st.scrdairy.com/", wait_until="load")
    await pg.wait_for_timeout(5000)
    await pg.fill("input[name=username]", os.environ["SENSEHUB_USER"])
    await pg.fill("input[name=password]", os.environ["SENSEHUB_PASS"])
    await pg.fill("input[name=farmId]", os.environ["SENSEHUB_FARM"])
    await pg.click("input[type=submit]")
    await pg.wait_for_timeout(12000)
    saude = None
    for k in (ultimo.get("kpi") or {}).get("result", []):
        if k.get("name") == "HealthRate":
            saude = float(k["mainValue"]["value"]) / 100
    print(f"SenseHub: taxa de saúde {saude}")
    rum = defaultdict(dict)
    for g in GRUPOS:
        ultimo.pop("j", None)
        ultimo.pop("of", None)
        try:
            # volta para a lista de grupos pelo menu a cada grupo (fechar o cartão às vezes falha)
            await pg.keyboard.press("Escape")
            await pg.goto("https://st.scrdairy.com/8.3.3.396/#/dashboard", wait_until="load")
            await pg.wait_for_timeout(5000)
            await pg.mouse.click(41, 270)  # menu: animais/grupos
            await pg.wait_for_timeout(6000)
            await pg.click("text=Grupos >> nth=0")
            await pg.wait_for_timeout(7000)
            ok = False
            for _ in range(8):
                try:
                    # só o número na 1ª coluna da tabela de grupos: o contador de alertas do topo ("5 ALERTS")
                    # também tem o texto do número e era clicado no lugar do grupo (falhas dos grupos 5 e 10)
                    els = pg.get_by_text(g, exact=True)
                    for k in range(await els.count()):
                        bb = await els.nth(k).bounding_box()
                        if bb and bb["y"] > 280 and bb["x"] < 340:
                            await els.nth(k).click(timeout=2500)
                            ok = True
                            break
                    if ok:
                        break
                    raise RuntimeError("grupo fora da tela")
                except Exception:
                    await pg.mouse.move(800, 600)
                    await pg.mouse.wheel(0, 500)
                    await pg.wait_for_timeout(1200)
            if not ok:
                print(f"SenseHub: grupo {g} não encontrado")
                continue
            await pg.wait_for_timeout(6000)
            await pg.click("text=Consistência >> nth=0", timeout=15000)
            await pg.wait_for_timeout(6000)
            for x in (ultimo.get("j") or {}).get("result", {}).get("series", [])[-35:]:
                dia = dt.datetime.fromtimestamp(x["x"], dt.timezone.utc).date().isoformat()
                if x.get("averageDailyRumination") not in (None, ""):
                    rum[dia].setdefault(g, {})["rum"] = float(x["averageDailyRumination"])
            # ofegação: Gráficos tendências → estresse térmico (média diária do grupo)
            await pg.get_by_text("estresse térmico", exact=True).nth(1).click(timeout=15000)
            await pg.wait_for_timeout(6000)
            for x in (ultimo.get("of") or {}).get("result", {}).get("series", [])[-35:]:
                dia = dt.datetime.fromtimestamp(x["x"], dt.timezone.utc).date().isoformat()
                if x.get("averageDailyPanting") not in (None, ""):
                    rum[dia].setdefault(g, {})["ofeg"] = float(x["averageDailyPanting"])
        except Exception as e:
            print(f"SenseHub: grupo {g} com falha ({str(e)[:80]})")
    print(f"SenseHub: ruminação/ofegação de {len({g for d in rum.values() for g in d})} grupos, {len(rum)} dias")
    await b.close()
    if saude is not None:  # o SenseHub só mostra a taxa de saúde atual: guarda no dia do relatório (ontem)
        ontem = (dt.date.today() - dt.timedelta(days=1)).isoformat()
        rum[ontem].setdefault("fazenda", {})["saude"] = saude
    return rum


async def main():
    base = json.load(open(ARQ)) if os.path.exists(ARQ) else {}
    feed, rum = {}, {}
    async with async_playwright() as p:  # um sistema fora do ar não impede o outro nem o relatório
        try:
            feed = await onefeed(p)
        except BaseException as e:
            print(f"AVISO OneFeed: não consegui ler o consumo ({str(e)[:150]})")
        try:
            rum = await sensehub(p)
        except BaseException as e:
            print(f"AVISO SenseHub: não consegui ler a ruminação ({str(e)[:150]})")
    hoje = dt.date.today().isoformat()  # o dia de hoje ainda está incompleto
    for dia, lotes in feed.items():
        if dia >= hoje:
            continue
        for n, v in lotes.items():
            d = base.setdefault(dia, {}).setdefault(n, {})
            d.update(v)
    for dia, grupos in rum.items():
        if dia >= hoje:
            continue
        for g, v in grupos.items():
            base.setdefault(dia, {}).setdefault(g, {}).update(v)
    base = {k: base[k] for k in sorted(base)}
    json.dump(base, open(ARQ, "w"), ensure_ascii=False, indent=1)
    print(f"{ARQ}: {len(base)} dias ({min(base)} a {max(base)})")


if __name__ == "__main__":
    asyncio.run(main())
