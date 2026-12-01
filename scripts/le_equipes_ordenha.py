"""Lê dados/equipes/INDICADORES_ordenha_2026.xlsx (uma aba por mês; uma linha por ordenha:
turno, data, equipe, % vacas bimodal, vacas por hora, volume de leite) e grava dados/equipes_ordenha.json.
Correções: % bimodal em fração (jan–jun) passa a %; mês = mês da aba (há datas com ano/mês digitados errado);
linhas sem equipe ou sem valor não entram na média daquele indicador (contadas em 'problemas')."""
import datetime as dt
import json
import statistics as st
from collections import defaultdict

import openpyxl

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]
wb = openpyxl.load_workbook("dados/equipes/INDICADORES_ordenha_2026.xlsx", data_only=True)
linhas, prob = [], []
for ws in wb:
    nome = ws.title.strip().lower()
    if nome not in MESES:
        continue
    mes = f"2026-{MESES.index(nome) + 1:02d}"
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if not any(v not in (None, "") for v in r[:6]):
            continue
        turno = str(r[0] or "").strip().upper().replace("MANHA", "MANHÃ")
        data, eq, bi, vh, vol = r[1], r[2], r[3], r[4], r[5]
        if isinstance(data, dt.datetime):
            if data.strftime("%Y-%m") != mes:
                prob.append(f"{ws.title} linha {i}: data {data.date()} fora do mês da aba (usado {mes})")
            data = data.date().isoformat()
        else:
            prob.append(f"{ws.title} linha {i}: data em texto '{data}'")
            data = None
        if isinstance(bi, (int, float)) and bi < 1:
            bi = bi * 100  # jan–jun em fração
        if eq in (None, ""):
            prob.append(f"{ws.title} linha {i}: sem equipe")
        if bi is None:
            prob.append(f"{ws.title} linha {i}: sem % bimodal")
        if vh is None:
            prob.append(f"{ws.title} linha {i}: sem vacas/hora")
        linhas.append(dict(mes=mes, data=data, turno=turno, equipe=int(eq) if eq not in (None, "") else None,
                           bimodal=bi, vacas_hora=vh, volume=vol))

res = defaultdict(dict)
for mes in sorted({x["mes"] for x in linhas}):
    for eq in (1, 2, 3, None):
        xs = [x for x in linhas if x["mes"] == mes and (eq is None or x["equipe"] == eq)]
        b = [x["bimodal"] for x in xs if x["bimodal"] is not None and x["equipe"] is not None]
        v = [x["vacas_hora"] for x in xs if x["vacas_hora"] is not None and x["equipe"] is not None]
        res[mes]["rebanho" if eq is None else f"equipe{eq}"] = dict(
            ordenhas=len(xs), n_bimodal=len(b), n_vh=len(v),
            bimodal=round(st.mean(b), 2) if b else None, vacas_hora=round(st.mean(v), 1) if v else None,
            bimodal_max=max(b) if b else None)
json.dump(dict(meses=res, problemas=prob, linhas=linhas), open("dados/equipes_ordenha.json", "w"), ensure_ascii=False, indent=1)
for mes, d in res.items():
    print(mes, {k: (v["bimodal"], v["vacas_hora"], v["ordenhas"]) for k, v in d.items()})
print(len(prob), "problemas")
for p in prob:
    print(" ", p)
