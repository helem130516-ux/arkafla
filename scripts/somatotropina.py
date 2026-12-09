"""Acompanhamento da somatotropina (bST) – pedido da usuária em 09/12/2026.

Protocolo da fazenda:
  - aplicação nos dias 10, 20 e 30 de cada mês;
  - recebem as vacas em lactação com DEL > 65 dias, menos as com mais de 210 dias de prenhez (DDP > 210);
  - Lactotropin nos lotes 1, 2, 3, 4 e 7; Boostin nos lotes 5 e 6.
A aplicação não é lançada no BoviSync: as vacas tratadas são deduzidas desses critérios no relatório do dia da
aplicação (Zootecnico_AAAA-MM-DD do dia 10/20/30).

Desempenho de cada ciclo: para as mesmas vacas (por brinco), leite de cada dia do ciclo (dia 0 = dia da aplicação,
até o dia 9) menos o leite da véspera (dia −1). Referência: vacas com DEL > 65 e prenhez > 210 dias, que não recebem.

Grava monitoramento/analises/Somatotropina_ARCAFLA.xlsx e .pdf.

Uso:
    python3 scripts/somatotropina.py
"""
import glob
import os

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

DIAS_APLIC = (10, 20, 30)
PRODUTO = {1: "Lactotropin", 2: "Lactotropin", 3: "Lactotropin", 4: "Lactotropin", 7: "Lactotropin",
           5: "Boostin", 6: "Boostin"}
LOTE7_DESDE = pd.Timestamp("2026-11-03")
DEL_MIN, DDP_MAX = 65, 210
SAIDA = "monitoramento/analises/Somatotropina_ARCAFLA"
CORES = {"Lactotropin": "#2A6FDB", "Boostin": "#E07B00", "Referência (prenhez > 210 d)": "#8A9199"}

arqs = {pd.Timestamp(os.path.basename(a)[11:21]): a for a in sorted(glob.glob("dados/zootecnico/Zootecnico_*.xlsx"))}
_cache = {}


def dia(d):
    """Relatório do BoviSync do dia d (vacas adultas, lote 20/30 = 2/3), ou None."""
    if d not in arqs:
        return None
    if d not in _cache:
        t = pd.read_excel(arqs[d])
        t.columns = t.columns.str.strip()
        t = t[(t.StatRepro != "Male") & (t.LACT > 0)].copy()
        t["Lote"] = t.Lote.replace({20: 2, 30: 3})
        _cache[d] = t.set_index("Brinco")
    return _cache[d]


def grupos(t, d):
    """Tratadas por produto e referência, pelos critérios do protocolo, no relatório do dia d."""
    lotes = [1, 2, 3, 4, 5, 6] + ([7] if d >= LOTE7_DESDE else [])
    lac = t[t.Lote.isin(lotes)]
    acima = lac[lac.DEL > DEL_MIN]
    prenhez_alta = acima.DDP.fillna(0) > DDP_MAX
    trat = acima[~prenhez_alta]
    out = {p: trat[trat.Lote.map(PRODUTO) == p].index for p in ("Lactotropin", "Boostin")}
    out["Referência (prenhez > 210 d)"] = acima[prenhez_alta].index
    return out


aplic = [d for d in arqs if d.day in DIAS_APLIC]
linhas = []
for D in aplic:
    t0, tb = dia(D), dia(D - pd.Timedelta(days=1))
    if tb is None:
        continue
    for grupo, idx in grupos(t0, D).items():
        base = tb.Leite.reindex(idx)
        for k in range(0, 10):
            tk = dia(D + pd.Timedelta(days=k))
            if tk is None:
                continue
            lk = tk.Leite.reindex(idx)
            ok = (base > 0) & (lk > 0)
            if ok.sum() == 0:
                continue
            linhas.append({"Aplicação": D, "Grupo": grupo, "Dia do ciclo": k, "Vacas": int(ok.sum()),
                           "Leite véspera (kg)": base[ok].mean(), "Leite no dia (kg)": lk[ok].mean(),
                           "Resposta (kg/vaca)": (lk[ok] - base[ok]).mean()})
df = pd.DataFrame(linhas)

# consumo de MS (OneFeed, kg/vaca/dia, por lote – o lote mistura tratadas e não tratadas): média ponderada pelas vacas
# dos lotes de cada produto, em cada dia do ciclo, menos a véspera da aplicação
import json
ALIM = json.load(open("dados/alimentacao.json")) if os.path.exists("dados/alimentacao.json") else {}


def ms_produto(d, prod):
    v = ALIM.get(d.strftime("%Y-%m-%d"), {})
    lotes = [lt for lt, p in PRODUTO.items() if p == prod and (lt != 7 or d >= LOTE7_DESDE)]
    xs = [(v[str(lt)]["ms"], v[str(lt)].get("vacas") or 0) for lt in lotes
          if str(lt) in v and v[str(lt)].get("ms") and v[str(lt)].get("vacas")]
    peso = sum(w for _, w in xs)
    return sum(x * w for x, w in xs) / peso if peso else None


cons = []
for D in aplic:
    for prod in ("Lactotropin", "Boostin"):
        base = ms_produto(D - pd.Timedelta(days=1), prod)
        if base is None:
            continue
        for k in range(0, 10):
            x = ms_produto(D + pd.Timedelta(days=k), prod)
            if x is not None:
                cons.append({"Aplicação": D, "Grupo": prod, "Dia do ciclo": k, "MS véspera (kg)": base,
                             "MS no dia (kg)": x, "Variação MS (kg/vaca)": x - base})
cons = pd.DataFrame(cons)
cons_media = (cons.groupby(["Grupo", "Dia do ciclo"]).agg(**{"Variação MS média (kg/vaca)": ("Variação MS (kg/vaca)", "mean"),
                                                             "Ciclos": ("Aplicação", "nunique")}).reset_index()
              if len(cons) else pd.DataFrame())

# ciclo atual e próxima aplicação (último relatório)
ult = max(arqs)
cands = []
for m in range(0, 3):
    ano, mes = ult.year + (ult.month - 1 + m) // 12, (ult.month - 1 + m) % 12 + 1
    for dd in DIAS_APLIC:
        try:
            cands.append(pd.Timestamp(ano, mes, dd))
        except ValueError:  # fevereiro não tem dia 30
            pass
prox = min(c for c in cands if c > ult)
ult_aplic = max(c for c in [d for d in aplic] + [pd.Timestamp(ult.year, ult.month, 1) - pd.Timedelta(days=1)] if c <= ult)
g_hoje = grupos(dia(ult), ult)
t_ult = dia(ult)
elegiveis = t_ult.loc[list(g_hoje["Lactotropin"]) + list(g_hoje["Boostin"]), ["Lote", "DEL", "DDP", "StatRepro", "Leite"]].copy()
elegiveis["Produto"] = elegiveis.Lote.map(PRODUTO)
elegiveis = elegiveis.sort_values(["Produto", "Lote", "DEL"])
saem = t_ult.loc[g_hoje["Referência (prenhez > 210 d)"], ["Lote", "DEL", "DDP", "Leite"]].sort_values("DDP")

media = (df[df.Grupo != "Referência (prenhez > 210 d)"].groupby(["Grupo", "Dia do ciclo"])
         .apply(lambda g: pd.Series({"Resposta média (kg/vaca)": (g["Resposta (kg/vaca)"] * g.Vacas).sum() / g.Vacas.sum(),
                                     "Ciclos": g["Aplicação"].nunique()}))
         .reset_index()) if len(df) else pd.DataFrame()
ref = (df[df.Grupo == "Referência (prenhez > 210 d)"].groupby("Dia do ciclo")
       .apply(lambda g: (g["Resposta (kg/vaca)"] * g.Vacas).sum() / g.Vacas.sum()).rename("Referência (kg/vaca)")
       .reset_index()) if len(df) else pd.DataFrame()

os.makedirs("monitoramento/analises", exist_ok=True)
with pd.ExcelWriter(SAIDA + ".xlsx") as w:
    pd.DataFrame({"Item": ["Último relatório", "Última aplicação", "Dia do ciclo hoje", "Próxima aplicação",
                           "Elegíveis Lactotropin (lotes 1, 2, 3, 4, 7)", "Elegíveis Boostin (lotes 5, 6)",
                           "Fora por prenhez > 210 dias (DEL > 65)", "Critério"],
                  "Valor": [ult.strftime("%d/%m/%Y"), ult_aplic.strftime("%d/%m/%Y"), (ult - ult_aplic).days,
                            prox.strftime("%d/%m/%Y"), len(g_hoje["Lactotropin"]), len(g_hoje["Boostin"]),
                            len(g_hoje["Referência (prenhez > 210 d)"]),
                            "dias 10, 20 e 30; DEL > 65; prenhez ≤ 210 dias"]}).to_excel(w, sheet_name="Resumo", index=False)
    if len(df):
        df.assign(Aplicação=df["Aplicação"].dt.strftime("%d/%m/%Y")).to_excel(w, sheet_name="Ciclos", index=False)
        media.to_excel(w, sheet_name="Média dos ciclos", index=False)
    if len(cons):
        cons.assign(Aplicação=cons["Aplicação"].dt.strftime("%d/%m/%Y")).to_excel(w, sheet_name="Consumo por ciclo", index=False)
        cons_media.to_excel(w, sheet_name="Consumo média dos ciclos", index=False)
    elegiveis.reset_index().to_excel(w, sheet_name="Elegíveis próxima aplicação", index=False)
    saem.reset_index().to_excel(w, sheet_name="Fora (prenhez > 210 d)", index=False)

# PDF: curva de resposta média e por ciclo
with PdfPages(SAIDA + ".pdf") as pdf:
    fig, axs2 = plt.subplots(2, 2, figsize=(11.7, 8.3), sharex=True)
    axs = axs2[0]
    fig.suptitle(f"Somatotropina – produção e consumo ao longo do ciclo de 10 dias (vs véspera da aplicação) · ARCAFLA · "
                 f"até {ult:%d/%m/%Y}", fontsize=12, fontweight="bold", x=0.02, ha="left")
    for ax, prod in zip(axs2[1], ("Lactotropin", "Boostin")):
        sub = cons[cons.Grupo == prod] if len(cons) else cons
        for D, g in (sub.groupby("Aplicação") if len(sub) else []):
            ax.plot(g["Dia do ciclo"], g["Variação MS (kg/vaca)"], color=CORES[prod], alpha=0.25, lw=1)
        m = cons_media[cons_media.Grupo == prod] if len(cons_media) else cons_media
        if len(m):
            ax.plot(m["Dia do ciclo"], m["Variação MS média (kg/vaca)"], color=CORES[prod], lw=2.4, marker="s", ms=4,
                    label=f"Consumo de MS dos lotes – média de {int(m.Ciclos.max())} ciclos")
            for x, y in zip(m["Dia do ciclo"], m["Variação MS média (kg/vaca)"]):
                ax.annotate(f"{y:+.1f}".replace(".", ","), (x, y), textcoords="offset points", xytext=(0, 6),
                            ha="center", fontsize=7.5)
        ax.axhline(0, color="#C9CED3", lw=0.8)
        ax.set_title(f"{prod} – consumo de MS (OneFeed, média dos lotes)", fontsize=10, loc="left")
        ax.set_xlabel("Dia do ciclo (0 = dia da aplicação)", fontsize=8.5)
        ax.set_ylabel("kg MS/vaca vs véspera", fontsize=8.5)
        ax.set_xticks(range(10))
        ax.grid(axis="y", color="#EEF0F2")
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    for ax, prod in zip(axs, ("Lactotropin", "Boostin")):
        sub = df[df.Grupo == prod]
        for D, g in sub.groupby("Aplicação"):
            ax.plot(g["Dia do ciclo"], g["Resposta (kg/vaca)"], color=CORES[prod], alpha=0.25, lw=1)
        m = media[media.Grupo == prod] if len(media) else media
        if len(m):
            ax.plot(m["Dia do ciclo"], m["Resposta média (kg/vaca)"], color=CORES[prod], lw=2.4, marker="o", ms=4,
                    label=f"{prod} – média de {int(m.Ciclos.max())} ciclos")
            for x, y in zip(m["Dia do ciclo"], m["Resposta média (kg/vaca)"]):
                ax.annotate(f"{y:+.1f}".replace(".", ","), (x, y), textcoords="offset points", xytext=(0, 6),
                            ha="center", fontsize=7.5)
        if len(ref):
            ax.plot(ref["Dia do ciclo"], ref["Referência (kg/vaca)"], color=CORES["Referência (prenhez > 210 d)"],
                    lw=1.6, ls="--", label="Referência: prenhez > 210 d (não recebem)")
        ax.axhline(0, color="#C9CED3", lw=0.8)
        ax.set_title(f"{prod} – leite das vacas tratadas ({'lotes 1, 2, 3, 4 e 7' if prod == 'Lactotropin' else 'lotes 5 e 6'})",
                     fontsize=10, loc="left")
        ax.set_ylabel("kg/vaca vs véspera", fontsize=8.5)
        ax.set_xticks(range(10))
        ax.grid(axis="y", color="#EEF0F2")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.text(0.02, 0.01, f"Linhas claras = cada aplicação; linha forte = média. Leite: mesmas vacas (por brinco), dia − véspera; consumo: lotes inteiros (tratadas e não tratadas). Vacas tratadas "
             f"deduzidas pelos critérios (DEL > 65, prenhez ≤ 210 d, lotes do dia da aplicação). "
             f"Próxima aplicação: {prox:%d/%m} – elegíveis hoje: {len(g_hoje['Lactotropin'])} Lactotropin, "
             f"{len(g_hoje['Boostin'])} Boostin.", fontsize=7.5, color="#5F6870", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    pdf.savefig(fig)
    plt.close(fig)

    # tabela por aplicação
    if len(df):
        tab = df[df.Grupo != "Referência (prenhez > 210 d)"].pivot_table(
            index=["Aplicação", "Grupo"], columns="Dia do ciclo", values="Resposta (kg/vaca)")
        vac = df[(df.Grupo != "Referência (prenhez > 210 d)") & (df["Dia do ciclo"] == 0)].set_index(
            ["Aplicação", "Grupo"]).Vacas
        fig, ax = plt.subplots(figsize=(11.7, 8.3 * 0.62))
        ax.axis("off")
        cab = ["Aplicação", "Produto", "Vacas"] + [f"D{k}" for k in tab.columns]
        cel = [[a.strftime("%d/%m"), g, f"{vac.get((a, g), 0)}"] +
               [("" if pd.isna(v) else f"{v:+.1f}".replace(".", ",")) for v in tab.loc[(a, g)]] for a, g in tab.index]
        tb = ax.table(cellText=cel, colLabels=cab, loc="upper center", cellLoc="center")
        tb.auto_set_font_size(False)
        tb.set_fontsize(8)
        tb.scale(1, 1.25)
        for (r, c), cell in tb.get_celld().items():
            cell.set_edgecolor("#D0D4D8")
            if r == 0:
                cell.set_facecolor("#2E3338")
                cell.set_text_props(color="white", fontweight="bold")
        ax.set_title("Resposta por aplicação (kg/vaca vs véspera; D0 = dia da aplicação)", fontsize=11, loc="left",
                     fontweight="bold")
        pdf.savefig(fig)
        plt.close(fig)

print(SAIDA + ".xlsx")
print(SAIDA + ".pdf")
print(f"último relatório {ult:%d/%m}; última aplicação {ult_aplic:%d/%m}; próxima {prox:%d/%m}; elegíveis: "
      f"Lactotropin {len(g_hoje['Lactotropin'])}, Boostin {len(g_hoje['Boostin'])}, fora por prenhez "
      f"{len(g_hoje['Referência (prenhez > 210 d)'])}")
if len(cons_media):
    print(cons_media.pivot(index="Dia do ciclo", columns="Grupo", values="Variação MS média (kg/vaca)").round(2).to_string())
if len(media):
    print(media.pivot(index="Dia do ciclo", columns="Grupo", values="Resposta média (kg/vaca)").round(2).join(
        ref.set_index("Dia do ciclo").round(2)).to_string())
    print(df[df["Dia do ciclo"] == 0][["Aplicação", "Grupo", "Vacas"]].to_string(index=False))
