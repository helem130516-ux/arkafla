"""Folha "Secagem com e sem Benzafort" (A4 paisagem, layout dos modelos ARCAFLA).
Uso: python3 scripts/gera_pdf_benzafort_modelo.py -> relatorios/ARCAFLA_Secagem_Benzafort_dd-mm-aaaa.html
Depois: node scripts/html_para_pdf.js <html> <pdf>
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
ult = date.fromisoformat(json.load(open("saida/controles.json"))[-1]["data"]).strftime("%d/%m/%Y")
LOGO_URI = 'data:image/svg+xml;base64,' + base64.b64encode(open('assets/logo_arcafla.svg', 'rb').read()).decode()
CB, CS = "#1B3A6B", "#9AA39D"   # Benzafort / sem Benzafort
br = lambda v, k=0: ("–" if v is None else f"{v:.{k}f}".replace(".", ","))  # noqa: E731
FP, FA = E["fonte_planilha"]["grupos"], E["fonte_apcbrh"]["grupos"]
I, C = E["inconsistencias"], E["conferencia_base"]
bP, sP, bA, sA = FP["Benzafort"], FP["Sem Benzafort"], FA["Benzafort"], FA["Sem Benzafort"]


def card(t, v, sub, foot):
    return f'<div class="card"><div class="ct">{t}</div><div class="cv">{v}<small>{sub}</small></div><div class="cc">{foot}</div></div>'


cards = (card("Secagens na planilha", f'{bP["n"]} / {sP["n"]}', "com / sem",
              f'{I["linhas"]} linhas · todas com selante') +
         card("Infectadas à secagem (≥ 200)", f'{br(bP["infectadas_seca"])}% / {br(sP["infectadas_seca"])}%', "com / sem",
              "uso do Benzafort concentrado nas infectadas") +
         card("Cura no 1º controle (infectadas)", f'{br(bP["cura_c1"])}%', f'n={bP["n_inf"]} com Benzafort',
              f'sem Benzafort: n={sP["n_inf"]} — sem grupo para comparar') +
         card("Conferência com a APCBRH", f'{C["p1_igual"]} de {C["n"]}', "iguais",
              f'CCS PARTO 1 iguais ao 1º controle · PARTO 2: {C["p2_igual"]} de {C["n2"]} '))

# gráfico: vacas SADIAS à secagem — nova infecção e % ≥200 no 1º e 2º controle, por fonte
ind = [("Nova infecção 1º ctrl", "ni_c1"), ("Nova infecção 2º ctrl", "ni_c2")]
blocos = [("Planilha da fazenda", bP, sP, "n_san"), ("Controles APCBRH", bA, sA, "n_san")]
W, H, ml, mt, mb = 700, 330, 40, 16, 64
iw, ih = W - ml - 10, H - mt - mb
grp = [(f, lab, k, b, s) for f, b, s, _ in blocos for lab, k in ind]
gw = iw / len(grp)
top = 40
g = f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial">'
for t in range(0, top + 1, 10):
    y = mt + ih - ih * t / top
    g += f'<line x1="{ml}" x2="{W-10}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e3e7e3"/><text x="{ml-6}" y="{y+4:.1f}" text-anchor="end" font-size="11" fill="#5e6b63">{t}%</text>'
for i, (f, lab, k, b, s) in enumerate(grp):
    x0 = ml + gw * i
    for j, (gr, cor) in enumerate(((b, CB), (s, CS))):
        v = gr[k] or 0
        nk = "n_san" if k.endswith("1") else "n_san2"
        w = gw * .32; x = x0 + gw * .16 + j * (w + 4)
        h = ih * min(v, top) / top; y = mt + ih - h
        g += f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{cor}"/>'
        g += f'<text x="{x+w/2:.1f}" y="{y-4:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="#1d2621">{br(gr[k])}</text>'
        g += f'<text x="{x+w/2:.1f}" y="{mt+ih+14:.1f}" text-anchor="middle" font-size="9.5" fill="#5e6b63">n={gr[nk]}</text>'
    g += f'<text x="{x0+gw/2:.1f}" y="{mt+ih+30:.1f}" text-anchor="middle" font-size="11.5" fill="#1d2621">{lab}</text>'
for bi, (f, *_r) in enumerate(blocos):
    xc = ml + gw * (2 * bi + 1)
    g += f'<text x="{xc:.1f}" y="{mt+ih+50:.1f}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1d2621">{f}</text>'
g += f'<line x1="{ml+gw*2:.1f}" x2="{ml+gw*2:.1f}" y1="{mt}" y2="{mt+ih+56}" stroke="#9aa39d" stroke-dasharray="3 3"/></svg>'

# tabela por bisnaga (fonte planilha)
TB = E["fonte_planilha"]["bisnaga"]
nomes = sorted({k.split(" + ")[0] for k in TB})
rows = ""
for nm in nomes:
    for lab in ("Benzafort", "sem Benzafort"):
        v = TB[f"{nm} + {lab}"]
        rows += (f'<tr{" class=t" if lab == "Benzafort" else ""}><td>{nm.title() if lab == "Benzafort" else ""}</td><td>{"com" if lab == "Benzafort" else "sem"}</td>'
                 f'<td>{v["n"]}</td><td>{br(v["infectadas_seca"])}%</td><td>{br(v["cura_c1"])}% <small>({v["n_inf"]})</small></td>'
                 f'<td>{br(v["ni_c1"])}% <small>({v["n_san"]})</small></td><td>{br(v["el_c1"])}%</td><td>{br(v["el_c2"])}%</td></tr>')

pa = I["parto_antes_ou_igual_secagem"]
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
.main{{display:grid;grid-template-columns:1.1fr 1fr;gap:16px;flex:1}} h2{{font-size:13.5px;margin:2px 0 3px}}
.leg{{display:flex;gap:14px;font-size:12px;margin-bottom:2px}} .leg span{{display:flex;align-items:center;gap:5px}} .leg i{{width:11px;height:11px;border-radius:2px;display:inline-block}}
svg{{width:100%;height:auto}} table{{border-collapse:collapse;width:100%;font-size:11.5px;font-variant-numeric:tabular-nums}}
th{{font-size:10.5px;text-align:right;border-bottom:1.5px solid #1d2621;padding:3px 5px;vertical-align:bottom}} td{{white-space:nowrap;text-align:right;padding:3px 5px;border-bottom:1px solid #eef1ee}}
th:nth-child(-n+2),td:nth-child(-n+2){{text-align:left}} tr.t td{{border-top:1px solid #9aa39d}} small{{color:#5e6b63}}
.aviso{{background:#f6f1e4;border-left:3px solid #b07d1a;padding:5px 9px;font-size:11px;line-height:1.4;margin-top:6px}}
footer{{border-top:1px solid #9aa39d;margin-top:5px;padding-top:4px;font-size:9.8px;color:#3e4a43;line-height:1.38}}
</style></head><body><div class="sheet">
<header><div class="brand"><img class="logo" src="{LOGO_URI}" alt="ARCAFLA – Castro, Paraná"><div><h1>Secagem e Benzafort: CCS pós-parto</h1><div class="sub">Armando P. Carvalho Filho e/ou Flávio A. Carvalho · Castro/PR · Rebanho 70105</div></div></div>
<div class="rt">Comparativo descritivo<br>Secagens de mai/25 a dez/25<br>Último controle na base: <b>{ult}</b></div></header>
<div class="cards">{cards}</div>
<div class="main"><div><h2>Vacas sadias à secagem (&lt; 200 mil): % com CCS ≥ 200 mil após o parto</h2>
<div class="leg"><span><i style="background:{CB}"></i>Com Benzafort</span><span><i style="background:{CS}"></i>Sem Benzafort</span></div>{g}
<div class="aviso"><b>As duas fontes não concordam.</b> Pela planilha, a nova infecção no 1º controle é menor com Benzafort ({br(bP["ni_c1"])}% × {br(sP["ni_c1"])}%);
pelos controles APCBRH (só vacas com parto a partir de jan/26) é maior ({br(bA["ni_c1"])}% × {br(sA["ni_c1"])}%). Enquanto a origem de “CCS PARTO 1/2” não for esclarecida, não dá para tirar conclusão sobre o efeito.</div></div>
<div><h2>Por bisnaga (valores da planilha da fazenda)</h2>
<table><thead><tr><th>Bisnaga</th><th>Benzaf.</th><th>Vacas</th><th>Infect. secagem</th><th>Cura 1º ctrl (n)</th><th>Nova infec. 1º (n)</th><th>≥200 1º ctrl</th><th>≥200 2º ctrl</th></tr></thead><tbody>{rows}</tbody></table>
<div class="aviso">Infectadas à secagem: com Benzafort {bP["n_inf"]}, sem Benzafort {sP["n_inf"]}. A cura só pode ser descrita no grupo com Benzafort; não há grupo sem Benzafort de tamanho suficiente para comparar.
Todas as vacas receberam selante (Sellat).</div></div></div>
<footer><b>Leitura:</b> estudo observacional. O uso do Benzafort e a escolha da bisnaga não foram aleatórios (Benzafort em {br(bP["infectadas_seca"])}% de vacas infectadas × {br(sP["infectadas_seca"])}% no grupo sem), e os produtos variam com o mês da secagem: as diferenças não medem a eficácia dos produtos. Redução da CCS não comprova cura microbiológica. Decisões com o veterinário responsável.
<b>Dados:</b> CCS em mil céls/mL, limite 200. Cura = infectada à secagem com CCS &lt; 200 no controle; nova infecção = sadia à secagem com CCS ≥ 200. CCS à secagem = coluna CCS SECAGEM da planilha (2025, sem controle na nossa base para conferir).
<b>Inconsistências na planilha:</b> DATA PARTO só tem {I["datas_parto_distintas"]} datas diferentes ({I["parto_mais_frequente"][0][1]} linhas com 27/02/2026, {I["parto_mais_frequente"][1][1]} com 17/01/2026) e bate com o parto da APCBRH em {C["parto_plan_igual"]} de {C["n"]} vacas; {len(pa)} linhas com parto antes da secagem; brinco 4472 aparece 2 vezes; {I["sem_registro_na_base"]} linhas sem a vaca nos nossos controles.
Fonte APCBRH: vacas com parto real (Relatório 2.2) depois da secagem e 1º controle pós-parto até 45 dias ({C["n"]} vacas); “CCS PARTO 2” da planilha é igual ao nosso 1º controle em {C["p2_igual_c1_base"]} vacas — possível deslocamento de controles.
Fontes: Benzafort_Arkafla.xlsx (fazenda) e APCBRH – Relatório 2.2 (02/02/2026 a {ult}).</footer>
</div></body></html>'''
os.makedirs("relatorios", exist_ok=True)
out = f"relatorios/ARCAFLA_Secagem_Benzafort_{ult.replace('/', '-')}.html"
open(out, "w", encoding="utf-8").write(html)
print(out)
