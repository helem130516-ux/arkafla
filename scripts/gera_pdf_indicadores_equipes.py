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
import glob
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from processa_controles import classifica, le_relatorio, resumo  # noqa: E402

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
    """Média mensal ponderada pelo volume, com todas as análises do mês (já sem repetição entre mapas)."""
    por = defaultdict(list)
    for r in M["registros"]:
        if r.get(campo) is not None:
            por[r["mes"]].append(r)
    out = []
    for mes, rr in sorted(por.items(), key=lambda x: (x[0][3:], x[0][:2])):
        v = sum(r["volume_l"] for r in rr)
        out.append((mes, sum(r["volume_l"] * r[campo] for r in rr) / v, rr))
    return out


TQ_CCS, TQ_CPP = tanque_mensal("CCS"), tanque_mensal("CPP")
MESES = [f"{m:02d}/2026" for m in range(1, int(TQ_CCS[-1][0][:2]) + 1)]


def jan_nov(serie):
    d = {m: x for m, x, _ in serie}
    return [(m, d.get(m)) for m in MESES]


_ct = [le_relatorio(f) for f in ["dados/apcbrh_2025/R22_2025-12-13.xlsx", "dados/apcbrh_2025/R22_2026-01-15.xlsx"]
       + sorted(glob.glob("dados/apcbrh/R22_*.xlsx"))]
CE = [r for r in resumo(_ct, classifica(_ct)) if r["data"] >= "2026-01-01"]  # controles 2026, com jan/26


def clinica_mensal():
    cnt = Counter(t["ini"][:7] for t in F["tratamentos_2026"])
    vacas = {}
    for x in CE:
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
def barras(serie, meta, alerta, unid, top, w=640, h=315, rotulo=lambda s: s, estrito=False):
    ml, mt, mb = 40, 22, 40
    iw, ih = w - ml - 10, h - mt - mb
    bw = iw / len(serie)
    sy = lambda v: mt + ih - ih * min(v, top) / top  # noqa: E731
    g = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
    for i in range(5):
        t = top * i / 4
        g += f'<line x1="{ml}" x2="{w-10}" y1="{sy(t):.1f}" y2="{sy(t):.1f}" stroke="#e3e7e3"/><text x="{ml-5}" y="{sy(t)+4:.1f}" text-anchor="end" font-size="11" fill="#5e6b63">{br(t)}</text>'
    fs = 13 if len(serie) <= 10 else 11
    for i, (lab, v) in enumerate(serie):
        x = ml + bw * i + bw * .17
        bwid = bw * .66
        if v is None:
            g += f'<rect x="{x:.1f}" y="{mt+ih-26:.1f}" width="{bwid:.1f}" height="26" fill="none" stroke="#b8c0bb" stroke-dasharray="3 3" rx="2"/>'
            g += f'<text x="{x+bwid/2:.1f}" y="{mt+ih-9:.1f}" text-anchor="middle" font-size="9.5" fill="#8a948e">s/ dado</text>'
            g += f'<text x="{x+bwid/2:.1f}" y="{h-mb+17:.1f}" text-anchor="middle" font-size="{fs-1}" fill="#8a948e">{rotulo(lab)}</text>'
            continue
        bg, fg = cor(v + (1e-9 if estrito else 0), meta, alerta)
        g += f'<rect x="{x:.1f}" y="{sy(v):.1f}" width="{bwid:.1f}" height="{mt+ih-sy(v):.1f}" fill="{fg}" opacity="{1 if i == len(serie)-1 else 0.55}" rx="2"/>'
        g += f'<text x="{x+bwid/2:.1f}" y="{sy(v)-5:.1f}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{fg}">{br(v, 1 if top <= 20 else 0)}</text>'
        g += f'<text x="{x+bwid/2:.1f}" y="{h-mb+17:.1f}" text-anchor="middle" font-size="{fs}" fill="#1d2621">{rotulo(lab)}</text>'
    g += f'<line x1="{ml}" x2="{w-10}" y1="{sy(meta):.1f}" y2="{sy(meta):.1f}" stroke="#1e6b3a" stroke-width="2" stroke-dasharray="6 4"/>'
    g += '</svg>'
    return g


def lotes_svg(chave, meta, alerta, unid, top, w=640, h=200, estrito=False):
    ks = [k for k in sorted(LOT, key=lambda s: int(s) if s.isdigit() else 999) if k != "10" and LOT[k][chave] is not None]
    return barras([(k, LOT[k][chave]) for k in ks], meta, alerta, unid, top, w=w, h=h, estrito=estrito,
                  rotulo=lambda k: f"Lote {k}")


def folha(n, nome, titulo, pergunta, valor, unid, meta, alerta, sub, graf_t, graf, explic_t, explic, acoes, como,
          graf2_t=None, graf2=None, estrito=False):
    """estrito=True: meta é 'abaixo de' (valor igual à meta já é atenção)."""
    ok = valor < meta if estrito else valor <= meta
    bg, fg = VERDE if ok else (AMAR if valor <= alerta else VERM)
    status = "Na meta" if ok else ("Atenção" if valor <= alerta else "Fora da meta")
    numerada = any(a[:1].isdigit() for a in acoes)
    li = '<li style="list-style:none;margin-left:-14px">' if numerada else "<li>"
    acoes_html = "".join(f"{li}{a}</li>" for a in acoes)
    meta_txt = f"&lt; {br(meta)}{unid}" if estrito else f"até {br(meta)}{unid}"
    bom_txt = f"Bom &lt; {br(meta)}{unid}" if estrito else f"Bom ≤ {br(meta)}{unid}"
    lm = f'<span class="lm">– – – meta {"&lt; " if estrito else ""}{br(meta)}{unid}</span>'
    g2 = f'<h2 style="margin-top:6px">{graf2_t} {lm}</h2>{graf2}' if graf2 else ""
    html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title><style>
@page{{size:A4 landscape;margin:9mm 11mm}} *{{box-sizing:border-box}}
body{{margin:0;font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2621;background:#fff}}
.sheet{{width:275mm;height:188mm;overflow:hidden;display:flex;flex-direction:column}}
header{{display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #1d2621;padding-bottom:6px}}
.brand{{display:flex;align-items:center;gap:14px}} .logo{{height:60px}}
.num{{font-size:13px;font-weight:700;color:#5e6b63;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-family:"DejaVu Sans",Arial,sans-serif;font-size:46px;font-weight:800;margin:0;line-height:1.05;color:#14211a;letter-spacing:-.01em}} .q{{font-size:16px;font-weight:700;color:#1B3A6B;margin-top:4px}}
.rt{{text-align:right;font-size:12px;color:#3e4a43;line-height:1.5}}
.top{{display:grid;grid-template-columns:1.05fr 1fr;gap:14px;margin:9px 0 5px}}
.big{{background:{bg[0]};border:2px solid {fg}55;border-radius:12px;padding:8px 18px;display:flex;align-items:center;gap:22px}}
.bv{{white-space:nowrap;font-family:"DejaVu Serif",Georgia,serif;font-size:64px;font-weight:700;color:{fg};line-height:1}} .bv small{{font-size:21px;margin-left:6px}}
.st{{font-size:26px;font-weight:700;color:{fg}}} .bs{{font-size:12.5px;color:#3e4a43;margin-top:4px;line-height:1.4}}
.meta{{border:2px solid #1e6b3a55;border-radius:12px;padding:8px 18px;background:#f4faf6}}
.meta .ml{{font-size:16px;font-weight:700;color:#1e6b3a}} .meta .mv{{font-family:"DejaVu Serif",Georgia,serif;font-size:42px;font-weight:700;color:#1e6b3a;line-height:1.05}}
.fx{{display:flex;gap:6px;margin-top:6px;font-size:12px}} .fx span{{padding:3px 9px;border-radius:5px}}
.mid{{display:grid;grid-template-columns:1.35fr 1fr;gap:14px;flex:1}} h2{{font-size:17px;font-weight:800;margin:4px 0 3px;padding-left:8px;border-left:5px solid #1d2621}}
svg{{width:100%;height:auto}} .lm{{font-size:12px;font-weight:700;color:#1e6b3a;margin-left:6px;white-space:nowrap}}
.ex{{background:#f6f4ee;border-left:5px solid #8a5a00;border-radius:6px;padding:7px 12px;margin-bottom:8px}}
.ex h2{{color:#6b4600;margin-top:0;border:0;padding:0;font-size:18px}} .ex p{{margin:3px 0 0;font-size:12.5px;line-height:1.45}}
.ac{{background:#eef3f8;border-left:5px solid #1B3A6B;border-radius:6px;padding:7px 12px}}
.ac h2{{color:#1B3A6B;margin-top:0;border:0;padding:0;font-size:18px}}
.imp{{display:block;background:#f8dcd8;color:#7a1f14;border-radius:5px;padding:5px 8px;margin:5px 0 0 0;font-size:13px}}
.ac li:has(.imp){{list-style:none}} .ac ul{{margin:3px 0 0 18px;padding:0;font-size:12.5px;line-height:1.45}}
footer{{border-top:1px solid #9aa39d;margin-top:5px;padding-top:4px;font-size:9.6px;color:#3e4a43;line-height:1.38}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO}" alt="ARCAFLA – Castro, Paraná"><div><div class="num">Indicador {n} · equipes de ordenha</div><h1>{titulo}</h1></div></div>
<div class="rt">Resultado de <b>{sub["quando"]}</b><br>Rebanho 70105</div></header>
<div class="top"><div class="big"><div class="bv">{br(valor, sub.get("dec", 1))}<small>{sub["unid"]}</small></div><div><div class="st">{status}</div><div class="bs">{sub["texto"]}</div></div></div>
<div class="meta"><div class="ml">Meta</div><div class="mv">{meta_txt}</div>
<div class="fx"><span style="background:{VERDE[0]};color:{VERDE[1]}">{bom_txt}</span><span style="background:{AMAR[0]};color:{AMAR[1]}">Atenção {br(meta)}–{br(alerta)}{unid}</span><span style="background:{VERM[0]};color:{VERM[1]}">Agir &gt; {br(alerta)}{unid}</span></div></div></div>
<div class="mid"><div><h2>{graf_t} {lm}</h2>{graf}{g2}</div><div>
<div class="ex"><h2>{explic_t}</h2><p>{explic}</p></div>
<div class="ac"><h2>O que a equipe pode fazer</h2><ul>{acoes_html}</ul></div></div></div>
<footer>{como} Metas a validar com o veterinário responsável; decisões de tratamento, secagem ou descarte são sempre com ele.</footer>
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
folha(1, "CCS_tanque", "CCS do tanque", "Quanto de células somáticas tem o leite que entregamos ao laticínio?",
      v, "", 200, 300, dict(quando=f"{mesl(mes)} (laticínio)", unid="mil/mL", dec=0,
      texto=f"Média das {len(rr)} análises do mês, ponderada pelo volume.<br>Mês anterior: {br(TQ_CCS[-2][1])} mil/mL."),
      "CCS real do tanque por mês (mil células/mL)", barras([(mesl(m), x) for m, x in jan_nov(TQ_CCS)], 200, 300, "", 400, h=360),
      "O que é CCS?",
      "<b>Contagem de Células Somáticas.</b> São principalmente células de defesa da vaca, que passam para o leite quando o úbere "
      "tem infecção (mastite). Quanto mais alta a CCS do tanque, mais vacas com mastite, muitas sem nenhum sinal visível. "
      "CCS alta significa menos leite produzido, leite de pior qualidade e menor pagamento.",
      ["<b>Seguir os protocolos de ordenha:</b>",
       "1. Aplicação do pré-dipping",
       "2. 3 jatos: identificar mastite clínica e auxiliar a estimulação do animal na ordenha",
       "3. Aplicação do pré-dipping",
       "4. Secagem eficiente, retirando todo o excesso de sujidade da cobertura do teto",
       "5. Colocação da teteira: ficar atento aos animais com identificação <b>azul</b> no úbere, que significa animal com teto seco",
       "<span class='imp'><b>Importante:</b> vacas do lote 10, identificadas com fitas <b>vermelhas</b>, estão em carência de tratamento. Nunca passam pelo carrossel.</span>"],
      "Valor real medido pelo laticínio (mapa de fornecimento do Pool), média das análises do mês ponderada pelo volume. Entra no pagamento por qualidade. ")

# 2. CPP
mes, v, rr = TQ_CPP[-1]
folha(2, "CPP_tanque", "CPP do tanque", "O leite está limpo e bem resfriado? (bactérias no leite)",
      v, "", 10, 20, dict(quando=f"{mesl(mes)} (laticínio)", unid="mil UFC/mL", dec=0,
      texto=f"Média das {len(rr)} análises com CPP no mês, ponderada pelo volume.<br>Maior análise do mês: {br(max(r['CPP'] for r in rr))} mil UFC/mL."),
      "CPP real do tanque por mês (mil UFC/mL)", barras([(mesl(m), x) for m, x in jan_nov(TQ_CPP)], 10, 20, "", 60, h=210, estrito=True),
      "O que é CPP?",
      "<b>Contagem Padrão em Placas.</b> É a quantidade de bactérias no leite do tanque (UFC = unidades formadoras de colônia). "
      "Vem principalmente de tetos sujos, equipamento mal lavado e leite mal resfriado. CPP alta estraga o leite mais rápido e reduz o pagamento.",
      ["Tetos limpos e secos antes de colocar as teteiras",
       "Lavar o equipamento logo após cada ordenha, seguindo o procedimento",
       "Conferir a temperatura do tanque e avisar se passar do normal",
       "<b>Cuidados do amostrador:</b> sempre manter limpos a geladeira e os copos de amostra de leite do tirador de amostras"],
      "Contagem padrão em placas (CPP) medida pelo laticínio, média das análises do mês ponderada pelo volume. Mostra higiene da ordenha, limpeza do equipamento e resfriamento do leite. ",
      graf2_t=f"Análises de {mesl(mes)} (tanque · período)",
      graf2=barras([(f"T{r['tanque']}·{r['periodo']}", r["CPP"]) for r in sorted(rr, key=lambda r: (r["tanque"], r["periodo"]))], 10, 20, "", 60, h=190, estrito=True), estrito=True)

# 3. Novas infecções
ev = CE
folha(3, "Novas_infeccoes", "Novas infecções", "Quantas vacas sadias pegaram mastite entre um controle e outro?",
      c["taxa_ni"], "%", 10, 15, dict(quando=f"controle {ULT}", unid="%",
      texto=f"{c['N']} vacas passaram de &lt; 200 para ≥ 200 mil.<br>Controle anterior ({dbr(p['data'])}): {br(p['taxa_ni'],1)}%."),
      "Evolução no rebanho (% das vacas sadias)", barras([(dl(e["data"]), e["taxa_ni"]) for e in ev], 10, 15, "%", 40, h=210, estrito=True),
      "O que é nova infecção?",
      "É a vaca que estava <b>sadia</b> (CCS abaixo de 200 mil) no controle anterior e passou para <b>200 mil ou mais</b> neste. "
      "Quase sempre é mastite <b>sem sinal visível</b>: o leite parece normal, mas a vaca produz menos e aumenta a CCS do tanque. "
      "As bactérias entram pelo canal do teto: mãos e teteiras contaminadas, teto molhado ou sujo, entrada de ar no conjunto "
      "e vaca deitada logo após a ordenha, com o teto ainda aberto. Muitas viram crônicas.",
      ["<b>Seguir os protocolos de ordenha:</b>",
       "1. Luvas limpas; trocar ou lavar quando sujar",
       "2. Pré-dipping e 3 jatos, depois pré-dipping",
       "3. Secagem eficiente: teto limpo e seco antes da teteira",
       "4. Teteira sem entrada de ar; não deixar cair no chão; atenção ao úbere com identificação <b>azul</b> (teto seco)",
       "5. Pós-dipping com cobertura completa do teto, em todas as vacas",
       "6. Após a ordenha: vacas com comida fresca no cocho, para ficarem em pé enquanto o teto fecha",
       "<span class='imp'><b>Importante:</b> vacas do lote 10 (fitas <b>vermelhas</b>) nunca passam pelo carrossel; vaca com sinal de mastite: identificar de <b>laranja</b> e comunicar.</span>"],
      "Controle leiteiro APCBRH. Novas infecções = vacas com CCS &lt; 200 no controle anterior que passaram a ≥ 200 neste, ÷ vacas &lt; 200 no anterior. Jan/26 (15/01) comparado com 13/12/2025; intervalos de 15 a 37 dias.",
      graf2_t=f"Por lote em {dl(c['data'])} (sem o lote 10)", graf2=lotes_svg("ni", 10, 15, "%", 40, estrito=True),
      estrito=True)

# 4. Mastite clínica
m, v, n, nv = CLM[-1]
folha(4, "Mastite_clinica", "Mastite clínica", "Quantos casos de mastite visível tratamos por mês?",
      v, "%", 5, 7, dict(quando=f"{mesl2(m)} (registro da fazenda)", unid="%",
      texto=f"{br(v,1)} casos para cada 100 vacas em lactação no mês.<br>{n} tratamentos, cerca de {nv} vacas. Mês anterior: {br(CLM[-2][1],1)}%."),
      "Casos por 100 vacas por mês (%)", barras([(mesl2(mm), x) for mm, x, _, _ in CLM], 5, 7, "%", 12, h=210, estrito=True),
      "O que é mastite clínica?",
      "É a mastite que <b>dá para ver</b>: grumos, pus ou leite aguado nos primeiros jatos, ou quarto inchado, quente e dolorido. "
      "O indicador mostra quantos casos tratamos no mês para cada 100 vacas em lactação.",
      ["Seguir o protocolo de ordenha estabelecido",
       "Sinais clínicos de mastite: identificar o animal, sempre de <b>laranja</b>; coletar a amostra do quarto infectado e aplicar o anti-inflamatório indicado",
       "Sempre comunicar: se for preciso levar o animal ao tratamento com antibiótico (mastite grau 2 ou 3), a equipe da sanidade fará o acompanhamento do caso"],
      "Tratamentos de mastite do registro da fazenda (MASTITE_2026.xlsx), por 100 vacas em lactação e por 30 dias. Por lote: tratamentos entre os dois controles, no lote da vaca no controle atual.",
      graf2_t=f"Por lote, entre {dl(p['data'])} e {dl(c['data'])} (sem o lote 10, %)", graf2=lotes_svg("cl", 5, 7, "%", 16, h=180, estrito=True),
      estrito=True)
