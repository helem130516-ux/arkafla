"""Folhas individuais (A4 paisagem) de indicadores para as equipes de ordenha: resultado atual, meta e evolução.
Uso: python3 scripts/gera_pdf_indicadores_equipes.py -> relatorios/equipes/ARCAFLA_Ind<N>_<nome>_dd-mm-aaaa.html
Depois: node scripts/html_para_pdf.js <html> <pdf> (o script imprime a lista de arquivos).
Metas = referências usuais, a validar com o veterinário responsável.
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
MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
br = lambda v, k=0: ("–" if v is None else f"{v:.{k}f}".replace(".", ","))  # noqa: E731
dbr = lambda s: date.fromisoformat(s).strftime("%d/%m/%Y")  # noqa: E731
VERDE, AMAR, VERM = ("#dff0e4", "#1e6b3a"), ("#fbf0d4", "#8a5a00"), ("#f8dcd8", "#9b2a1e")
c, p = C[-1], C[-2]
ULT = dbr(c["data"])


def cor(v, meta, alerta):
    return VERDE if v <= meta else (AMAR if v <= alerta else VERM)


# ---------- dados ----------
def por_lote(ci):
    rs = [r for r in R if int(r["ci"]) == ci]
    ini, fim = C[ci - 2]["data"], C[ci - 1]["data"]
    dias = (date.fromisoformat(fim) - date.fromisoformat(ini)).days
    lot = {r["vaca"]: r["lote"] for r in rs}
    L = defaultdict(Counter)
    for r in rs:
        L[r["lote"]]["n"] += 1
        L[r["lote"]]["el"] += float(r["ccs"]) >= 200
        L[r["lote"]][r["cls"]] += 1
    for t in F["tratamentos_2026"]:
        if ini < t["ini"] <= fim and str(t["vaca"]) in lot:
            L[lot[str(t["vaca"])]]["trat"] += 1
    out = {}
    for k, x in L.items():
        sn = x["S"] + x["N"]
        out[k] = dict(n=x["n"], el=100 * x["el"] / x["n"], ni=100 * x["N"] / sn if sn else None,
                      cl=100 * x["trat"] / x["n"] * 30 / dias)
    return out


LOT = por_lote(c["ci"])
LOTP = por_lote(p["ci"])


def tanque_mensal(campo):
    """Média mensal ponderada pelo volume; usa o mapa mais recente que traz o mês."""
    por = defaultdict(dict)
    for r in M["registros"]:
        if r.get(campo) is None:
            continue
        por[r["mes"]].setdefault(r["fonte"], []).append(r)
    out = []
    for mes, fontes in sorted(por.items(), key=lambda x: (x[0][3:], x[0][:2])):
        rr = fontes[max(fontes)]
        v = sum(r["volume_l"] for r in rr)
        out.append((mes, sum(r["volume_l"] * r[campo] for r in rr) / v, rr))
    return out


TQ_CCS, TQ_CPP = tanque_mensal("CCS"), tanque_mensal("CPP")


def clinica_mensal():
    cnt = Counter(t["ini"][:7] for t in F["tratamentos_2026"])
    vacas = {}
    for x in C:
        vacas[x["data"][:7]] = x["n_lin"]
    ult = max(t["ini"] for t in F["tratamentos_2026"])
    out = []
    for m in sorted(cnt):
        if m not in vacas:
            continue
        y, mm = int(m[:4]), int(m[5:])
        dias = ((date(y + (mm == 12), mm % 12 + 1, 1)) - date(y, mm, 1)).days
        if m == ult[:7]:
            dias = int(ult[8:10])
        out.append((m, 100 * cnt[m] / vacas[m] * 30 / dias, cnt[m], vacas[m]))
    return out


CLM = clinica_mensal()


# ---------- desenho ----------
def barras(serie, meta, alerta, unid, top, w=640, h=315, rotulo=lambda s: s):
    ml, mt, mb = 40, 22, 40
    iw, ih = w - ml - 10, h - mt - mb
    bw = iw / len(serie)
    sy = lambda v: mt + ih - ih * min(v, top) / top  # noqa: E731
    g = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
    for i in range(5):
        t = top * i / 4
        g += f'<line x1="{ml}" x2="{w-10}" y1="{sy(t):.1f}" y2="{sy(t):.1f}" stroke="#e3e7e3"/><text x="{ml-5}" y="{sy(t)+4:.1f}" text-anchor="end" font-size="11" fill="#5e6b63">{br(t)}</text>'
    for i, (lab, v) in enumerate(serie):
        bg, fg = cor(v, meta, alerta)
        x = ml + bw * i + bw * .17
        bwid = bw * .66
        g += f'<rect x="{x:.1f}" y="{sy(v):.1f}" width="{bwid:.1f}" height="{mt+ih-sy(v):.1f}" fill="{fg}" opacity="{1 if i == len(serie)-1 else 0.55}" rx="2"/>'
        g += f'<text x="{x+bwid/2:.1f}" y="{sy(v)-5:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="{fg}">{br(v, 1 if top <= 20 else 0)}</text>'
        g += f'<text x="{x+bwid/2:.1f}" y="{h-mb+17:.1f}" text-anchor="middle" font-size="12" fill="#1d2621">{rotulo(lab)}</text>'
    g += f'<line x1="{ml}" x2="{w-10}" y1="{sy(meta):.1f}" y2="{sy(meta):.1f}" stroke="#1e6b3a" stroke-width="2" stroke-dasharray="6 4"/>'
    g += f'<rect x="{ml+2}" y="{sy(meta)-17:.1f}" width="74" height="15" rx="3" fill="#fff" opacity="0.85"/><text x="{ml+6}" y="{sy(meta)-5:.1f}" font-size="12" font-weight="700" fill="#1e6b3a">meta {br(meta)}{unid}</text></svg>'
    return g


def lotes_svg(chave, meta, alerta, unid, top):
    ks = [k for k in sorted(LOT, key=lambda s: int(s) if s.isdigit() else 999) if k != "10" and LOT[k][chave] is not None]
    return barras([(k, LOT[k][chave]) for k in ks], meta, alerta, unid, top, w=440, h=300,
                  rotulo=lambda k: f"Lote {k}")


def folha(n, nome, titulo, pergunta, valor, unid, k, meta, alerta, sub, graf_t, graf, graf2_t, graf2, acoes, como):
    bg, fg = cor(valor, meta, alerta)
    status = "Na meta" if valor <= meta else ("Atenção" if valor <= alerta else "Fora da meta")
    acoes_html = "".join(f"<li>{a}</li>" for a in acoes)
    html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title><style>
@page{{size:A4 landscape;margin:9mm 11mm}} *{{box-sizing:border-box}}
body{{margin:0;font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2621;background:#fff}}
.sheet{{width:275mm;height:188mm;overflow:hidden;display:flex;flex-direction:column}}
header{{display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #1d2621;padding-bottom:6px}}
.brand{{display:flex;align-items:center;gap:14px}} .logo{{height:60px}}
.num{{font-size:13px;color:#5e6b63;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-family:"DejaVu Serif",Georgia,serif;font-size:32px;margin:0;line-height:1.1}} .q{{font-size:14px;color:#3e4a43;margin-top:3px}}
.rt{{text-align:right;font-size:12px;color:#3e4a43;line-height:1.5}}
.top{{display:grid;grid-template-columns:1.05fr 1fr;gap:14px;margin:10px 0 6px}}
.big{{background:{bg[0]};border:2px solid {fg}55;border-radius:12px;padding:10px 18px;display:flex;align-items:center;gap:22px}}
.bv{{white-space:nowrap;font-family:"DejaVu Serif",Georgia,serif;font-size:70px;font-weight:700;color:{fg};line-height:1}} .bv small{{font-size:22px;margin-left:6px}}
.st{{font-size:22px;font-weight:700;color:{fg}}} .bs{{font-size:13px;color:#3e4a43;margin-top:4px;line-height:1.4}}
.meta{{border:2px solid #1e6b3a55;border-radius:12px;padding:10px 18px;background:#f4faf6}}
.meta .ml{{font-size:13px;color:#3e4a43}} .meta .mv{{font-family:"DejaVu Serif",Georgia,serif;font-size:46px;font-weight:700;color:#1e6b3a;line-height:1.05}}
.fx{{display:flex;gap:6px;margin-top:6px;font-size:12px}} .fx span{{padding:3px 9px;border-radius:5px}}
.mid{{display:grid;grid-template-columns:1.45fr 1fr;gap:14px;flex:1}} h2{{font-size:14px;margin:4px 0 2px}}
svg{{width:100%;height:auto}} .ac{{background:#eef3f8;border-left:5px solid #1B3A6B;border-radius:6px;padding:8px 12px;margin-top:2px}}
.ac h2{{color:#1B3A6B;margin-top:0}} .ac ul{{margin:4px 0 0 18px;padding:0;font-size:13px;line-height:1.5}}
footer{{border-top:1px solid #9aa39d;margin-top:5px;padding-top:4px;font-size:9.8px;color:#3e4a43;line-height:1.38}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO}" alt="ARCAFLA – Castro, Paraná"><div><div class="num">Indicador {n} · equipes de ordenha</div><h1>{titulo}</h1><div class="q">{pergunta}</div></div></div>
<div class="rt">Resultado de <b>{sub["quando"]}</b><br>Rebanho 70105</div></header>
<div class="top"><div class="big"><div class="bv">{br(valor, sub.get("dec", 1))}<small>{sub["unid"]}</small></div><div><div class="st">{status}</div><div class="bs">{sub["texto"]}</div></div></div>
<div class="meta"><div class="ml">Meta</div><div class="mv">até {br(meta)}{unid}</div>
<div class="fx"><span style="background:{VERDE[0]};color:{VERDE[1]}">Bom ≤ {br(meta)}{unid}</span><span style="background:{AMAR[0]};color:{AMAR[1]}">Atenção {br(meta)}–{br(alerta)}{unid}</span><span style="background:{VERM[0]};color:{VERM[1]}">Agir &gt; {br(alerta)}{unid}</span></div></div></div>
<div class="mid"><div><h2>{graf_t}</h2>{graf}</div><div><h2>{graf2_t}</h2>{graf2}
<div class="ac"><h2>O que a equipe pode fazer</h2><ul>{acoes_html}</ul></div></div></div>
<footer>{como} Metas = referências usuais em qualidade do leite, a validar com o veterinário responsável; decisões de tratamento, secagem ou descarte são sempre com ele.</footer>
</div></body></html>'''
    os.makedirs("relatorios/equipes", exist_ok=True)
    out = f"relatorios/equipes/ARCAFLA_Ind{n}_{nome}_{ULT.replace('/', '-')}.html"
    open(out, "w", encoding="utf-8").write(html)
    print(out)


mesl = lambda m: MES[int(m[:2]) - 1] + "/" + m[5:7]  # "11/2026" -> nov/26  # noqa: E731
mesl2 = lambda m: MES[int(m[5:7]) - 1] + "/" + m[2:4]  # "2026-11" -> nov/26  # noqa: E731
dl = lambda s: s[8:10] + "/" + s[5:7]  # noqa: E731

# 1. CCS real do tanque
mes, v, rr = TQ_CCS[-1]
tq = sorted({r["tanque"] for r in rr})
tq_serie = []
for t in tq:
    x = [r for r in rr if r["tanque"] == t]
    tq_serie.append((f"Tanque {t}", sum(r["volume_l"] * r["CCS"] for r in x) / sum(r["volume_l"] for r in x)))
folha(1, "CCS_tanque", "CCS do tanque", "Quanto de células somáticas tem o leite que entregamos ao laticínio?",
      v, "", "tq", 200, 300, dict(quando=f"{mesl(mes)} (laticínio)", unid="mil/mL", dec=0,
      texto=f"Média das {len(rr)} análises do mês, ponderada pelo volume.<br>Mês anterior: {br(TQ_CCS[-2][1])} mil/mL."),
      "CCS real do tanque por mês (mil células/mL)", barras([(mesl(m), x) for m, x, _ in TQ_CCS], 200, 300, "", 400),
      f"Por tanque em {mesl(mes)}", barras(tq_serie, 200, 300, "", 400, w=440),
      ["Teste da caneca em todas as vacas: achou grumo, separar o leite e avisar",
       "Vacas do lote 10 e em carência: leite nunca vai para o tanque",
       "Seguir a rotina de pré e pós-dipping em todas as vacas"],
      "Valor real medido pelo laticínio (mapa de fornecimento do Pool), média das análises do mês ponderada pelo volume. Influencia o pagamento por qualidade.")

# 2. CPP
mes, v, rr = TQ_CPP[-1]
folha(2, "CPP_tanque", "CPP do tanque", "O leite está limpo e bem resfriado? (bactérias no leite)",
      v, "", "cpp", 20, 50, dict(quando=f"{mesl(mes)} (laticínio)", unid="mil UFC/mL", dec=0,
      texto=f"Média das {len(rr)} análises com CPP no mês, ponderada pelo volume.<br>Maior análise do mês: {br(max(r['CPP'] for r in rr))} mil UFC/mL."),
      "CPP real do tanque por mês (mil UFC/mL)", barras([(mesl(m), x) for m, x, _ in TQ_CPP], 20, 50, "", 60),
      "Análises do mês (tanque · período)", barras([(f"T{r['tanque']}·{r['periodo']}", r["CPP"]) for r in sorted(rr, key=lambda r: (r["tanque"], r["periodo"]))], 20, 50, "", 60, w=440),
      ["Tetos limpos e secos antes de colocar as teteiras",
       "Lavar o equipamento logo após cada ordenha, seguindo o procedimento",
       "Conferir a temperatura do tanque e avisar se passar do normal"],
      "Contagem padrão em placas (CPP) medida pelo laticínio. Mostra higiene da ordenha, limpeza do equipamento e resfriamento do leite.")

# 3. Vacas com CCS >= 200
ev = C[1:]
folha(3, "Vacas_CCS_200", "Vacas com CCS alta", "Quantas vacas estão com mais de 200 mil células no controle leiteiro?",
      c["pct_el"], "%", "el", 20, 30, dict(quando=f"controle {ULT}", unid="%",
      texto=f"{c['n_el']} de {c['n_lin']} vacas com CCS ≥ 200 mil.<br>Controle anterior ({dbr(p['data'])}): {br(p['pct_el'],1)}%."),
      "Evolução no rebanho (% das vacas)", barras([(dl(e["data"]), e["pct_el"]) for e in ev], 20, 30, "%", 60),
      f"Por lote em {dl(c['data'])} (sem o lote 10)", lotes_svg("el", 20, 30, "%", 60),
      ["Teste da caneca: vaca com grumo é mastite clínica, avisar na hora",
       "Ordenha completa, sem deixar leite e sem sobreordenhar",
       "Pós-dipping cobrindo todo o teto, em todas as vacas"],
      "Controle leiteiro APCBRH (Relatório 2.2). Cada vaca com CCS ≥ 200 mil células/mL provavelmente tem mastite subclínica, que não aparece no teste da caneca.")

# 4. Novas infecções
folha(4, "Novas_infeccoes", "Novas infecções", "Quantas vacas sadias pegaram mastite entre um controle e outro?",
      c["taxa_ni"], "%", "ni", 10, 15, dict(quando=f"controle {ULT}", unid="%",
      texto=f"{c['N']} vacas passaram de &lt; 200 para ≥ 200 mil.<br>Controle anterior ({dbr(p['data'])}): {br(p['taxa_ni'],1)}%."),
      "Evolução no rebanho (% das vacas sadias)", barras([(dl(e["data"]), e["taxa_ni"]) for e in ev], 10, 15, "%", 40),
      f"Por lote em {dl(c['data'])} (sem o lote 10)", lotes_svg("ni", 10, 15, "%", 40),
      ["É o indicador que mais depende da rotina de ordenha",
       "Luvas limpas e pré-dipping com tempo de contato antes de secar",
       "Conjunto alinhado, sem entrada de ar; não deixar a teteira cair no chão"],
      "Novas infecções = vacas com CCS &lt; 200 no controle anterior que passaram a ≥ 200 neste (÷ vacas &lt; 200 no anterior). Mostra quantas vacas se infectaram no período.")

# 5. Mastite clínica
m, v, n, nv = CLM[-1]
folha(5, "Mastite_clinica", "Mastite clínica", "Quantos casos de mastite com grumo/leite alterado tratamos por mês?",
      v, "", "cl", 3, 5, dict(quando=f"{mesl2(m)} (registro da fazenda)", unid="/100 vacas",
      texto=f"Casos por 100 vacas em 30 dias.<br>{n} tratamentos no mês, para cerca de {nv} vacas em lactação (por 30 dias).<br>Mês anterior: {br(CLM[-2][1],1)}."),
      "Casos por 100 vacas por mês", barras([(mesl2(mm), x) for mm, x, _, _ in CLM], 3, 5, "", 12),
      f"Por lote, entre {dl(p['data'])} e {dl(c['data'])} (sem o lote 10)", lotes_svg("cl", 3, 5, "", 16),
      ["Teste da caneca em todas as vacas, todos os quartos, toda ordenha",
       "Anotar sempre: vaca, quarto, data e produto",
       "Vaca tratada vai para o lote 10 e é ordenhada por último"],
      "Tratamentos de mastite do registro da fazenda (MASTITE_2026.xlsx), por 100 vacas em lactação e por 30 dias. Por lote: tratamentos entre os dois controles, no lote da vaca no controle atual.")
