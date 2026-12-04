"""Histórico de consumo de MS, sobra e ruminação por lote, separado do relatório (pedido da usuária em 04/12/2026:
"somente guardar o histórico em outra pasta").

Lê dados/alimentacao.json (scripts/baixa_alimentacao.py) e grava
monitoramento/historico/Consumo_Sobra_Ruminacao_ARCAFLA.xlsx com uma aba por indicador (dias nas linhas, lotes nas
colunas) e a aba "Tudo" (uma linha por dia e lote).
  Consumo de MS = kg de MS por vaca/dia, real (fornecido − sobra), como o OneFeed calcula;
  Sobra (%)     = sobra ÷ fornecido, em matéria natural;
  Ruminação     = minutos/dia, média do grupo no SenseHub;
  Ofegação      = minutos/dia de ofegação (estresse térmico), média do grupo no SenseHub;
  Taxa de saúde = indicador do painel do SenseHub (só o valor do dia; histórico a partir de 04/12/2026).
Médias dos lotes 1–7 ponderadas pelo número de vacas (contagem do OneFeed, igual à do BoviSync nos lotes vinculados).

Uso:
    python3 scripts/historico_alimentacao.py
"""
import json
import os

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ARQ = "dados/alimentacao.json"
SAIDA = "monitoramento/historico/Consumo_Sobra_Ruminacao_ARCAFLA.xlsx"
LOTES = ["1", "2", "3", "4", "5", "6", "7", "10", "14", "15"]

alim = json.load(open(ARQ))
linhas = []
saude = []
for dia, lotes in alim.items():
    if lotes.get("fazenda", {}).get("saude") is not None:
        saude.append({"Data": pd.Timestamp(dia), "Taxa de saúde (SenseHub)": lotes["fazenda"]["saude"]})
    for lt, v in lotes.items():
        if lt == "fazenda":
            continue
        vacas = v.get("vacas")
        sobra_pct = None
        if "sobra" in v and "mn" in v and vacas:
            forn = v["mn"] * vacas + v["sobra"]
            sobra_pct = v["sobra"] / forn if forn > 0 else None
        linhas.append({"Data": pd.Timestamp(dia), "Lote": int(lt), "Vacas (OneFeed)": vacas,
                       "Consumo de MS (kg/vaca)": v.get("ms"), "Consumo MN (kg/vaca)": v.get("mn"),
                       "Sobra (kg MN)": v.get("sobra"), "Sobra (%)": sobra_pct, "Ruminação (min/dia)": v.get("rum"),
                       "Ofegação (min/dia)": v.get("ofeg")})
df = pd.DataFrame(linhas).sort_values(["Data", "Lote"])


def media_1a7(g, col):
    g = g[(g.Lote <= 7) & g[col].notna() & g["Vacas (OneFeed)"].notna()]
    if col == "Sobra (%)":
        w = g["Consumo MN (kg/vaca)"] * g["Vacas (OneFeed)"] + g["Sobra (kg MN)"]
    else:
        w = g["Vacas (OneFeed)"]
    return (g[col] * w).sum() / w.sum() if w.sum() else None


os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
abas = {"Consumo de MS": "Consumo de MS (kg/vaca)", "Sobra": "Sobra (%)", "Ruminação": "Ruminação (min/dia)",
        "Ofegação": "Ofegação (min/dia)"}
with pd.ExcelWriter(SAIDA) as w:
    for aba, col in abas.items():
        t = df.pivot_table(index="Data", columns="Lote", values=col, aggfunc="first")
        t = t[[int(x) for x in LOTES if int(x) in t.columns]]
        t.columns = [f"Lote {c}" for c in t.columns]
        t["Média lotes 1–7"] = [media_1a7(df[df.Data == d], col) for d in t.index]
        t.reset_index().to_excel(w, sheet_name=aba, index=False, startrow=2)
    if saude:
        pd.DataFrame(saude).to_excel(w, sheet_name="Taxa de saúde", index=False, startrow=2)
    df.to_excel(w, sheet_name="Tudo", index=False, startrow=2)

wb = load_workbook(SAIDA)
fino = Side(style="thin", color="D0D4D8")
titulos = {"Consumo de MS": "Consumo de MS real por vaca (kg/dia) – OneFeed (fornecido − sobra)",
           "Sobra": "Sobra (% do fornecido, matéria natural) – OneFeed",
           "Ruminação": "Ruminação média do lote (min/dia) – SenseHub",
           "Ofegação": "Ofegação média do lote (min/dia, estresse térmico) – SenseHub",
           "Taxa de saúde": "Taxa de saúde do rebanho – SenseHub (valor do dia, guardado a cada coleta)",
           "Tudo": "Todos os dados por dia e lote"}
for ws in wb.worksheets:
    ws["A1"] = f"ARCAFLA – {titulos[ws.title]} · {df.Data.min():%d/%m/%Y} a {df.Data.max():%d/%m/%Y}"
    ws["A1"].font = Font(bold=True, size=12, color="2E3338")
    for c in ws[3]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="2E3338")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[3].height = 30
    for row in ws.iter_rows(min_row=4):
        for c in row:
            cab = str(ws.cell(3, c.column).value or "")
            c.border = Border(bottom=fino)
            c.alignment = Alignment(horizontal="center")
            if cab == "Data":
                c.number_format = "DD/MM/YYYY"
            elif ws.title in ("Sobra", "Taxa de saúde") or cab == "Sobra (%)":
                c.number_format = "0.0%"
            elif ws.title in ("Ruminação", "Ofegação") or "min" in cab or "Vacas" in cab or "kg MN" in cab:
                c.number_format = "0"
            else:
                c.number_format = "0.0"
            if cab.startswith("Média"):
                c.font = Font(bold=True)
                c.fill = PatternFill("solid", fgColor="E8F3EC")
    for col in ws.columns:
        ws.column_dimensions[col[2].column_letter].width = 13
    ws.freeze_panes = "B4"
wb.save(SAIDA)
print(f"{SAIDA}: {df.Data.nunique()} dias ({df.Data.min():%d/%m} a {df.Data.max():%d/%m})")
