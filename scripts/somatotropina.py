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
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alim_util import lote as alim_ajustado  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

DIAS_APLIC = (10, 20, 30)
# exceções ao calendário 10/20/30 (pedido da usuária em 29/12/2026: aplicação antecipada para 29/12 à tarde,
# "ciclo a partir de 29"): datas extras entram como aplicação e as puladas deixam de ser
APLIC_EXTRA = {pd.Timestamp("2026-12-29")}
APLIC_PULADA = {pd.Timestamp("2026-12-30")}


def calendario(ini, meses=3):
    """Datas de aplicação a partir do mês anterior a ini (dias 10/20/30 + extras − puladas), em ordem."""
    cands = set()
    for m in range(-1, meses):
        ano, mes = ini.year + (ini.month - 1 + m) // 12, (ini.month - 1 + m) % 12 + 1
        for dd in DIAS_APLIC:
            try:
                cands.add(pd.Timestamp(ano, mes, dd))
            except ValueError:  # fevereiro não tem dia 30
                pass
    return sorted((cands | APLIC_EXTRA) - APLIC_PULADA)


def prox_aplic(d):
    return min(c for c in calendario(d) if c > d)


def kmax(D):
    """Último dia do ciclo de D: até 10 dias, sem passar da aplicação seguinte."""
    return min(10, (prox_aplic(D) - D).days)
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
    lac = t[t.Lote.isin(lotes) & ~t.StatRepro.astype(str).str.startswith("Dry")]  # secas ainda no lote não recebem
    acima = lac[lac.DEL > DEL_MIN]
    prenhez_alta = acima.DDP.fillna(0) > DDP_MAX
    trat = acima[~prenhez_alta]
    out = {p: trat[trat.Lote.map(PRODUTO) == p].index for p in ("Lactotropin", "Boostin")}
    out["Referência (prenhez > 210 d)"] = acima[prenhez_alta].index
    return out


aplic = [d for d in arqs if (d.day in DIAS_APLIC or d in APLIC_EXTRA) and d not in APLIC_PULADA]
linhas = []
for D in aplic:
    t0, tb = dia(D), dia(D - pd.Timedelta(days=1))
    if tb is None:
        continue
    for grupo, idx in grupos(t0, D).items():
        base = tb.Leite.reindex(idx)
        for k in range(0, kmax(D) + 1):  # até 10 dias, sem passar da aplicação seguinte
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
    """MS média ponderada pelas vacas dos lotes do produto. Lote 7: sobra pesada junto com a do hospital (lote 10),
    então usa o consumo conjunto 7 + 10 (scripts/alim_util.py)."""
    v = ALIM.get(d.strftime("%Y-%m-%d"), {})
    lotes = [lt for lt, p in PRODUTO.items() if p == prod and (lt != 7 or d >= LOTE7_DESDE)]
    aj = {lt: alim_ajustado(v, lt) for lt in lotes}
    xs = [(aj[lt]["ms"], aj[lt].get("vacas") or 0) for lt in lotes if aj[lt].get("ms") and aj[lt].get("vacas")]
    peso = sum(w for _, w in xs)
    return sum(x * w for x, w in xs) / peso if peso else None


cons = []
for D in aplic:
    for prod in ("Lactotropin", "Boostin"):
        base = ms_produto(D - pd.Timedelta(days=1), prod)
        if base is None:
            continue
        for k in range(0, kmax(D) + 1):  # até 10 dias, sem passar da aplicação seguinte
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
prox = prox_aplic(ult)
ult_aplic = max(c for c in calendario(ult) if c <= ult)
g_hoje = grupos(dia(ult), ult)
t_ult = dia(ult)
elegiveis = t_ult.loc[list(g_hoje["Lactotropin"]) + list(g_hoje["Boostin"]), ["Lote", "DEL", "DDP", "StatRepro", "Leite"]].copy()
elegiveis["Produto"] = elegiveis.Lote.map(PRODUTO)
elegiveis = elegiveis.sort_values(["Produto", "Lote", "DEL"])
saem = t_ult.loc[g_hoje["Referência (prenhez > 210 d)"], ["Lote", "DEL", "DDP", "Leite"]].sort_values("DDP")

# média do período (pedido da usuária em 09/12/2026: "fazer uma média do período e depois ir acompanhando nos
# próximos ciclos"): ciclos até PERIODO_ATE formam a referência fixa; os ciclos seguintes são comparados com ela
PERIODO_ATE = pd.Timestamp("2026-11-30")
TRAT = ("Lactotropin", "Boostin")


def media_ponderada(d, col):
    if not len(d):
        return pd.DataFrame()
    return (d.groupby(["Grupo", "Dia do ciclo"])
            .apply(lambda g: pd.Series({col: (g["Resposta (kg/vaca)"] * g.Vacas).sum() / g.Vacas.sum(),
                                        "Ciclos": g["Aplicação"].nunique()}))
            .reset_index())


base_df = df[(df["Aplicação"] <= PERIODO_ATE) & df.Grupo.isin(TRAT)] if len(df) else df
media = media_ponderada(base_df, "Média do período (kg/vaca)")
ciclos_base = sorted(base_df["Aplicação"].unique()) if len(base_df) else []
rotulo_per = (f"Média do período {pd.Timestamp(ciclos_base[0]):%d/%m}–{pd.Timestamp(ciclos_base[-1]):%d/%m} "
              f"({len(ciclos_base)} ciclos)") if ciclos_base else "Média do período"
novos = sorted(d for d in df["Aplicação"].unique() if d > PERIODO_ATE) if len(df) else []
cons_base = cons[cons["Aplicação"] <= PERIODO_ATE] if len(cons) else cons
cons_media = (cons_base.groupby(["Grupo", "Dia do ciclo"]).agg(**{"Média do período (kg MS/vaca)": ("Variação MS (kg/vaca)", "mean"),
                                                                  "Ciclos": ("Aplicação", "nunique")}).reset_index()
              if len(cons_base) else pd.DataFrame())
ref = (df[df.Grupo == "Referência (prenhez > 210 d)"].groupby("Dia do ciclo")
       .apply(lambda g: (g["Resposta (kg/vaca)"] * g.Vacas).sum() / g.Vacas.sum()).rename("Referência (kg/vaca)")
       .reset_index()) if len(df) else pd.DataFrame()

# um número por ciclo para acompanhar: resposta média dos dias 1 a 9 (leite) e do consumo
res_ciclo = []
for (D, g), sub in (df[df.Grupo.isin(TRAT)].groupby(["Aplicação", "Grupo"]) if len(df) else []):
    r = sub[sub["Dia do ciclo"] >= 1]
    c = cons[(cons["Aplicação"] == D) & (cons.Grupo == g) & (cons["Dia do ciclo"] >= 1)] if len(cons) else cons
    res_ciclo.append({"Aplicação": D, "Produto": g, "Vacas": int(sub[sub["Dia do ciclo"] == 0].Vacas.max()),
                      "Dias medidos": int(r["Dia do ciclo"].max()) if len(r) else 0,
                      "Leite médio D1–D9 (kg/vaca vs véspera)": r["Resposta (kg/vaca)"].mean() if len(r) else None,
                      "Pico (kg)": r["Resposta (kg/vaca)"].max() if len(r) else None,
                      "Dia do pico": int(r.loc[r["Resposta (kg/vaca)"].idxmax(), "Dia do ciclo"]) if len(r) else None,
                      "MS média D1–D9 (kg/vaca vs véspera)": c["Variação MS (kg/vaca)"].mean() if len(c) else None,
                      "Período": "média do período" if D <= PERIODO_ATE else "acompanhamento"})
res_ciclo = pd.DataFrame(res_ciclo)


def fmt_br(v, casas=1, sinal=True):
    if v is None or pd.isna(v):
        return ""
    return (f"{v:+.{casas}f}" if sinal else f"{v:.{casas}f}").replace(".", ",")


os.makedirs("monitoramento/analises", exist_ok=True)
with pd.ExcelWriter(SAIDA + ".xlsx") as w:
    pd.DataFrame({"Item": ["Último relatório", "Última aplicação", "Dia do ciclo hoje", "Próxima aplicação",
                           "Elegíveis Lactotropin (lotes 1, 2, 3, 4, 7)", "Elegíveis Boostin (lotes 5, 6)",
                           "Fora por prenhez > 210 dias (DEL > 65)", "Critério", "Referência"],
                  "Valor": [ult.strftime("%d/%m/%Y"), ult_aplic.strftime("%d/%m/%Y"), (ult - ult_aplic).days,
                            prox.strftime("%d/%m/%Y"), len(g_hoje["Lactotropin"]), len(g_hoje["Boostin"]),
                            len(g_hoje["Referência (prenhez > 210 d)"]),
                            "dias 10, 20 e 30" + (" (exceções: " + ", ".join(f"{d:%d/%m/%Y}" for d in sorted(APLIC_EXTRA)) + " no lugar de " + ", ".join(f"{d:%d/%m/%Y}" for d in sorted(APLIC_PULADA)) + ")" if APLIC_EXTRA else "") + "; DEL > 65; prenhez ≤ 210 dias", rotulo_per]}).to_excel(
        w, sheet_name="Resumo", index=False)
    if len(res_ciclo):
        res_ciclo.assign(Aplicação=res_ciclo["Aplicação"].dt.strftime("%d/%m/%Y")).to_excel(
            w, sheet_name="Resumo por ciclo", index=False)
    if len(media):
        media.to_excel(w, sheet_name="Média do período – leite", index=False)
    if len(cons_media):
        cons_media.to_excel(w, sheet_name="Média do período – consumo", index=False)
    if len(df):
        df.assign(Aplicação=df["Aplicação"].dt.strftime("%d/%m/%Y")).to_excel(w, sheet_name="Leite por ciclo", index=False)
    if len(cons):
        cons.assign(Aplicação=cons["Aplicação"].dt.strftime("%d/%m/%Y")).to_excel(w, sheet_name="Consumo por ciclo", index=False)
    elegiveis.reset_index().to_excel(w, sheet_name="Elegíveis próxima aplicação", index=False)
    saem.reset_index().to_excel(w, sheet_name="Fora (prenhez > 210 d)", index=False)


def painel(ax, prod, dados, col, media_p, col_media, titulo, ylab):
    m = media_p[media_p.Grupo == prod] if len(media_p) else media_p
    if len(m):
        ax.plot(m["Dia do ciclo"], m[col_media], color=CORES[prod], lw=2.2, ls="--", marker="o", ms=3.5, alpha=0.55,
                label=rotulo_per)
        if not novos:
            for x, y in zip(m["Dia do ciclo"], m[col_media]):
                ax.annotate(fmt_br(y), (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.5,
                            color="#2E3338")
    for j, D in enumerate(novos):
        g = dados[(dados["Aplicação"] == D) & (dados.Grupo == prod)] if len(dados) else dados
        if not len(g):
            continue
        ultimo = j == len(novos) - 1
        ax.plot(g["Dia do ciclo"], g[col], color=CORES[prod], lw=2.6 if ultimo else 1.4, marker="o", ms=4.5,
                alpha=1 if ultimo else 0.45, label=f"Ciclo de {pd.Timestamp(D):%d/%m}")
        if ultimo:
            for x, y in zip(g["Dia do ciclo"], g[col]):
                ax.annotate(fmt_br(y), (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.8,
                            fontweight="bold", color="#2E3338")
    ax.axhline(0, color="#C9CED3", lw=0.8)
    ax.set_title(titulo, fontsize=10, loc="left")
    ax.set_ylabel(ylab, fontsize=8.5)
    ax.set_xticks(range(11))
    ax.set_xlim(-0.4, 10.4)
    ax.grid(axis="y", color="#EEF0F2")
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.legend(fontsize=7.5, frameon=False, loc="lower left")


with PdfPages(SAIDA + ".pdf") as pdf:
    fig, axs = plt.subplots(2, 2, figsize=(11.7, 8.3), sharex=True)
    fig.suptitle(f"Somatotropina – leite e consumo no ciclo de 10 dias (vs véspera da aplicação) · ARCAFLA · até "
                 f"{ult:%d/%m/%Y}", fontsize=12, fontweight="bold", x=0.02, ha="left")
    for c_, prod in enumerate(TRAT):
        lotes_txt = "lotes 1, 2, 3, 4 e 7" if prod == "Lactotropin" else "lotes 5 e 6"
        painel(axs[0][c_], prod, df, "Resposta (kg/vaca)", media, "Média do período (kg/vaca)",
               f"{prod} – leite das vacas tratadas ({lotes_txt})", "kg leite/vaca vs véspera")
        painel(axs[1][c_], prod, cons, "Variação MS (kg/vaca)", cons_media, "Média do período (kg MS/vaca)",
               f"{prod} – consumo de MS dos lotes (OneFeed)", "kg MS/vaca vs véspera")
        axs[1][c_].set_xlabel("Dia do ciclo (0 = dia da aplicação)", fontsize=8.5)
    fig.text(0.02, 0.012, f"Tracejado = média do período (referência fixa); linha cheia = ciclos novos, comparados com a "
             f"média. Leite: mesmas vacas (por brinco), dia − véspera. Consumo: lotes inteiros (tratadas e não tratadas). "
             f"Tratadas deduzidas pelos critérios (DEL > 65, prenhez ≤ 210 d, lote do dia da aplicação). Próxima "
             f"aplicação: {prox:%d/%m} – elegíveis hoje: {len(g_hoje['Lactotropin'])} Lactotropin, "
             f"{len(g_hoje['Boostin'])} Boostin.", fontsize=7.5, color="#5F6870", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    pdf.savefig(fig)
    plt.close(fig)

    # tabela: um número por ciclo (média do período e acompanhamento)
    if len(res_ciclo):
        fig, ax = plt.subplots(figsize=(11.7, 8.3 * 0.7))
        ax.axis("off")
        cab = ["Aplicação", "Produto", "Vacas", "Dias\nmedidos", "Leite D1–D9\n(kg/vaca)", "Pico\n(kg)",
               "Dia do\npico", "MS D1–D9\n(kg/vaca)", "Leite vs média\ndo período"]
        cel, cores_lin = [], []
        for prod in TRAT:
            r = res_ciclo[res_ciclo.Produto == prod].sort_values("Aplicação")
            rb = r[r["Período"] == "média do período"]
            med_leite = (rb["Leite médio D1–D9 (kg/vaca vs véspera)"] * rb.Vacas).sum() / rb.Vacas.sum() if len(rb) else None
            for _, x in r.iterrows():
                dif = (x["Leite médio D1–D9 (kg/vaca vs véspera)"] - med_leite
                       if x["Período"] == "acompanhamento" and med_leite is not None else None)
                cel.append([pd.Timestamp(x["Aplicação"]).strftime("%d/%m"), prod, f"{x.Vacas}", f"{x['Dias medidos']}",
                            fmt_br(x["Leite médio D1–D9 (kg/vaca vs véspera)"]), fmt_br(x["Pico (kg)"]),
                            f"D{x['Dia do pico']}" if x["Dia do pico"] is not None else "",
                            fmt_br(x["MS média D1–D9 (kg/vaca vs véspera)"]), fmt_br(dif)])
                cores_lin.append("#FFFFFF" if x["Período"] == "média do período" else "#FFF4E0")
            cel.append(["Média", prod, f"{int(rb.Vacas.mean()) if len(rb) else ''}", "",
                        fmt_br(med_leite), "", "",
                        fmt_br(rb["MS média D1–D9 (kg/vaca vs véspera)"].mean() if len(rb) else None), ""])
            cores_lin.append("#E8F3EC")
        tb = ax.table(cellText=cel, colLabels=cab, loc="upper center", cellLoc="center")
        tb.auto_set_font_size(False)
        tb.set_fontsize(8)
        tb.scale(1, 1.35)
        for (r_, c_), cell in tb.get_celld().items():
            cell.set_edgecolor("#D0D4D8")
            if r_ == 0:
                cell.set_facecolor("#2E3338")
                cell.set_text_props(color="white", fontweight="bold")
                cell.set_height(cell.get_height() * 1.6)
            else:
                cell.set_facecolor(cores_lin[r_ - 1])
                if cel[r_ - 1][0] == "Média":
                    cell.set_text_props(fontweight="bold")
        ax.set_title(f"Resumo por aplicação – verde = {rotulo_per.lower()}; laranja-claro = ciclos acompanhados depois",
                     fontsize=10.5, loc="left", fontweight="bold")
        pdf.savefig(fig)
        plt.close(fig)

print(SAIDA + ".xlsx")
print(SAIDA + ".pdf")
print(f"último relatório {ult:%d/%m}; última aplicação {ult_aplic:%d/%m}; próxima {prox:%d/%m}; elegíveis: "
      f"Lactotropin {len(g_hoje['Lactotropin'])}, Boostin {len(g_hoje['Boostin'])}, fora por prenhez "
      f"{len(g_hoje['Referência (prenhez > 210 d)'])}; ciclos novos: {[pd.Timestamp(d).strftime('%d/%m') for d in novos]}")
if len(res_ciclo):
    print(res_ciclo.round(2).to_string(index=False))
