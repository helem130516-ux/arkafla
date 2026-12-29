"""Lista de vacas para a aplicação de somatotropina (Lactotropin lotes 1, 2, 3, 4, 7; Boostin lotes 5, 6).

Critério do protocolo: vacas em lactação (StatRepro sem "Dry") com DEL > 65 e prenhez ≤ 210 dias NO DIA DA APLICAÇÃO.
Usa o relatório zootécnico mais recente (ou o indicado) e soma os dias entre o relatório e a aplicação ao DEL e à
prenhez (DDP). Grava monitoramento/analises/Lista_Somatotropina_AAAA-MM-DD.xlsx e .pdf.

Uso:
    python3 scripts/lista_somatotropina.py [AAAA-MM-DD da aplicação] [AAAA-MM-DD do relatório ou caminho do .xlsx]
(o nome do arquivo precisa ser Zootecnico_AAAA-MM-DD.xlsx, de onde sai a data do relatório)
"""
import glob
import os
import sys

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether

PRODUTO = {1: "Lactotropin", 2: "Lactotropin", 3: "Lactotropin", 4: "Lactotropin", 7: "Lactotropin",
           5: "Boostin", 6: "Boostin"}
DEL_MIN, DDP_MAX = 65, 210

args = [a for a in sys.argv[1:]]
aplic = pd.Timestamp(args[0]) if args else pd.Timestamp.today().normalize()
arqs = sorted(glob.glob("dados/zootecnico/Zootecnico_*.xlsx"))
arq = (args[1] if args[1].endswith(".xlsx") else f"dados/zootecnico/Zootecnico_{args[1]}.xlsx") if len(args) > 1 else arqs[-1]
rel = pd.Timestamp(os.path.basename(arq)[11:21])
desloc = (aplic - rel).days

t = pd.read_excel(arq)
t.columns = t.columns.str.strip()
t = t[(t.StatRepro != "Male") & (pd.to_numeric(t.LACT, errors="coerce") > 0)].copy()
t["Lote"] = pd.to_numeric(t.Lote, errors="coerce").replace({20: 2, 30: 3})
t = t[t.Lote.isin(PRODUTO) & ~t.StatRepro.astype(str).str.startswith("Dry")].copy()
t["DEL aplic"] = pd.to_numeric(t.DEL, errors="coerce") + desloc
ddp = pd.to_numeric(t.DDP, errors="coerce")
t["Prenhez aplic"] = (ddp + desloc).where(ddp > 0)
t["Produto"] = t.Lote.map(PRODUTO)
acima = t[t["DEL aplic"] > DEL_MIN]
fora = acima[acima["Prenhez aplic"].fillna(0) > DDP_MAX]
lista = acima[acima["Prenhez aplic"].fillna(0) <= DDP_MAX]
cols = ["Brinco", "Lote", "Produto", "DEL aplic", "Prenhez aplic", "StatRepro", "Leite"]
lista = lista[cols].sort_values(["Produto", "Lote", "Brinco"], ascending=[False, True, True])
fora = fora[cols].sort_values(["Lote", "Brinco"])
jovens = t[t["DEL aplic"] <= DEL_MIN]

saida = f"monitoramento/analises/Lista_Somatotropina_{aplic.date()}"
resumo = (lista.groupby(["Produto", "Lote"]).size().rename("Vacas").reset_index()
          .sort_values(["Produto", "Lote"], ascending=[False, True]))
with pd.ExcelWriter(saida + ".xlsx") as w:
    pd.DataFrame({"Item": ["Aplicação", "Relatório usado", "Dias somados ao DEL e à prenhez", "Lactotropin (lotes 1, 2, 3, 4, 7)",
                           "Boostin (lotes 5, 6)", "Fora: prenhez > 210 d", "Fora: DEL ≤ 65", "Critério"],
                  "Valor": [aplic.strftime("%d/%m/%Y"), rel.strftime("%d/%m/%Y"), desloc,
                            int((lista.Produto == "Lactotropin").sum()), int((lista.Produto == "Boostin").sum()),
                            len(fora), len(jovens), "lactação, DEL > 65 e prenhez ≤ 210 d no dia da aplicação"]}
                 ).to_excel(w, sheet_name="Resumo", index=False)
    resumo.to_excel(w, sheet_name="Por lote", index=False)
    for prod in ("Lactotropin", "Boostin"):
        lista[lista.Produto == prod].to_excel(w, sheet_name=prod, index=False)
    fora.to_excel(w, sheet_name="Fora (prenhez > 210 d)", index=False)

# PDF para o curral: brincos por lote, em grade
st = getSampleStyleSheet()
doc = SimpleDocTemplate(saida + ".pdf", pagesize=A4, leftMargin=1.4 * cm, rightMargin=1.4 * cm,
                        topMargin=1.2 * cm, bottomMargin=1.2 * cm, title=f"Somatotropina {aplic:%d/%m/%Y}")
COR = {"Lactotropin": colors.HexColor("#2A6FDB"), "Boostin": colors.HexColor("#E07B00")}
el = [Paragraph(f"<b>ARCAFLA · Somatotropina – aplicação de {aplic:%d/%m/%Y}</b>", st["Title"]),
      Paragraph(f"Relatório BoviSync de {rel:%d/%m/%Y}; DEL e prenhez contados até {aplic:%d/%m/%Y}. "
                f"Critério: vacas em lactação com DEL &gt; 65 e prenhez ≤ 210 dias. "
                f"<b>Lactotropin {int((lista.Produto == 'Lactotropin').sum())}</b> (lotes 1, 2, 3, 4, 7) · "
                f"<b>Boostin {int((lista.Produto == 'Boostin').sum())}</b> (lotes 5, 6) · "
                f"fora por prenhez &gt; 210 d: {len(fora)}.", st["Normal"]), Spacer(1, 8)]
NC = 12
for prod in ("Lactotropin", "Boostin"):
    for lote, g in lista[lista.Produto == prod].groupby("Lote"):
        br = [str(int(b)) for b in g.Brinco]
        linhas = [br[i:i + NC] + [""] * (NC - len(br[i:i + NC])) for i in range(0, len(br), NC)]
        tab = Table(linhas, colWidths=[(A4[0] - 2.8 * cm) / NC] * NC)
        tab.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                 ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C8CCD2")),
                                 ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        cab = Paragraph(f"<font color='{COR[prod].hexval().replace('0x', '#')}'><b>{prod}</b></font> · "
                        f"<b>Lote {int(lote)}</b> – {len(br)} vacas", st["Heading4"])
        el.append(KeepTogether([cab, tab, Spacer(1, 6)]))
if len(fora):
    br = [f"{int(b)} (L{int(l)})" for b, l in zip(fora.Brinco, fora.Lote)]
    linhas = [br[i:i + 8] + [""] * (8 - len(br[i:i + 8])) for i in range(0, len(br), 8)]
    tab = Table(linhas, colWidths=[(A4[0] - 2.8 * cm) / 8] * 8)
    tab.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 8), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                             ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#6B7280")),
                             ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E1E4E8"))]))
    el.append(KeepTogether([Paragraph(f"<b>Não aplicar – prenhez &gt; 210 dias</b> ({len(fora)} vacas)", st["Heading4"]),
                            tab]))
doc.build(el)
print(saida + ".xlsx")
print(saida + ".pdf")
print(f"Aplicação {aplic:%d/%m/%Y} (relatório {rel:%d/%m/%Y}, +{desloc} d): Lactotropin "
      f"{int((lista.Produto == 'Lactotropin').sum())}, Boostin {int((lista.Produto == 'Boostin').sum())}, "
      f"fora prenhez > 210: {len(fora)}, DEL ≤ 65: {len(jovens)}")
print(resumo.to_string(index=False))
