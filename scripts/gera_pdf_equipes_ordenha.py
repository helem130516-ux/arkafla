"""Folhas por equipe de ordenha (A4 paisagem): Ind5 % de ordenhas bimodais e Ind6 vacas por hora no carrossel.
Uso: python3 scripts/le_equipes_ordenha.py && python3 scripts/gera_pdf_equipes_ordenha.py
     -> relatorios/equipes/ARCAFLA_Ind5_Bimodal_<mes>.html e ARCAFLA_Ind6_Vacas_hora_<mes>.html
O número de equipes vem dos dados (3 até nov/2026; 4 a partir de dez/2026).
Metas = referência a validar com o veterinário e a fazenda.
"""
import base64
import json
import os

LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(open('assets/logo_arcafla.svg', 'rb').read()).decode()
E = json.load(open("dados/equipes_ordenha.json"))
M = E["meses"]
MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
ml = lambda m: MES[int(m[5:7]) - 1] + "/" + m[2:4]  # noqa: E731
br = lambda v, k=1: ("–" if v is None else f"{v:.{k}f}".replace(".", ","))  # noqa: E731
CORES = ["#1B3A6B", "#2E8B57", "#B7791F", "#6B4C9A", "#C0392B"]
VERDE, AMAR, VERM, NEUT = ("#dff0e4", "#1e6b3a"), ("#fbf0d4", "#8a5a00"), ("#f8dcd8", "#9b2a1e"), ("#eef1f4", "#1d2621")
meses = sorted(M)
ult, ant = meses[-1], meses[-2]


def equipes(m):
    return sorted(k for k in M[m] if k.startswith("equipe"))


def faixa(v, meta, alerta, menor_melhor=True):
    if meta is None or v is None:
        return NEUT
    if menor_melhor:
        return VERDE if v < meta else (AMAR if v <= alerta else VERM)
    return VERDE if v >= meta else (AMAR if v >= alerta else VERM)


def grafico(chave, top, meta, dec, h=300, w=660, base=0):
    eqs = sorted({e for m in meses for e in equipes(m)})
    l, t, b = 40, 14, 34
    iw, ih = w - l - 8, h - t - b
    gw = iw / len(meses)
    bw = gw * .78 / len(eqs)
    sy = lambda v: t + ih - ih * (min(v, top) - base) / (top - base)  # noqa: E731
    g = f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
    for i in range(5):
        y = base + (top - base) * i / 4
        g += f'<line x1="{l}" x2="{w-8}" y1="{sy(y):.1f}" y2="{sy(y):.1f}" stroke="#e3e7e3"/><text x="{l-5}" y="{sy(y)+4:.1f}" text-anchor="end" font-size="11" fill="#5e6b63">{br(y, 0)}</text>'
    for i, m in enumerate(meses):
        x0 = l + gw * i + gw * .11
        for j, e in enumerate(eqs):
            v = M[m].get(e, {}).get(chave)
            if v is None:
                continue
            x = x0 + j * bw
            if base:
                cx = x + bw / 2
                g += f'<circle cx="{cx:.1f}" cy="{sy(v):.1f}" r="4.5" fill="{CORES[j]}" opacity="{1 if m == ult else 0.85}"/>'
                if m == ult:
                    g += f'<text x="{cx:.1f}" y="{sy(v)-8:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{CORES[j]}">{br(v, dec)}</text>'
                continue
            g += f'<rect x="{x:.1f}" y="{sy(v):.1f}" width="{bw-1.5:.1f}" height="{t+ih-sy(v):.1f}" fill="{CORES[j]}" opacity="{1 if m == ult else 0.8}" rx="1.5"/>'
        g += f'<text x="{l+gw*i+gw/2:.1f}" y="{h-b+16:.1f}" text-anchor="middle" font-size="12" fill="#1d2621">{ml(m)}</text>'
    if meta is not None:
        g += f'<line x1="{l}" x2="{w-8}" y1="{sy(meta):.1f}" y2="{sy(meta):.1f}" stroke="#1e6b3a" stroke-width="2" stroke-dasharray="6 4"/>'
    # média do rebanho (linha)
    pts = " ".join(f"{l+gw*i+gw/2:.1f},{sy(M[m]['rebanho'][chave]):.1f}" for i, m in enumerate(meses) if M[m]['rebanho'][chave] is not None)
    g += f'<polyline points="{pts}" fill="none" stroke="#1d2621" stroke-width="1.6" stroke-dasharray="2 3"/>'
    return g + "</svg>", eqs


def folha(n, nome, titulo, chave, unid, dec, top, meta, alerta, menor_melhor, explic_t, explic, acoes, como, base=0):
    eqs = equipes(ult)
    cards = ""
    for j, e in enumerate(eqs):
        v, va = M[ult][e][chave], M[ant].get(e, {}).get(chave)
        bg, fg = faixa(v, meta, alerta, menor_melhor)
        d = (v - va) if (v is not None and va is not None) else None
        melhorou = d is not None and ((d < 0) == menor_melhor) and abs(d) >= (0.5 if dec else 3)
        piorou = d is not None and ((d > 0) == menor_melhor) and abs(d) >= (0.5 if dec else 3)
        seta = "▲" if d and d > 0 else ("▼" if d and d < 0 else "=")
        dcor = "#1e6b3a" if melhorou else ("#9b2a1e" if piorou else "#5e6b63")
        cards += (f'<div class="card" style="background:{bg[0]};border-top:6px solid {CORES[j]}">'
                  f'<div class="eq" style="color:{CORES[j]}">Equipe {e[6:]}</div>'
                  f'<div class="cv" style="color:{bg[1]}">{br(v, dec)}<small>{unid}</small></div>'
                  f'<div class="cd" style="color:{dcor}">{seta} {br(abs(d), dec) if d is not None else "–"} vs. {ml(ant)} ({br(va, dec)})</div>'
                  f'<div class="cn">{M[ult][e]["n_bimodal" if chave == "bimodal" else "n_vh"]} ordenhas no mês</div></div>')
    reb = M[ult]["rebanho"][chave]
    if meta is not None:
        if menor_melhor:
            mv, bom, at, ag = f"&lt; {br(meta, 0)}", f"Bom &lt; {br(meta, 0)}{unid}", f"Atenção {br(meta, 0)}–{br(alerta, 0)}{unid}", f"Agir &gt; {br(alerta, 0)}{unid}"
        else:
            mv, bom, at, ag = f"≥ {br(meta, 0)}", f"Bom ≥ {br(meta, 0)}", f"Atenção {br(alerta, 0)}–{br(meta - 1, 0)}", f"Agir &lt; {br(alerta, 0)}"
        meta_html = (f'<div class="meta"><div class="ml">Meta</div><div class="mv">{mv}{unid if menor_melhor else ""}<small style="font-size:16px"> {"" if menor_melhor else unid}</small></div>'
                     f'<div class="fx"><span style="background:{VERDE[0]};color:{VERDE[1]}">{bom}</span>'
                     f'<span style="background:{AMAR[0]};color:{AMAR[1]}">{at}</span>'
                     f'<span style="background:{VERM[0]};color:{VERM[1]}">{ag}</span></div>'
                     f'<div class="mr">Média das equipes: <b>{br(reb, dec)} {unid}</b></div></div>')
    else:
        meta_html = (f'<div class="meta"><div class="ml">Meta</div><div class="mv" style="font-size:30px">a definir</div>'
                     f'<div class="mr">Média das equipes: <b>{br(reb, dec)} {unid}</b></div></div>')
    g, eqs_all = grafico(chave, top, meta, dec, base=base)
    leg = "".join(f'<span><i style="background:{CORES[j]}"></i>Equipe {e[6:]}</span>' for j, e in enumerate(eqs_all))
    leg += '<span><i style="background:none;border-top:2px dashed #1d2621;height:0;width:18px"></i>média das equipes</span>'
    if meta is not None:
        leg += f'<span style="color:#1e6b3a;font-weight:700">– – – meta {"&lt;" if menor_melhor else "≥"} {br(meta, 0)}{unid if menor_melhor else ""}</span>'
    li = "".join(f"<li>{a}</li>" for a in acoes)
    html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title><style>
@page{{size:A4 landscape;margin:9mm 11mm}} *{{box-sizing:border-box}}
body{{margin:0;font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2621;background:#fff}}
.sheet{{width:275mm;height:188mm;overflow:hidden;display:flex;flex-direction:column}}
header{{display:flex;justify-content:space-between;align-items:center;border-bottom:3px solid #1d2621;padding-bottom:6px}}
.brand{{display:flex;align-items:center;gap:14px}} .logo{{height:60px}}
.num{{font-size:13px;font-weight:700;color:#5e6b63;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-family:"DejaVu Sans",Arial,sans-serif;font-size:46px;font-weight:800;margin:0;line-height:1.05;color:#14211a}}
.rt{{text-align:right;font-size:12px;color:#3e4a43;line-height:1.5}}
.top{{display:grid;grid-template-columns:repeat({len(eqs)},1fr) 1.15fr;gap:10px;margin:9px 0 6px}}
.card{{border:1px solid #d5dbd5;border-radius:10px;padding:7px 12px}} .eq{{font-size:17px;font-weight:800}}
.cv{{font-family:"DejaVu Serif",Georgia,serif;font-size:44px;font-weight:700;line-height:1.05}} .cv small{{font-size:16px;margin-left:4px}}
.cd{{font-size:12px;font-weight:700}} .cn{{font-size:11px;color:#5e6b63}}
.meta{{border:2px solid #1e6b3a55;border-radius:10px;padding:7px 14px;background:#f4faf6}}
.meta .ml{{font-size:16px;font-weight:700;color:#1e6b3a}} .meta .mv{{font-family:"DejaVu Serif",Georgia,serif;font-size:38px;font-weight:700;color:#1e6b3a;line-height:1.05}}
.fx{{display:flex;gap:5px;margin-top:4px;font-size:11px;flex-wrap:wrap}} .fx span{{padding:2px 7px;border-radius:5px}} .mr{{font-size:12.5px;margin-top:5px}}
.mid{{display:grid;grid-template-columns:1.45fr 1fr;gap:14px;flex:1}}
h2{{font-size:17px;font-weight:800;margin:4px 0 3px;padding-left:8px;border-left:5px solid #1d2621}}
.leg{{display:flex;gap:12px;font-size:11.5px;margin:2px 0;flex-wrap:wrap}} .leg span{{display:flex;align-items:center;gap:4px}} .leg i{{width:12px;height:12px;border-radius:2px;display:inline-block}}
svg{{width:100%;height:auto}}
.ex{{background:#f6f4ee;border-left:5px solid #8a5a00;border-radius:6px;padding:8px 12px;margin-bottom:8px}}
.ex h2{{color:#6b4600;margin-top:0;border:0;padding:0;font-size:18px}} .ex p{{margin:3px 0 0;font-size:12.5px;line-height:1.45}}
.ac{{background:#eef3f8;border-left:5px solid #1B3A6B;border-radius:6px;padding:8px 12px}}
.ac h2{{color:#1B3A6B;margin-top:0;border:0;padding:0;font-size:18px}} .ac ul{{margin:3px 0 0 18px;padding:0;font-size:12.5px;line-height:1.45}}
footer{{border-top:1px solid #9aa39d;margin-top:5px;padding-top:4px;font-size:9.6px;color:#3e4a43;line-height:1.38}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO}" alt="ARCAFLA – Castro, Paraná"><div><div class="num">Indicador {n} · por equipe de ordenha</div><h1>{titulo}</h1></div></div>
<div class="rt">Resultado de <b>{ml(ult)}</b> (média das ordenhas do mês)<br>Carrossel · Rebanho 70105</div></header>
<div class="top">{cards}{meta_html}</div>
<div class="mid"><div><h2>Média mensal por equipe</h2><div class="leg">{leg}</div>{g}</div><div>
<div class="ex"><h2>{explic_t}</h2><p>{explic}</p></div>
<div class="ac"><h2>O que a equipe pode fazer</h2><ul>{li}</ul></div></div></div>
<footer>{como} Fonte: registro da fazenda por ordenha (turno, equipe, % bimodal, vacas/hora). As equipes revezam os turnos (manhã, tarde e noite).</footer>
</div></body></html>'''
    os.makedirs("relatorios/equipes", exist_ok=True)
    out = f"relatorios/equipes/ARCAFLA_Ind{n}_{nome}_{ml(ult).replace('/', '-')}.html"
    open(out, "w", encoding="utf-8").write(html)
    print(out)


folha(5, "Bimodal", "Ordenha bimodal", "bimodal", "%", 1, 12, 8, 10, True,
      "O que é ordenha bimodal?",
      "É quando o leite desce <b>em duas etapas</b>: sai primeiro o leite que já está no teto, o fluxo cai e só depois vem o resto do úbere. "
      "Acontece quando a teteira é colocada <b>antes de a vaca liberar o leite</b>, por estímulo fraco ou tempo errado entre o preparo e a colocação. "
      "A teteira trabalha com o teto vazio, machuca a ponta do teto, aumenta o tempo de ordenha e o risco de mastite.",
      ["Fazer o preparo completo em todas as vacas: pré-dipping, 3 jatos (estimulam a descida do leite), pré-dipping e secagem",
       "Manter o mesmo ritmo entre o preparo e a colocação da teteira, sem pular etapas",
       "Não colocar a teteira antes da hora, mesmo com o carrossel cheio"],
      "% bimodal = média das ordenhas do mês de cada equipe (% das vacas com curva de fluxo bimodal na ordenha). Jan–jun estavam em fração na planilha e foram convertidos para %.")

folha(6, "Vacas_hora", "Vacas por hora", "vacas_hora", "vacas/h", 0, 340, 300, 280, False,
      "O que é vacas por hora?",
      "É o <b>ritmo do carrossel</b>: quantas vacas a equipe ordenha em uma hora. Mostra a organização da equipe na plataforma. "
      "Deve ser lido <b>junto com a ordenha bimodal</b>: ganhar velocidade pulando o preparo aumenta a bimodal e o risco de mastite. "
      "O ideal é ritmo alto com bimodal baixa.",
      ["Cada pessoa no seu posto, sem deixar a plataforma parar",
       "Ritmo constante, sem pular nenhuma etapa do preparo",
       "Vacas com identificação (laranja, azul, fita vermelha) já separadas antes de entrar"],
      "Vacas/hora = média das ordenhas do mês de cada equipe. Gráfico em pontos, com o eixo de 260 a 340 vacas/h para mostrar as diferenças.", base=260)
