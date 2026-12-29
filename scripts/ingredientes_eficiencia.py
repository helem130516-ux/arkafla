"""Consumo de ingredientes (variação diária), correlação com produção e vacas em lactação, e índice de eficiência
(pedido da usuária em 29/12/2026: "consumo de ingredientes variação diária nos últimos 30 dias", "correlação de
produção, consumo de ingredientes e vacas em lactação", "para criar um índice de eficiência").

Fontes:
  - OneFeed, relatório "Uso de Ingredientes" dia a dia (kg de matéria natural e custo de cada ingrediente, todos os
    lotes) e painel de relatórios (por grupo de lotes: MS/cab, MN total e custo/cab). Baixados (só leitura) por
    scripts/baixa_uso_ingredientes.py em onemilc/ (fora do git) e guardados aqui em dados/uso_ingredientes.json e
    dados/painel_onefeed.json.
  - BoviSync (dados/zootecnico/): vacas em lactação e produção 24 h com a mesma regra do relatório diário
    (adultas nos lotes 1–7 e 10, sem StatRepro Dry; lote 20/30 = 2/3; produção = média do Leite > 0).
  - Tanque (dados/analise_tanque.json): gordura e proteína para o leite ECM.
  - Coletas (dados/leite_vendido.json): leite comercializado (kg = L × 1,032).

Índice de eficiência (IE): eficiência alimentar das vacas em lactação = leite ECM (kg/vaca) ÷ MS consumida
(kg/vaca nos lotes 1–7, OneFeed com sobras, como no relatório diário), em % da média do período (100 = média; 105 = 5 % mais leite por kg de MS).
Também: custo de alimentação por kg de leite (custo/cab do grupo Lactação ÷ produção 24 h por vaca).

Uso:  python3 scripts/ingredientes_eficiencia.py [dias=30]
"""
import glob
import json
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from scipy import stats

DIAS = int(next((a for a in sys.argv[1:] if a.isdigit()), 30))
ARQ_USO, ARQ_PAINEL = "dados/uso_ingredientes.json", "dados/painel_onefeed.json"
SAIDA = "monitoramento/analises/Ingredientes_Eficiencia_ARCAFLA"
GRUPOS = {"b29ef096-8a89-444e-b422-220f3de7e1ff": "Lactação", "0dd6427e-2a3b-45a7-8a80-884b4bf2f825": "Secas",
          "5bb0ecd1-a9fc-430a-9dc2-fed5be6730e6": "Gado jovem"}
KG_L = 1.032

# ------------------------------------------------------------------ 1. dados brutos do OneFeed → dados/*.json
uso = json.load(open(ARQ_USO)) if os.path.exists(ARQ_USO) else {}
painel = json.load(open(ARQ_PAINEL)) if os.path.exists(ARQ_PAINEL) else {}
LINHA = re.compile(r"(?m)^([^\t\n]+)\t[\d.,]+ ton\t([\d,]+) kg")
for f in sorted(glob.glob("onemilc/uso_ingred_????-??-??.txt")):
    d = os.path.basename(f)[11:21]
    t = open(f).read()
    i = t.find("Desagregação do Uso (MN)")
    if i < 0:
        continue
    seg = t[i:]
    dia = {}
    for m in LINHA.finditer(seg):
        nome = m.group(1).strip()
        if nome == "Total":
            continue
        c = re.search(r"\$([\d,]+)", seg[m.end():])
        dia[nome] = {"kg": float(m.group(2).replace(",", "")), "custo": float(c.group(1).replace(",", "")) if c else None}
    if dia:
        uso[d] = dia
for f in sorted(glob.glob("onemilc/painel_????-??-??.json")):
    d = os.path.basename(f)[7:17]
    j = json.load(open(f))
    painel[d] = {GRUPOS.get(g, g): {"ms_cab": j["feedIntake"].get(g), "mn_total": j["ingredientUsage"].get(g),
                                    "custo_cab": j["costs"].get(g)} for g in j.get("feedIntake", {})}
json.dump(dict(sorted(uso.items())), open(ARQ_USO, "w"), ensure_ascii=False, indent=1)
json.dump(dict(sorted(painel.items())), open(ARQ_PAINEL, "w"), ensure_ascii=False, indent=1)

dias_ok = sorted(set(uso) & set(painel))[-DIAS:]
if not dias_ok:
    sys.exit("sem dias com uso de ingredientes e painel do OneFeed")
datas = pd.to_datetime(dias_ok)

# ------------------------------------------------------------------ 2. produção e vacas em lactação (BoviSync)
def bovisync(d):
    a = f"dados/zootecnico/Zootecnico_{d.date()}.xlsx"
    if not os.path.exists(a):
        return None
    t = pd.read_excel(a)
    t.columns = t.columns.str.strip()
    lt = pd.to_numeric(t.Lote, errors="coerce").replace({20: 2, 30: 3})
    lac = ((pd.to_numeric(t.LACT, errors="coerce") > 0) & ~t.StatRepro.astype(str).str.startswith("Dry")
           & (lt.between(1, 6) | (lt == 10) | ((lt == 7) & (d >= pd.Timestamp("2026-11-03")))))
    leite = pd.to_numeric(t.Leite, errors="coerce")
    com = lac & (leite > 0)
    return {"Vacas em lactação": int(lac.sum()), "Produção 24 h (kg/vaca)": leite[com].mean(),
            "Leite total BoviSync (kg)": leite[com].sum()}


tq = pd.DataFrame(json.load(open("dados/analise_tanque.json")))
tq["data"] = pd.to_datetime(tq.data)
tq_g = tq.groupby("grupo").agg(data=("data", "min"), gordura=("gordura", "mean"), proteina=("proteina", "mean")).sort_values("data")


def solidos(d):
    x = tq_g[tq_g.data <= d]
    return (x.gordura.iloc[-1], x.proteina.iloc[-1]) if len(x) else (np.nan, np.nan)


vend = json.load(open("dados/leite_vendido.json"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alim_util import lote as alim_ajustado  # noqa: E402
ALIM = json.load(open("dados/alimentacao.json"))


def ms_lactacao(d):
    """MS consumida por vaca nos lotes 1–7 (OneFeed com sobras, lote 7 junto com o 10), média ponderada pelas vacas,
    como no relatório diário."""
    v = ALIM.get(str(d.date()))
    if not v:
        return np.nan
    xs = [(a["ms"], a.get("vacas") or 0) for a in (alim_ajustado(v, lt) for lt in range(1, 8)) if a.get("ms") and a.get("vacas")]
    peso = sum(w for _, w in xs)
    return sum(x * w for x, w in xs) / peso if peso else np.nan
lin = []
for d in datas:
    b = bovisync(d) or {}
    g, p = solidos(d)
    pl = painel[str(d.date())].get("Lactação", {})
    lin.append({"Data": d, **b, "Gordura tanque %": g, "Proteína tanque %": p,
                "Leite comercializado (kg)": vend[str(d.date())] * KG_L if str(d.date()) in vend else np.nan,
                "MS lactação (kg/vaca)": ms_lactacao(d), "MS grupo Lactação no painel OneFeed (kg/cab)": pl.get("ms_cab"),
                "MN lactação (kg/dia)": pl.get("mn_total"),
                "Custo alimentação lactação (/vaca)": pl.get("custo_cab"),
                "MN total fazenda (kg/dia)": sum(v["kg"] for v in uso[str(d.date())].values())})
df = pd.DataFrame(lin).set_index("Data")
df["ECM (kg/vaca)"] = df["Produção 24 h (kg/vaca)"] * (0.327 + 0.1295 * df["Gordura tanque %"] + 0.0765 * df["Proteína tanque %"])
df["Eficiência alimentar (kg leite/kg MS)"] = df["Produção 24 h (kg/vaca)"] / df["MS lactação (kg/vaca)"]
df["Eficiência ECM (kg ECM/kg MS)"] = df["ECM (kg/vaca)"] / df["MS lactação (kg/vaca)"]
df["Custo alimentar por kg de leite"] = df["Custo alimentação lactação (/vaca)"] / df["Produção 24 h (kg/vaca)"]
# consumo suspeito (carga sem baixa ou sobra errada no OneFeed): MS mais de 15 % abaixo da mediana do período
df["Consumo suspeito"] = df["MS lactação (kg/vaca)"] < 0.85 * df["MS lactação (kg/vaca)"].median()
base_ef = df.loc[~df["Consumo suspeito"], "Eficiência ECM (kg ECM/kg MS)"].mean()
df["Índice de eficiência (100 = média)"] = 100 * df["Eficiência ECM (kg ECM/kg MS)"] / base_ef
ok = ~df["Consumo suspeito"]

# ------------------------------------------------------------------ 3. ingredientes: dia × ingrediente
ing = pd.DataFrame({pd.Timestamp(d): {k: v["kg"] for k, v in uso[d].items()} for d in dias_ok}).T.sort_index().fillna(0)
ing = ing[ing.sum().sort_values(ascending=False).index]
ing.index.name = "Data"
media = ing.mean()
var_ant = ing.pct_change().replace([np.inf, -np.inf], np.nan) * 100
var_med = (ing / media - 1) * 100
cv = (ing.std() / media * 100).round(1)
resumo_ing = pd.DataFrame({"Média (kg/dia)": media.round(0), "Mínimo": ing.min(), "Máximo": ing.max(),
                           "CV %": cv, "Dias usado": (ing > 0).sum(),
                           "Dias fora de ±20 % da média": ((var_med.abs() > 20) & (ing > 0)).sum()})

# ------------------------------------------------------------------ 4. correlações (Pearson, mesmo dia e dia seguinte)
def r_p(a, b):
    ok = a.notna() & b.notna()
    if ok.sum() < 8 or a[ok].std() == 0 or b[ok].std() == 0:
        return np.nan, np.nan, int(ok.sum())
    r, p = stats.pearsonr(a[ok], b[ok])
    return r, p, int(ok.sum())


def forca(r):
    a = abs(r)
    a = round(a, 2)
    return "—" if np.isnan(r) else ("forte" if a >= 0.7 else "moderada" if a >= 0.5 else "fraca" if a >= 0.3 else "sem relação")


alvos = {"Leite total": df["Leite total BoviSync (kg)"], "Produção/vaca": df["Produção 24 h (kg/vaca)"],
         "Vacas em lactação": df["Vacas em lactação"]}
expl = {"Vacas em lactação": df["Vacas em lactação"], "MN lactação (kg/dia)": df["MN lactação (kg/dia)"],
        "MS lactação (kg/vaca)": df["MS lactação (kg/vaca)"].where(ok), "MN total fazenda (kg/dia)": df["MN total fazenda (kg/dia)"]}
principais = [c for c in ing.columns if (ing[c] > 0).sum() >= 0.8 * len(ing)]
for c in principais:
    expl[c] = ing[c]
cor = []
for n, x in expl.items():
    for a, y in alvos.items():
        if n == a:
            continue
        r0, p0, n0 = r_p(x, y)
        r1, p1, _ = r_p(x, y.shift(-1))  # consumo de hoje × leite de amanhã
        cor.append({"Variável": n, "Com": a, "r (mesmo dia)": r0, "p": p0, "Relação": forca(r0),
                    "r (leite do dia seguinte)": r1, "p (dia seguinte)": p1, "Dias": n0})
cor = pd.DataFrame(cor)

# ------------------------------------------------------------------ 5. planilha
os.makedirs("monitoramento/analises", exist_ok=True)
fmt = lambda x: x.reset_index().assign(Data=lambda z: z.Data.dt.strftime("%d/%m/%Y"))
with pd.ExcelWriter(SAIDA + ".xlsx") as w:
    pd.DataFrame({"Item": ["Período", "Dias", "Índice de eficiência", "Eficiência ECM média", "Custo alimentar por kg de leite (média)",
                           "Fontes", "Atenção"],
                  "Valor": [f"{datas[0]:%d/%m/%Y} a {datas[-1]:%d/%m/%Y}", len(datas),
                            "leite ECM ÷ MS consumida (lotes 1–7, OneFeed com sobras), em % da média do período",
                            round(base_ef, 2), round(df.loc[ok, "Custo alimentar por kg de leite"].mean(), 2),
                            "OneFeed (Uso de Ingredientes e painel de relatórios), BoviSync, tanque e coletas",
                            "O uso de ingredientes soma todos os lotes e inclui a fabricação dos premixes: fubá, farelo "
                            "de soja e núcleos aparecem nos dias em que o premix é batido, e o premix de novo quando vai "
                            "para o vagão. O custo vem do cadastro do OneFeed."]}).to_excel(w, sheet_name="Resumo", index=False)
    fmt(df.round(3)).to_excel(w, sheet_name="Eficiência por dia", index=False)
    fmt(ing).to_excel(w, sheet_name="Ingredientes kg por dia", index=False)
    fmt(var_ant.round(1)).to_excel(w, sheet_name="Variação vs dia anterior %", index=False)
    fmt(var_med.round(1)).to_excel(w, sheet_name="Variação vs média %", index=False)
    resumo_ing.reset_index().rename(columns={"index": "Ingrediente"}).to_excel(w, sheet_name="Resumo ingredientes", index=False)
    cor.round(3).to_excel(w, sheet_name="Correlações", index=False)

# ------------------------------------------------------------------ 6. PDF (A4 paisagem)
AZ, VE, CI, LA = "#2A6FDB", "#1A9E77", "#8A9199", "#E07B00"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})
ef = df["Índice de eficiência (100 = média)"]


def eixo_data(ax, n=10):
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, len(datas) // n)))
    ax.grid(axis="y", color="#E6E8EB", lw=0.6)


with PdfPages(SAIDA + ".pdf") as pdf:
    # página 1: índice de eficiência
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle(f"ARCAFLA · Ingredientes, produção e eficiência – {datas[0]:%d/%m} a {datas[-1]:%d/%m/%Y}",
                 x=0.04, ha="left", fontsize=14, fontweight="bold")
    melhor, pior = ef[ok].idxmax(), ef[ok].idxmin()
    susp = ", ".join(f"{d:%d/%m}" for d in df.index[~ok])
    fig.text(0.04, 0.905,
             f"Índice de eficiência = leite ECM ÷ MS consumida pelas vacas em lactação (lotes 1–7, com sobras), em % da média do período "
             f"(média {base_ef:.2f} kg ECM por kg de MS). "
             f"Melhor dia {melhor:%d/%m} ({ef[ok].max():.0f}), pior {pior:%d/%m} ({ef[ok].min():.0f}). "
             f"Custo de alimentação médio {df.loc[ok, 'Custo alimentar por kg de leite'].mean():.2f} por kg de leite "
             f"(custo do cadastro do OneFeed)." + (f" Em cinza, fora da média: consumo suspeito ({susp})." if susp else ""),
             fontsize=9, wrap=True)
    gs = fig.add_gridspec(2, 2, left=0.06, right=0.97, top=0.85, bottom=0.07, hspace=0.38, wspace=0.18)
    ax = fig.add_subplot(gs[0, :])
    cores = ["#C8CCD2" if sp else (VE if v >= 100 else LA) for v, sp in zip(ef, df["Consumo suspeito"])]
    ax.bar(ef.index, ef - 100, bottom=100, color=cores, width=0.75)
    ax.axhline(100, color=CI, lw=0.8)
    for x, v in ef.items():
        ax.text(x, v + (0.4 if v >= 100 else -0.4), f"{v:.0f}", ha="center", va="bottom" if v >= 100 else "top", fontsize=6.5)
    ax.set_title("Índice de eficiência por dia (100 = média do período)")
    eixo_data(ax)
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(df.index, df["ECM (kg/vaca)"], color=VE, lw=2, label="ECM (kg/vaca)")
    ax.plot(df.index, df["Produção 24 h (kg/vaca)"], color=AZ, lw=2, label="Produção 24 h (kg/vaca)")
    ax.plot(df.index, df["MS lactação (kg/vaca)"], color=LA, lw=2, label="MS consumida (kg/vaca)")
    ax.set_title("Leite e consumo de MS das vacas em lactação")
    ax.legend(frameon=False, fontsize=7, loc="lower left")
    eixo_data(ax)
    ax = fig.add_subplot(gs[1, 1])
    ax.plot(df.index, df["Custo alimentar por kg de leite"], color=LA, lw=2)
    ax.set_title("Custo de alimentação por kg de leite (custo/cab do grupo Lactação ÷ kg/vaca)")
    eixo_data(ax)
    pdf.savefig(fig); plt.close(fig)

    # página 2: correlações
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle("Correlação (Pearson) com leite total, produção por vaca e vacas em lactação", x=0.04, ha="left",
                 fontsize=13, fontweight="bold")
    fig.text(0.04, 0.915, f"{len(datas)} dias. r de −1 a +1: acima de 0,5 (ou abaixo de −0,5) já é relação moderada; "
             "p < 0,05 = provavelmente não é acaso. ‘Dia seguinte’ = consumo de hoje × leite de amanhã.\n"
             "Ingredientes usados em pelo menos 80 % dos dias. Correlação não é causa: no fim de dezembro a produção caiu "
             "com o calor e as secagens, e tudo o que mudou junto aparece correlacionado.", fontsize=8.5, va="top")
    gs = fig.add_gridspec(1, 3, left=0.2, right=0.98, top=0.85, bottom=0.06, wspace=0.08)
    ordem = [n for n in expl]
    for k, a in enumerate(alvos):
        ax = fig.add_subplot(gs[0, k])
        c = cor[cor.Com == a].set_index("Variável").reindex(ordem)
        y = np.arange(len(ordem))
        ax.barh(y + 0.2, c["r (mesmo dia)"], height=0.38, color=[AZ if v >= 0 else LA for v in c["r (mesmo dia)"].fillna(0)])
        ax.barh(y - 0.2, c["r (leite do dia seguinte)"], height=0.38, color="#C8CCD2")
        for yy, (r, p) in enumerate(zip(c["r (mesmo dia)"], c["p"])):
            if not np.isnan(r):
                ax.text(r + (0.03 if r >= 0 else -0.03), yy + 0.2, f"{r:.2f}" + ("*" if p < 0.05 else ""),
                        va="center", ha="left" if r >= 0 else "right", fontsize=6.5)
        ax.set_xlim(-1.1, 1.1)
        ax.axvline(0, color=CI, lw=0.6)
        ax.set_yticks(y)
        ax.set_yticklabels(ordem if k == 0 else [], fontsize=7)
        ax.invert_yaxis()
        ax.set_title(a)
        ax.grid(axis="x", color="#E6E8EB", lw=0.6)
    fig.text(0.2, 0.025, "Barra colorida = mesmo dia (* p < 0,05); barra cinza = leite do dia seguinte.", fontsize=7.5, color="#555")
    pdf.savefig(fig); plt.close(fig)

    # página 3: variação diária dos ingredientes (os 12 de maior uso)
    top = list(ing.columns[:12])
    fig, axs = plt.subplots(3, 4, figsize=(11.69, 8.27), sharex=True)
    fig.suptitle("Uso diário dos ingredientes (kg de matéria natural, todos os lotes) – linha = média do período",
                 x=0.04, ha="left", fontsize=13, fontweight="bold")
    for ax, c in zip(axs.flat, top):
        s = ing[c]
        fora = (var_med[c].abs() > 20) & (s > 0)
        ax.bar(s.index, s, color=[LA if f else AZ for f in fora], width=0.75)
        ax.axhline(media[c], color=CI, lw=0.8, ls="--")
        ax.set_title(f"{c[:28]}  · CV {cv[c]:.0f} %", fontsize=8)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f} t" if v >= 1000 else f"{v:.0f}"))
        eixo_data(ax, 4)
        ax.tick_params(axis="x", labelsize=6.5, rotation=0)
    fig.text(0.04, 0.015, "Laranja = dia mais de 20 % acima ou abaixo da média. Fubá, farelo de soja e núcleos variam com os "
             "dias em que os premixes são batidos.", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    pdf.savefig(fig); plt.close(fig)

    # página 4: tabela resumo dos ingredientes
    fig = plt.figure(figsize=(11.69, 8.27))
    fig.suptitle("Resumo por ingrediente no período", x=0.04, ha="left", fontsize=13, fontweight="bold")
    ax = fig.add_axes([0.04, 0.04, 0.92, 0.84]); ax.axis("off")
    r = resumo_ing.copy()
    linhas = [[n[:34], f"{v['Média (kg/dia)']:,.0f}".replace(",", "."), f"{v['Mínimo']:,.0f}".replace(",", "."),
               f"{v['Máximo']:,.0f}".replace(",", "."), f"{v['CV %']:.0f}", f"{v['Dias usado']:.0f}",
               f"{v['Dias fora de ±20 % da média']:.0f}"] for n, v in r.iterrows()]
    tb = ax.table(cellText=linhas, colLabels=["Ingrediente", "Média kg/dia", "Mín.", "Máx.", "CV %", "Dias usado",
                                               "Dias fora de ±20 %"], loc="upper left", cellLoc="right", colLoc="right")
    tb.auto_set_font_size(False); tb.set_fontsize(7.5); tb.scale(1, 1.15)
    for (i, j), cel in tb.get_celld().items():
        cel.set_edgecolor("#E1E4E8")
        if j == 0:
            cel.set_text_props(ha="left"); cel._loc = "left"
        if i == 0:
            cel.set_text_props(fontweight="bold")
    pdf.savefig(fig); plt.close(fig)

print(SAIDA + ".xlsx")
print(SAIDA + ".pdf")
print(f"{len(datas)} dias ({datas[0]:%d/%m}–{datas[-1]:%d/%m}); eficiência ECM média {base_ef:.2f}; "
      f"custo/kg leite {df.loc[ok, 'Custo alimentar por kg de leite'].mean():.2f}; suspeitos: {list(df.index[~ok].strftime('%d/%m'))}")
