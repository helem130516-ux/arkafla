"""Folha "Secagem e Benzafort: CCS pós-parto" (A4 paisagem, layout dos modelos ARCAFLA).
Uso: python3 scripts/gera_pdf_benzafort_modelo.py -> relatorios/ARCAFLA_Secagem_Benzafort_dd-mm-aaaa.html
Depois: node scripts/html_para_pdf.js <html> <pdf>
Resultado principal: tudo pelos controles APCBRH (CCS à secagem = média dos controles nos 60 dias antes;
pós-parto = 1º e 2º controle após o parto, período seco 20–120 dias).
"""
import base64
import json
import os
import subprocess
import sys
from datetime import date

D = os.path.dirname(__file__)
subprocess.run([sys.executable, os.path.join(D, "compara_secagem_benzafort.py")], check=True, capture_output=True)
E = json.load(open("saida/secagem_benzafort.json"))
ctr = E["controles"]
ult = date.fromisoformat(ctr[-1]).strftime("%d/%m/%Y")
ini = date.fromisoformat(ctr[0]).strftime("%d/%m/%Y")
LOGO_URI = 'data:image/svg+xml;base64,' + base64.b64encode(open('assets/logo_arcafla.svg', 'rb').read()).decode()
CB, CS = "#1B3A6B", "#9AA39D"
br = lambda v, k=0: ("–" if v is None else f"{v:.{k}f}".replace(".", ","))  # noqa: E731
I, C = E["inconsistencias"], E["conferencia_base"]
A = E["fonte_apcbrh_total"]["grupos"]
b, s = A["Benzafort"], A["Sem Benzafort"]
MV = E["mesmas_vacas"]
pb, ps = MV["Benzafort"]["planilha"], MV["Sem Benzafort"]["planilha"]


def card(t, v, sub, foot):
    return f'<div class="card"><div class="ct">{t}</div><div class="cv">{v}<small>{sub}</small></div><div class="cc">{foot}</div></div>'


cards = (card("Secagens avaliadas", f'{b["n"]} / {s["n"]}', "com / sem",
              f'de {I["linhas"]} na planilha · com controle antes e depois') +
         card("Infectadas à secagem (≥ 200)", f'{br(b["infectadas_seca"])}% / {br(s["infectadas_seca"])}%', "com / sem",
              "Benzafort usado mais nas infectadas") +
         card("Cura no 1º controle", f'{br(b["cura_c1"])}% / {br(s["cura_c1"])}%', "com / sem",
              f'infectadas: {b["n_inf"]} com · {s["n_inf"]} sem Benzafort') +
         card("Nova infecção no 1º controle", f'{br(b["ni_c1"])}% / {br(s["ni_c1"])}%', "com / sem",
              f'sadias: {b["n_san"]} com · {s["n_san"]} sem Benzafort'))

ind = [("Cura 1º ctrl", "cura_c1", "n_inf"), ("Cura 2º ctrl", "cura_c2", "n_inf2"),
       ("Nova infec. 1º ctrl", "ni_c1", "n_san"), ("Nova infec. 2º ctrl", "ni_c2", "n_san2")]
W, H, ml, mt, mb = 700, 300, 40, 18, 46
iw, ih = W - ml - 10, H - mt - mb
gw = iw / len(ind)
g = f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
for t in range(0, 101, 20):
    y = mt + ih - ih * t / 100
    g += f'<line x1="{ml}" x2="{W-10}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e3e7e3"/><text x="{ml-6}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#5e6b63">{t}%</text>'
for i, (lab, k, nk) in enumerate(ind):
    x0 = ml + gw * i
    for j, (gr, cor) in enumerate(((b, CB), (s, CS))):
        v = gr[k] or 0
        w = gw * .32; x = x0 + gw * .16 + j * (w + 4)
        h = ih * v / 100; y = mt + ih - h
        g += f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{cor}"/>'
        g += f'<text x="{x+w/2:.1f}" y="{y-4:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="#1d2621">{br(gr[k])}</text>'
        g += f'<text x="{x+w/2:.1f}" y="{mt+ih+14:.1f}" text-anchor="middle" font-size="9.5" fill="#5e6b63">n={gr[nk]}</text>'
    g += f'<text x="{x0+gw/2:.1f}" y="{mt+ih+31:.1f}" text-anchor="middle" font-size="11.5" fill="#1d2621">{lab}</text>'
g += f'<line x1="{ml+gw*2:.1f}" x2="{ml+gw*2:.1f}" y1="{mt}" y2="{mt+ih+36}" stroke="#9aa39d" stroke-dasharray="3 3"/></svg>'

TB = E["fonte_apcbrh_total"]["bisnaga"]
rows = ""
for nm in sorted({k.split(" + ")[0] for k in TB}):
    for lab in ("Benzafort", "sem Benzafort"):
        v = TB[f"{nm} + {lab}"]
        rows += (f'<tr{" class=t" if lab == "Benzafort" else ""}><td>{nm.title() if lab == "Benzafort" else ""}</td><td>{"com" if lab == "Benzafort" else "sem"}</td>'
                 f'<td>{v["n"]}</td><td>{br(v["infectadas_seca"])}%</td><td>{br(v["cura_c1"])}% <small>({v["n_inf"]})</small></td>'
                 f'<td>{br(v["ni_c1"])}% <small>({v["n_san"]})</small></td><td>{br(v["el_c1"])}%</td><td>{br(v["el_c2"])}%</td></tr>')

html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Secagem e Benzafort</title><style>
@page{{size:A4 landscape;margin:9mm 11mm}} *{{box-sizing:border-box}}
body{{margin:0;font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2621;background:#fff}}
.sheet{{width:275mm;height:190mm;display:flex;flex-direction:column}}
.brand{{display:flex;align-items:center;gap:14px}} .logo{{height:58px;width:auto}}
header{{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid #1d2621;padding-bottom:6px}}
h1{{font-family:"DejaVu Serif",Georgia,serif;font-size:24px;margin:0}} .sub{{font-size:12.5px;color:#3e4a43;margin-top:3px}}
.rt{{text-align:right;font-size:12px;color:#3e4a43;line-height:1.5}}
.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:9px 0 7px}} .card{{border:1px solid #d5dbd5;border-radius:8px;padding:7px 12px}}
.ct{{font-size:12.5px}} .cv{{font-family:"DejaVu Serif",Georgia,serif;font-size:24px;font-weight:700;margin:2px 0}}
.cv small{{font-family:"DejaVu Sans";font-size:11.5px;font-weight:400;color:#3e4a43;margin-left:8px}} .cc{{font-size:11px;color:#5e6b63}}
.main{{display:grid;grid-template-columns:1.05fr 1fr;gap:16px;flex:1}} h2{{font-size:13.5px;margin:2px 0 3px}}
.leg{{display:flex;gap:14px;font-size:12px;margin-bottom:2px}} .leg span{{display:flex;align-items:center;gap:5px}} .leg i{{width:11px;height:11px;border-radius:2px;display:inline-block}}
svg{{width:100%;height:auto}} table{{border-collapse:collapse;width:100%;font-size:11.5px;font-variant-numeric:tabular-nums}}
th{{font-size:10.5px;text-align:right;border-bottom:1.5px solid #1d2621;padding:3px 5px;vertical-align:bottom}} td{{white-space:nowrap;text-align:right;padding:3px 5px;border-bottom:1px solid #eef1ee}}
th:nth-child(-n+2),td:nth-child(-n+2){{text-align:left}} tr.t td{{border-top:1px solid #9aa39d}} small{{color:#5e6b63}}
.aviso{{background:#f6f1e4;border-left:3px solid #b07d1a;padding:5px 9px;font-size:11px;line-height:1.4;margin-top:6px}}
footer{{border-top:1px solid #9aa39d;margin-top:5px;padding-top:4px;font-size:9.8px;color:#3e4a43;line-height:1.38}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO_URI}" alt="ARCAFLA – Castro, Paraná"><div><h1>Secagem e Benzafort: CCS pós-parto</h1><div class="sub">Armando P. Carvalho Filho e/ou Flávio A. Carvalho · Castro/PR · Rebanho 70105</div></div></div>
<div class="rt">Comparativo descritivo · controles APCBRH<br>Secagens de mai/25 a dez/25<br>Controles de {ini} a {ult}</div></header>
<div class="cards">{cards}</div>
<div class="main"><div><h2>Cura e nova infecção após o parto, pelos controles APCBRH (%)</h2>
<div class="leg"><span><i style="background:{CB}"></i>Com Benzafort</span><span><i style="background:{CS}"></i>Sem Benzafort</span></div>{g}
<div class="aviso"><b>Tendência a menos nova infecção com Benzafort</b> ({br(b["ni_c1"])}% × {br(s["ni_c1"])}% no 1º e {br(b["ni_c2"])}% × {br(s["ni_c2"])}% no 2º controle), mas a diferença ainda cabe no acaso com esse número de vacas e aparece nas vacas de 2ª+ lactação, não nas de 1ª. Nas mesmas vacas, usando a CCS SECAGEM da planilha,
a nova infecção no 1º controle seria {br(pb["ni_c1"])}% com × {br(ps["ni_c1"])}% sem Benzafort: a diferença fica maior por causa da classificação à secagem.
{MV["Sem Benzafort"]["sadia_plan_inf_apcbrh"]} vacas sem Benzafort estão como sadias na planilha, mas com média ≥ 200 nos controles; {MV["Benzafort"]["inf_plan_sadia_apcbrh"]} com Benzafort estão como infectadas na planilha e com média &lt; 200.</div></div>
<div><h2>Por bisnaga (controles APCBRH)</h2>
<table><thead><tr><th>Bisnaga</th><th>Benzaf.</th><th>Vacas</th><th>Infect. secagem</th><th>Cura 1º ctrl (n)</th><th>Nova infec. 1º (n)</th><th>≥200 1º ctrl</th><th>≥200 2º ctrl</th></tr></thead><tbody>{rows}</tbody></table>
<div class="aviso">Grupos com poucas vacas (n entre parênteses) variam muito por acaso. A escolha da bisnaga e o uso do Benzafort não foram aleatórios e mudaram ao longo dos meses: a tabela descreve as vacas, não mede a eficácia dos produtos. Todas receberam selante (Sellat).</div></div></div>
<footer><b>Critérios:</b> CCS em mil céls/mL, limite 200. À secagem = média dos controles APCBRH nos 60 dias antes da data de secagem; pós-parto = 1º e 2º controle depois do parto; só período seco de 20 a 120 dias. Cura = infectada à secagem com CCS &lt; 200; nova infecção = sadia à secagem com CCS ≥ 200. Ficam fora as secagens sem controle nos 60 dias antes (não há controle de mar/25).
Redução da CCS não comprova cura microbiológica. Decisões com o veterinário responsável.
<b>Conferência da planilha:</b> CCS PARTO 1 igual ao 1º controle APCBRH em {C["p1_igual"]} de {C["n"]} vacas e PARTO 2 igual ao 2º em {C["p2_igual"]} de {C["n2"]}; CCS SECAGEM igual ao último controle antes da secagem em {C["seca_igual_ult"]} de {C["n_seca"]} (mesma faixa ≥/&lt; 200 em {C["seca_mesma_faixa"]}); DATA PARTO tem só {I["datas_parto_distintas"]} datas e bate com a APCBRH em {C["parto_plan_igual"]} de {C["n"]};
{len(I["parto_antes_ou_igual_secagem"])} linhas com parto antes da secagem; brinco 4472 duplicado; {I["sem_registro_na_base"]} vacas sem nenhum registro nos controles; {C.get("seco_fora", 0)} com o parto seguinte fora de 20–120 dias.
Fontes: Benzafort_Arkafla.xlsx (fazenda) e APCBRH – Relatório 2.2 ({len(ctr)} controles, {ini} a {ult}).</footer>
</div></body></html>'''
os.makedirs("relatorios", exist_ok=True)
out = f"relatorios/ARCAFLA_Secagem_Benzafort_{ult.replace('/', '-')}.html"
open(out, "w", encoding="utf-8").write(html)
print(out)
