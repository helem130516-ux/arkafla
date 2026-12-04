"""Correlação de produção e sólidos com ruminação, consumo de MS e ofegação (pedido da usuária em 04/12/2026).

Fontes: produção por lote = média do Leite > 0 das vacas adultas de cada lote (BoviSync, dados/zootecnico/, já com as
correções); consumo de MS real e sobra = OneFeed; ruminação e ofegação = SenseHub (dados/alimentacao.json);
sólidos = análises do tanque (dados/analise_tanque.json).

Três olhares:
  1. Rebanho, dia a dia (lotes 1–7, médias ponderadas pelo nº de vacas com pesagem).
  2. Dentro de cada lote, dia a dia (desvio da média do próprio lote; antes e depois da reorganização de 26/11
     contam como lotes diferentes) – tira o efeito de um lote produzir mais que outro.
  3. Sólidos do tanque × média dos 3 dias até a coleta (poucas análises: só indicativo).
Consumo suspeito fica de fora (lote de lactação com menos de 15 kg MS, e os lotes 4 e 5 em 02–03/12, com cargas e
sobras a revisar no OneFeed).

Grava monitoramento/analises/Correlacoes_ARCAFLA.xlsx e .pdf.
Uso:  python3 scripts/correlacoes.py
"""
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from scipy import stats

SAIDA = "monitoramento/analises/Correlacoes_ARCAFLA"
REORG = "2026-11-26"            # reorganização grande dos lotes
CALOR = ("2026-11-18", "2026-11-20")  # queda de produção por calor (usuária, 21/11)
SUSPEITOS = {(4, "2026-12-02"), (4, "2026-12-03"), (5, "2026-12-02"), (5, "2026-12-03")}
NOMES = {"prod": "Produção (kg/vaca)", "ms": "Consumo de MS (kg/vaca)", "sobra": "Sobra (%)",
         "rum": "Ruminação (min/dia)", "ofeg": "Ofegação (min/dia)", "del": "DEL médio"}
COR = {"prod": "#2a78d6", "ms": "#1baa7a", "rum": "#8a5bd6", "ofeg": "#e0663a"}

alim = json.load(open("dados/alimentacao.json"))
ini = min(d for d, v in alim.items() if any("rum" in x for x in v.values() if isinstance(x, dict)))

# ---------------------------------------------------------------- base por lote e dia
linhas = []
for a in sorted(glob.glob("dados/zootecnico/Zootecnico_*.xlsx")):
    d = os.path.basename(a)[11:21]
    if d < ini:
        continue
    t = pd.read_excel(a)
    t.columns = t.columns.str.strip()
    t = t[(t.StatRepro != "Male") & (t.LACT > 0)]
    lote = t.Lote.replace({20: 2, 30: 3})
    for lt in range(1, 8):
        x = t[(lote == lt) & (t.Leite > 0)]
        v = alim.get(d, {}).get(str(lt), {})
        sobra = None
        if "sobra" in v and "mn" in v and v.get("vacas"):
            forn = v["mn"] * v["vacas"] + v["sobra"]
            sobra = v["sobra"] / forn if forn > 0 else None
        ms = v.get("ms")
        if ms is not None and (ms < 15 or (lt, d) in SUSPEITOS):
            ms, sobra = None, None
        linhas.append({"dia": pd.Timestamp(d), "lote": lt, "n": len(x), "prod": x.Leite.mean(), "del": x.DEL.mean(),
                       "ms": ms, "sobra": sobra, "rum": v.get("rum"), "ofeg": v.get("ofeg")})
lotes = pd.DataFrame(linhas)
lotes["periodo"] = np.where(lotes.dia >= pd.Timestamp(REORG), "depois de 26/11", "até 25/11")


def pond(x, c):
    m = x[c].notna() & (x.n > 0)
    return (x.loc[m, c] * x.loc[m, "n"]).sum() / x.loc[m, "n"].sum() if m.any() else np.nan


reb = lotes.groupby("dia").apply(lambda x: pd.Series({c: pond(x, c) for c in ["prod", "ms", "rum", "ofeg"]}))
reb["prod_amanha"] = reb["prod"].shift(-1)


def corr(a, b):
    m = a.notna() & b.notna()
    if m.sum() < 5:
        return np.nan, np.nan, int(m.sum())
    r, p = stats.pearsonr(a[m], b[m])
    return r, p, int(m.sum())


def forca(r):
    a = abs(r)
    return "forte" if a >= 0.6 else "moderada" if a >= 0.4 else "fraca" if a >= 0.2 else "quase nenhuma"


pares = [("prod", "rum"), ("prod", "ofeg"), ("prod", "ms"), ("rum", "ofeg"), ("ms", "rum"), ("ms", "ofeg")]
tab_reb = []
for a, b in pares:
    r, p, n = corr(reb[a], reb[b])
    tab_reb.append({"Relação": f"{NOMES[a]} × {NOMES[b]}", "r": r, "p": p, "dias": n, "força": forca(r)})
for b in ["rum", "ofeg", "ms"]:
    r, p, n = corr(reb["prod_amanha"], reb[b])
    tab_reb.append({"Relação": f"Produção do dia seguinte × {NOMES[b]}", "r": r, "p": p, "dias": n, "força": forca(r)})
tab_reb = pd.DataFrame(tab_reb)

cols = ["prod", "ms", "sobra", "rum", "ofeg", "del"]
dev = lotes[cols] - lotes.groupby(["lote", "periodo"])[cols].transform("mean")
tab_lote = []
for a, b in pares + [("prod", "sobra"), ("prod", "del")]:
    r, p, n = corr(dev[a], dev[b])
    tab_lote.append({"Relação": f"{NOMES[a]} × {NOMES[b]}", "r": r, "p": p, "lote-dias": n, "força": forca(r)})
tab_lote = pd.DataFrame(tab_lote)

tq = pd.DataFrame(json.load(open("dados/analise_tanque.json")))
tq["data"] = pd.to_datetime(tq.data)
tq = tq.groupby("data")[["gordura", "proteina", "ureia"]].mean()
sol = []
for d, v in tq.iterrows():
    j = reb.loc[d - pd.Timedelta(days=2):d]
    if len(j):
        sol.append({"Coleta": d, "Gordura %": v.gordura, "Proteína %": v.proteina, "Ureia": v.ureia,
                    "Produção": j["prod"].mean(), "Consumo MS": j.ms.mean(), "Ruminação": j.rum.mean(),
                    "Ofegação": j.ofeg.mean()})
sol = pd.DataFrame(sol)
tab_sol = []
for s in ["Gordura %", "Proteína %"]:
    for b in ["Produção", "Consumo MS", "Ruminação", "Ofegação"]:
        r, p, n = corr(sol[s], sol[b]) if len(sol) >= 5 else (np.nan, np.nan, len(sol))
        tab_sol.append({"Relação": f"{s} × {b} (3 dias até a coleta)", "r": r, "p": p, "análises": n,
                        "força": forca(r) if not np.isnan(r) else "–"})
tab_sol = pd.DataFrame(tab_sol)

# ---------------------------------------------------------------- planilha
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
with pd.ExcelWriter(SAIDA + ".xlsx") as w:
    tab_reb.to_excel(w, sheet_name="Correlações rebanho", index=False)
    tab_lote.to_excel(w, sheet_name="Correlações dentro do lote", index=False)
    tab_sol.to_excel(w, sheet_name="Sólidos do tanque", index=False)
    sol.to_excel(w, sheet_name="Sólidos do tanque", index=False, startrow=len(tab_sol) + 3)
    reb.drop(columns="prod_amanha").rename(columns=NOMES).to_excel(w, sheet_name="Rebanho por dia")
    lotes.rename(columns=NOMES).to_excel(w, sheet_name="Lotes por dia", index=False)

# ---------------------------------------------------------------- PDF
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9aa4ad", "axes.labelcolor": "#2e3338", "xtick.color": "#5f6870",
                     "ytick.color": "#5f6870", "axes.titleweight": "bold", "axes.titlesize": 9.5})
A4L = (11.69, 8.27)
calor = (pd.Timestamp(CALOR[0]) - pd.Timedelta(hours=12), pd.Timestamp(CALOR[1]) + pd.Timedelta(hours=12))


def frase(tab, rel):
    x = tab[tab["Relação"] == rel].iloc[0]
    return f"r = {x.r:+.2f} ({x['força']})"


with PdfPages(SAIDA + ".pdf") as pdf:
    # página 1: séries do rebanho
    fig = plt.figure(figsize=A4L)
    fig.text(0.04, 0.95, "Produção × ruminação, consumo de MS e ofegação", fontsize=16, weight="bold",
             color="#2e3338")
    fig.text(0.04, 0.915, f"Fazenda ARCAFLA · rebanho (lotes 1–7, média ponderada pelas vacas) · "
             f"{reb.index.min():%d/%m} a {reb.index.max():%d/%m/%Y} · faixa laranja = dias de calor (18 a 20/11)",
             fontsize=9, color="#5f6870")
    eixos = fig.subplots(4, 1, sharex=True, gridspec_kw={"left": 0.07, "right": 0.97, "top": 0.88, "bottom": 0.07,
                                                         "hspace": 0.35})
    for ax, c in zip(eixos, ["prod", "ms", "rum", "ofeg"]):
        s = reb[c].dropna()
        ax.axvspan(*calor, color="#f6d7c8", alpha=0.6, lw=0)
        ax.plot(s.index, s.values, color=COR[c], lw=2, marker="o", ms=3)
        ax.set_title(NOMES[c], loc="left", color="#2e3338")
        ax.grid(axis="y", color="#e6e9ec", lw=0.6)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=3))
        if len(s):
            ax.annotate(f"{s.iloc[-1]:.1f}" if c in ("prod", "ms") else f"{s.iloc[-1]:.0f}",
                        (s.index[-1], s.iloc[-1]), xytext=(4, 0), textcoords="offset points", va="center",
                        fontsize=8.5, weight="bold", color=COR[c])
    pdf.savefig(fig)
    plt.close(fig)

    # página 2: dispersões + tabelas
    fig = plt.figure(figsize=A4L)
    fig.text(0.04, 0.95, "O que anda junto com a produção", fontsize=16, weight="bold", color="#2e3338")
    fig.text(0.04, 0.915, "Cada ponto é um dia do rebanho · r = correlação de Pearson (−1 a +1; perto de 0 = sem "
             "relação) · p < 0,05 = pouco provável ser acaso", fontsize=9, color="#5f6870")
    gs = fig.add_gridspec(2, 4, left=0.06, right=0.98, top=0.86, bottom=0.08, hspace=0.55, wspace=0.35)
    for k, (a, b) in enumerate([("rum", "prod"), ("ofeg", "prod"), ("ms", "prod"), ("ofeg", "rum")]):
        ax = fig.add_subplot(gs[0, k])
        m = reb[a].notna() & reb[b].notna()
        x, y = reb.loc[m, a], reb.loc[m, b]
        quente = (x.index >= pd.Timestamp(CALOR[0])) & (x.index <= pd.Timestamp(CALOR[1]))
        ax.scatter(x[~quente], y[~quente], s=22, color=COR[b], alpha=0.85, edgecolor="white", lw=0.6)
        ax.scatter(x[quente], y[quente], s=30, color="#e0663a", edgecolor="white", lw=0.6, label="dias de calor")
        if m.sum() >= 5:
            r, p = stats.pearsonr(x, y)
            cf = np.polyfit(x, y, 1)
            xx = np.linspace(x.min(), x.max(), 10)
            ax.plot(xx, np.polyval(cf, xx), color="#5f6870", lw=1, ls="--")
            ax.set_title(f"r = {r:+.2f}  (p = {p:.3f})", fontsize=9, loc="left")
        ax.set_xlabel(NOMES[a])
        ax.set_ylabel(NOMES[b])
        ax.grid(color="#eef0f2", lw=0.6)
        if k == 0:
            ax.legend(fontsize=7, frameon=False, loc="lower right")
    ax = fig.add_subplot(gs[1, :2])
    ax.axis("off")
    ax.set_title("Dentro de cada lote (dia a dia, sem o efeito do lote)", loc="left")
    tb = tab_lote[tab_lote["Relação"].str.startswith("Produção") | tab_lote["Relação"].str.startswith("Ruminação")]
    cel = [[r_["Relação"], f"{r_.r:+.2f}", r_["força"], f"{r_.p:.3f}", r_["lote-dias"]] for _, r_ in tb.iterrows()]
    t = ax.table(cellText=cel, colLabels=["Relação", "r", "força", "p", "lote-dias"], loc="upper left",
                 colWidths=[0.56, 0.09, 0.17, 0.08, 0.1], cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(7.6)
    t.scale(1, 1.35)
    ax = fig.add_subplot(gs[1, 2:])
    ax.axis("off")
    ax.set_title("Sólidos do tanque × 3 dias até a coleta (só indicativo)", loc="left")
    cel = [[r_["Relação"].replace(" (3 dias até a coleta)", ""), "–" if np.isnan(r_.r) else f"{r_.r:+.2f}",
            r_["força"], r_["análises"]] for _, r_ in tab_sol.iterrows()]
    t = ax.table(cellText=cel, colLabels=["Relação", "r", "força", "análises"], loc="upper left",
                 colWidths=[0.56, 0.1, 0.2, 0.14], cellLoc="left")
    t.auto_set_font_size(False)
    t.set_fontsize(7.6)
    t.scale(1, 1.35)
    pdf.savefig(fig)
    plt.close(fig)

print(SAIDA + ".xlsx")
print(SAIDA + ".pdf")
print(tab_reb.round(3).to_string(index=False))
print(tab_lote.round(3).to_string(index=False))
print(tab_sol.round(3).to_string(index=False))
