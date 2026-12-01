"""Quadro da qualidade do leite para as equipes de ordenha (A4 paisagem, para afixar).
Uso: python3 scripts/gera_pdf_quadro_equipes.py -> relatorios/ARCAFLA_Quadro_Equipes_dd-mm-aaaa.html
Depois: node scripts/html_para_pdf.js <html> <pdf>
Fontes: saida/registros.csv e saida/controles.json (processa_controles.py), dados/registro_fazenda.json
(tratamentos e hiperqueratose) e dados/mapa_leite.json (CCS/CPP reais do laticínio).
"""
import base64
import csv
import json
import os
from collections import Counter, defaultdict
from datetime import date

LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(open('assets/logo_arcafla.svg', 'rb').read()).decode()
R = list(csv.DictReader(open("saida/registros.csv")))
C = json.load(open("saida/controles.json"))
F = json.load(open("dados/registro_fazenda.json"))
M = json.load(open("dados/mapa_leite.json"))
br = lambda v, k=0: ("–" if v is None else f"{v:.{k}f}".replace(".", ","))  # noqa: E731
dbr = lambda s: date.fromisoformat(s).strftime("%d/%m/%Y")  # noqa: E731

# metas de referência: (verde até, amarelo até) — acima = vermelho. Ajustar com o veterinário.
METAS = dict(el=(20, 30), ni=(10, 15), cr=(10, 15), cl=(5, 7), hq=(20, 30), pp=(15, 25), tq=(200, 300), cpp=(10, 20))
ESTRITO = {"ni", "cl", "cpp"}  # metas "abaixo de"
COR = dict(v=("#dff0e4", "#1e6b3a"), a=("#fbf0d4", "#8a5a00"), r=("#f8dcd8", "#9b2a1e"), n=("#eef0ee", "#5e6b63"))


def faixa(k, v):
    if v is None:
        return "n"
    g, a = METAS[k]
    return "v" if (v < g if k in ESTRITO else v <= g) else ("a" if v <= a else "r")


def lote_stats(ci):
    rs = [r for r in R if int(r["ci"]) == ci]
    ini, fim = C[ci - 2]["data"], C[ci - 1]["data"]
    dias = (date.fromisoformat(fim) - date.fromisoformat(ini)).days
    lot = {r["vaca"]: r["lote"] for r in rs}
    L = defaultdict(Counter)
    for r in rs:
        x = L[r["lote"]]
        x["n"] += 1
        x["el"] += float(r["ccs"]) >= 200
        x[r["cls"]] += 1
    for t in F["tratamentos_2026"]:
        if ini < t["ini"] <= fim and str(t["vaca"]) in lot:
            L[lot[str(t["vaca"])]]["trat"] += 1
    out = {}
    for k, x in L.items():
        sn, base, pp = x["S"] + x["N"], x["S"] + x["N"] + x["C"] + x["R"], x["PB"] + x["PE"]
        out[k] = dict(n=x["n"], el=100 * x["el"] / x["n"], ni=100 * x["N"] / sn if sn else None,
                      cr=100 * x["C"] / base if base else None, cl=100 * x["trat"] / x["n"] * 30 / dias,
                      pp=100 * x["PE"] / pp if pp >= 10 else None, npp=pp, trat=x["trat"])
    return out, dias


ci = C[-1]["ci"]
cur, dias = lote_stats(ci)
prev, _ = lote_stats(ci - 1)
c, p = C[-1], C[-2]
# hiperqueratose por lote atual (escore de maio/26): % de tetos com escore 3–4
lot_now = {r["vaca"]: r["lote"] for r in R if int(r["ci"]) == ci}
H = defaultdict(list)
for v, h in F["hiperqueratose"]["vacas"].items():
    if v in lot_now:
        H[lot_now[v]] += [h[q] for q in ("AD", "AE", "PE", "PD") if isinstance(h[q], (int, float))]
for k in cur:
    cur[k]["hq"] = 100 * sum(s >= 3 for s in H[k]) / len(H[k]) if len(H[k]) >= 40 else None
hq_data = dbr(F["hiperqueratose"]["data"])

# rebanho
trat_reb = sum(1 for t in F["tratamentos_2026"] if p["data"] < t["ini"] <= c["data"])
cl_reb = 100 * trat_reb / c["n_lin"] * 30 / dias
ult_mapa = M["mapas"][-1]
mes = ult_mapa["mes"]
rr = [r for r in M["registros"] if r["mes"] == mes and r["fonte"] == ult_mapa["arquivo"]]
vol = sum(r["volume_l"] for r in rr)
ccs_real = sum(r["volume_l"] * r["CCS"] for r in rr) / vol
cpp_rr = [r for r in rr if r["CPP"]]
cpp_real = sum(r["volume_l"] * r["CPP"] for r in cpp_rr) / sum(r["volume_l"] for r in cpp_rr)
pp_reb_n = c["PB"] + c["PE"]
pp_reb = 100 * c["PE"] / pp_reb_n


def card(k, t, v, unid, sub, kk=None):
    f = faixa(kk or k, v)
    bg, fg = COR[f]
    return (f'<div class="card" style="background:{bg};border-color:{fg}33"><div class="ct">{t}</div>'
            f'<div class="cv" style="color:{fg}">{br(v, 1 if unid in ("%", "") else 0)}<small>{unid}</small></div><div class="cc">{sub}</div></div>')


cards = (card("tq", "CCS real do tanque", ccs_real, "mil/mL", f"laticínio · {mes} · meta ≤ {METAS['tq'][0]}") +
         card("cpp", "CPP real do tanque", cpp_real, "mil UFC/mL", f"laticínio · {mes} · meta &lt; {METAS['cpp'][0]}") +
         card("el", "Vacas com CCS ≥ 200", c["pct_el"], "%", f"{c['n_el']} vacas · meta ≤ {METAS['el'][0]}%") +
         card("ni", "Novas infecções", c["taxa_ni"], "%", f"{c['N']} vacas · meta &lt; {METAS['ni'][0]}%") +
         card("cl", "Mastite clínica", cl_reb, "", f"casos/100 vacas/30 d · {trat_reb} casos · meta &lt; {METAS['cl'][0]}") +
         card("pp", "Pós-parto com CCS ≥ 200", pp_reb, "%", f"1º controle · {c['PE']} de {pp_reb_n} · meta ≤ {METAS['pp'][0]}%"))


def cel(k, v, unid="%", seta=None):
    f = faixa(k, v)
    bg, fg = COR[f]
    s = f' <span class="sa">{seta}</span>' if seta else ""
    return f'<td style="background:{bg};color:{fg}">{br(v, 0 if unid else 1)}{unid if v is not None else ""}{s}</td>'


def seta(a, b):
    if a is None or b is None:
        return ""
    d = a - b
    return "▲" if d >= 3 else ("▼" if d <= -3 else "=")


ordem = sorted(cur, key=lambda s: int(s) if s.isdigit() else 999)
nome = {"7": "pós-parto", "10": "tratamento (desviado)"}
rows = ""
for k in ordem:
    x, y = cur[k], prev.get(k, {})
    if k == "10":
        rows += (f'<tr class="dz"><td><b>{k}</b> <small>{nome[k]}</small></td><td>{x["n"]}</td>'
                 f'<td colspan="6">Leite desviado · fora das metas · {br(x["el"])}% com CCS ≥ 200 · {x["trat"]} tratamentos no período</td></tr>')
        continue
    rows += (f'<tr><td><b>{k}</b>{" <small>" + nome[k] + "</small>" if k in nome else ""}</td><td>{x["n"]}</td>'
             + cel("el", x["el"], seta=seta(x["el"], y.get("el"))) + cel("ni", x["ni"], seta=seta(x["ni"], y.get("ni")))
             + cel("cr", x["cr"]) + cel("cl", x["cl"], "") + cel("pp", x["pp"]) + cel("hq", x["hq"]) + "</tr>")

# evolução do rebanho (últimos controles)
ev = C[1:]
W, Hh, ml, mt, mb = 520, 150, 30, 12, 22
iw, ih = W - ml - 22, Hh - mt - mb
sx = lambda i: ml + iw * i / (len(ev) - 1)  # noqa: E731
sy = lambda v: mt + ih - ih * v / 40  # noqa: E731
g = f'<svg viewBox="0 0 {W} {Hh}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
for t in (0, 10, 20, 30, 40):
    g += f'<line x1="{ml}" x2="{W-8}" y1="{sy(t):.1f}" y2="{sy(t):.1f}" stroke="#e3e7e3"/><text x="{ml-4}" y="{sy(t)+3:.1f}" text-anchor="end" font-size="9" fill="#5e6b63">{t}%</text>'
g += f'<line x1="{ml}" x2="{W-8}" y1="{sy(METAS["ni"][0]):.1f}" y2="{sy(METAS["ni"][0]):.1f}" stroke="#1B3A6B" stroke-dasharray="4 3" opacity="0.5"/>'
g += f'<line x1="{ml}" x2="{W-8}" y1="{sy(METAS["el"][0]):.1f}" y2="{sy(METAS["el"][0]):.1f}" stroke="#C0392B" stroke-dasharray="4 3" opacity="0.5"/>'
for key, cor in (("pct_el", "#C0392B"), ("taxa_ni", "#1B3A6B")):
    pts = " ".join(f"{sx(i):.1f},{sy(e[key]):.1f}" for i, e in enumerate(ev))
    g += f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="2.2"/>'
    g += "".join(f'<circle cx="{sx(i):.1f}" cy="{sy(e[key]):.1f}" r="2.6" fill="{cor}"/>' for i, e in enumerate(ev))
    g += f'<text x="{sx(len(ev)-1)-4:.1f}" y="{sy(ev[-1][key])-6:.1f}" text-anchor="end" font-size="10" font-weight="700" fill="{cor}">{br(ev[-1][key],1)}%</text>'
for i, e in enumerate(ev):
    g += f'<text x="{sx(i):.1f}" y="{Hh-6}" text-anchor="middle" font-size="9" fill="#5e6b63">{e["data"][8:10]}/{e["data"][5:7]}</text>'
g += "</svg>"

metas = "".join(
    f'<tr><td>{t}</td><td class="mv">{"&lt;" if k in ESTRITO else "≤"} {METAS[k][0]}{u}</td><td class="ma">{METAS[k][0]}–{METAS[k][1]}{u}</td><td class="mr">&gt; {METAS[k][1]}{u}</td></tr>'
    for k, t, u in (("el", "Vacas com CCS ≥ 200", "%"), ("ni", "Novas infecções", "%"), ("cr", "Crônicas", "%"),
                    ("cl", "Mastite clínica /100 vacas/30 d", ""), ("pp", "Pós-parto ≥ 200 no 1º controle", "%"),
                    ("hq", "Tetos com hiperqueratose 3–4", "%"), ("tq", "CCS real do tanque", ""), ("cpp", "CPP real do tanque", "")))

rotina = [
    ("Antes", "Luvas limpas · teste da caneca em todas as vacas, todos os quartos · vaca com grumos: avisar e anotar (vaca, quarto, data)"),
    ("Preparo", "Pré-dipping em todo o teto, ~30 s de contato · secar com papel-toalha, um por vaca"),
    ("Ordenha", "Teteiras em 60–90 s após o estímulo · conjunto alinhado, sem entrada de ar · retirar sem sobreordenha"),
    ("Depois", "Pós-dipping cobrindo todo o teto · vacas com comida no cocho, em pé por ~30 min"),
    ("Lote 10", "Ordenhar por último ou com conjunto separado · leite não vai para o tanque · respeitar a carência"),
]
rot = "".join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in rotina)

html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Quadro da qualidade do leite</title><style>
@page{{size:A4 landscape;margin:8mm 10mm}} *{{box-sizing:border-box}}
body{{margin:0;font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2621;background:#fff}}
.sheet{{width:277mm;height:194mm;display:flex;flex-direction:column}}
header{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid #1d2621;padding-bottom:5px}}
.brand{{display:flex;align-items:center;gap:12px}} .logo{{height:54px}}
h1{{font-family:"DejaVu Serif",Georgia,serif;font-size:23px;margin:0}} .sub{{font-size:12px;color:#3e4a43;margin-top:2px}}
.rt{{text-align:right;font-size:11.5px;color:#3e4a43;line-height:1.45}}
.cards{{display:grid;grid-template-columns:repeat(6,1fr);gap:7px;margin:7px 0}}
.card{{border:1px solid;border-radius:8px;padding:5px 9px}} .ct{{font-size:11px;font-weight:700}}
.cv{{font-family:"DejaVu Serif",Georgia,serif;font-size:23px;font-weight:700;line-height:1.15}} .cv small{{font-family:"DejaVu Sans";font-size:10px;font-weight:400;margin-left:4px}}
.cc{{font-size:9.5px;color:#3e4a43}}
.main{{display:grid;grid-template-columns:1.25fr 1fr;gap:12px;flex:1}}
h2{{font-size:12.5px;margin:3px 0 3px}} table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
.lt th{{font-size:9.5px;text-align:center;border-bottom:1.5px solid #1d2621;padding:3px 4px;vertical-align:bottom}}
.lt td{{font-size:11.5px;text-align:center;padding:4px 4px;border-bottom:2px solid #fff;font-weight:700}}
.lt td:first-child,.lt th:first-child{{text-align:left;font-weight:400}} .lt td:nth-child(2){{font-weight:400;color:#3e4a43}}
.lt small{{color:#5e6b63;font-size:9px}} .sa{{font-size:9px;font-weight:400}} tr.dz td{{background:#eef0ee;color:#5e6b63;font-weight:400;font-size:10px}}
.leg{{display:flex;gap:12px;font-size:10px;margin:2px 0}} .leg i{{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:4px}}
.mt td{{font-size:10px;padding:2.5px 5px;border-bottom:1px solid #eef1ee}} .mt th{{font-size:9.5px;text-align:left;border-bottom:1.5px solid #1d2621;padding:2px 5px}}
.mv{{background:#dff0e4;color:#1e6b3a;text-align:center}} .ma{{background:#fbf0d4;color:#8a5a00;text-align:center}} .mr{{background:#f8dcd8;color:#9b2a1e;text-align:center}}
.rot td{{font-size:10px;padding:3px 5px;border-bottom:1px solid #eef1ee;vertical-align:top}} .rot td:first-child{{white-space:nowrap;color:#1B3A6B}}
svg{{width:100%;height:auto}}
footer{{border-top:1px solid #9aa39d;margin-top:4px;padding-top:3px;font-size:8.8px;color:#3e4a43;line-height:1.35}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO}" alt="ARCAFLA – Castro, Paraná"><div><h1>Qualidade do leite · equipes de ordenha</h1>
<div class="sub">Onde estamos, para onde queremos ir e o que depende da rotina de cada dia</div></div></div>
<div class="rt">Controle APCBRH: <b>{dbr(c["data"])}</b><br>Anterior: {dbr(p["data"])}<br>Laticínio: mapa {mes} · Rebanho 70105</div></header>
<div class="cards">{cards}</div>
<div class="main"><div>
<h2>Por lote no controle de {dbr(c["data"])} <small style="font-weight:400;color:#5e6b63">· ▲▼ subiu/caiu 3 pontos ou mais vs. {dbr(p["data"])}</small></h2>
<table class="lt"><thead><tr><th>Lote</th><th>Vacas</th><th>CCS ≥ 200</th><th>Novas infecções</th><th>Crônicas</th><th>Clínicas /100 vacas/30 d</th><th>Pós-parto ≥ 200</th><th>Tetos HQ 3–4<br><small>({hq_data})</small></th></tr></thead><tbody>{rows}</tbody></table>
<h2 style="margin-top:7px">Evolução do rebanho</h2>
<div class="leg"><span><i style="background:#C0392B"></i>vacas com CCS ≥ 200</span><span><i style="background:#1B3A6B"></i>novas infecções</span><span style="color:#5e6b63">tracejado = meta</span></div>{g}
</div><div>
<h2>Metas de referência</h2>
<table class="mt"><thead><tr><th>Indicador</th><th>Bom</th><th>Atenção</th><th>Agir</th></tr></thead><tbody>{metas}</tbody></table>
<h2 style="margin-top:7px">Rotina que faz diferença</h2>
<table class="rot"><tbody>{rot}</tbody></table>
</div></div>
<footer><b>Como ler:</b> CCS em mil céls/mL. Novas infecções = vacas que estavam &lt; 200 e passaram a ≥ 200 neste controle (÷ vacas &lt; 200 no anterior); crônicas = ≥ 200 nos dois controles. Mastite clínica = tratamentos do registro da fazenda entre os dois controles, contados no lote da vaca no controle atual ({dias} dias). Pós-parto = vacas no 1º controle depois do parto (só lotes com 10 ou mais). Hiperqueratose: escore de {hq_data}, % de tetos com escore 3–4 (só lotes com 40 ou mais tetos avaliados).
CCS e CPP reais do tanque = média das análises do laticínio no mês, ponderada pelo volume. As metas são referências usuais, a ajustar com o veterinário responsável; decisões de tratamento, secagem ou descarte são sempre com ele. Lote 10 = tratamento, leite desviado.</footer>
</div></body></html>'''
os.makedirs("relatorios", exist_ok=True)
out = f"relatorios/ARCAFLA_Quadro_Equipes_{dbr(c['data']).replace('/', '-')}.html"
open(out, "w", encoding="utf-8").write(html)
print(out)
