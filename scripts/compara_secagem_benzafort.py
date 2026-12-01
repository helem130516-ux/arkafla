"""Comparativo descritivo da secagem com/sem Benzafort (planilha da fazenda) x CCS pós-parto.

Uso: python3 scripts/compara_secagem_benzafort.py [planilha]
Gera saida/secagem_benzafort.json e imprime as tabelas.

Duas fontes para o resultado pós-parto:
  A) valores da própria planilha (CCS PARTO 1 e 2) — dado da fazenda, maioria 2025, sem conferência possível;
  B) controles APCBRH (07/07/2025 em diante): só vacas cujo parto real (Relatório 2.2)
     é posterior à secagem e cujo 1º controle pós-parto está na base (DEL <= 45).
Estudo observacional: o uso do Benzafort e a escolha da bisnaga não foram aleatórios.
"""
import glob
import json
import os
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import date, datetime

import openpyxl

LIM = 200
PLAN = sys.argv[1] if len(sys.argv) > 1 else "dados/secagem/Benzafort_Arkafla.xlsx"


def d(x):
    if isinstance(x, datetime):
        return x.date()
    if isinstance(x, str) and len(x.strip()) == 10:
        return date.fromisoformat(x.strip())
    return None


def le_planilha():
    ws = openpyxl.load_workbook(PLAN, data_only=True)["Planilha2"]
    h = [c.value for c in ws[1]]
    rs = [dict(zip(h, r)) for r in ws.iter_rows(min_row=2, values_only=True) if r[0] not in (None, "")]
    out = []
    for r in rs:
        out.append(dict(vaca=str(r["BRINCO"]).strip(), lac=r["LACTAÇÃO"], seca=d(r["DATA SECAGEM"]),
                        ccs_seca=r["CCS SECAGEM"], benz=r["BENZAFORT"] == "Benzafort",
                        bisnaga=str(r["BISNAGA"]).strip().upper(), selante=r["SELANTE"],
                        parto_plan=d(r["DATA PARTO"]), p1=r["CCS PARTO 1"], p2=r["CCS PARTO 2"],
                        parto_texto=isinstance(r["DATA PARTO"], str)))
    return out


def le_base():
    """Todos os Relatórios 2.2 (dados/apcbrh_2025 + dados/apcbrh), por vaca, em ordem de data."""
    sys.path.insert(0, os.path.dirname(__file__))
    from processa_controles import le_relatorio
    reg = defaultdict(list)
    arqs = sorted(glob.glob("dados/apcbrh_2025/R22_*.xlsx")) + sorted(glob.glob("dados/apcbrh/R22_*.xlsx"))
    datas = []
    for a in arqs:
        c = le_relatorio(a)
        datas.append(c["data"])
        for x in c["rows"]:
            if x["ccs"] is None:
                continue
            reg[x["vaca"]].append(dict(vaca=x["vaca"], data=c["data"].isoformat(),
                                       parto=x["parto"].isoformat() if x["parto"] else "", ccs=x["ccs"]))
    for v in reg.values():
        v.sort(key=lambda x: x["data"])
    le_base.datas = sorted(datas)
    return reg


def inconsistencias(P, reg):
    dup = Counter((p["vaca"]) for p in P)
    pd = Counter(p["parto_plan"] for p in P)
    return dict(
        linhas=len(P),
        brincos_duplicados={v: n for v, n in dup.items() if n > 1},
        parto_texto=sum(p["parto_texto"] for p in P),
        parto_antes_ou_igual_secagem=sorted(p["vaca"] for p in P if p["parto_plan"] and p["parto_plan"] <= p["seca"]),
        datas_parto_distintas=len(pd),
        parto_mais_frequente=[(str(k), n) for k, n in pd.most_common(3)],
        sem_registro_na_base=sum(1 for p in P if p["vaca"] not in reg),
    )


def liga_base(P, reg):
    """Para cada secagem, 1º e 2º controle APCBRH após o parto real (se o 1º estiver na base)."""
    conf = dict(n=0, p1_igual=0, n2=0, p2_igual=0, p2_igual_c1_base=0, parto_plan_igual=0,
                n_seca=0, seca_igual_ult=0, seca_mesma_faixa=0)
    ini = date.fromisoformat(le_base.datas[0].isoformat())
    for p in P:
        p["b1"] = p["b2"] = p["parto_real"] = p["bseca"] = None
        rs = reg.get(p["vaca"])
        if not rs:
            continue
        ant = [x for x in rs if 0 <= (p["seca"] - date.fromisoformat(x["data"])).days <= 60]
        if ant and (p["seca"] - ini).days >= 0:
            p["bseca"] = sum(x["ccs"] for x in ant) / len(ant)
            conf["n_seca"] += 1
            conf["seca_igual_ult"] += round(ant[-1]["ccs"]) == p["ccs_seca"]
            conf["seca_mesma_faixa"] += (p["bseca"] >= LIM) == (p["ccs_seca"] >= LIM)
        pos = [x for x in rs if x["parto"] and date.fromisoformat(x["parto"]) > p["seca"]]
        if not pos:
            continue
        pr = date.fromisoformat(pos[0]["parto"])
        lac = [x for x in pos if x["parto"] == pos[0]["parto"]]
        c1 = date.fromisoformat(lac[0]["data"])
        p["parto_real"] = pr
        p["seco_dias"] = (pr - p["seca"]).days
        if not 20 <= p["seco_dias"] <= 120:
            conf["seco_fora"] = conf.get("seco_fora", 0) + 1
            continue  # parto não corresponde a esta secagem (mesmo critério da eficiência de secagem)
        if (c1 - pr).days > 45:
            continue  # 1º controle pós-parto anterior à nossa base
        p["b1"] = float(lac[0]["ccs"])
        p["b2"] = float(lac[1]["ccs"]) if len(lac) > 1 else None
        conf["n"] += 1
        conf["p1_igual"] += round(p["b1"]) == p["p1"]
        conf["parto_plan_igual"] += p["parto_plan"] == pr
        if p["b2"] is not None:
            conf["n2"] += 1
            conf["p2_igual"] += round(p["b2"]) == p["p2"]
        conf["p2_igual_c1_base"] += round(p["b1"]) == p["p2"]
    return conf


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def resumo(G, k1, k2, ks="ccs_seca"):
    g1 = [dict(g, ccs_seca=g[ks]) for g in G if g[k1] is not None and g[ks] is not None]
    g2 = [dict(g, ccs_seca=g[ks]) for g in G if g[k2] is not None and g[ks] is not None]
    inf = [g for g in g1 if g["ccs_seca"] >= LIM]
    san = [g for g in g1 if g["ccs_seca"] < LIM]
    inf2 = [g for g in g2 if g["ccs_seca"] >= LIM]
    san2 = [g for g in g2 if g["ccs_seca"] < LIM]
    return dict(
        n=len(g1), n2=len(g2),
        infectadas_seca=pct(len(inf), len(g1)),
        cura_c1=pct(sum(g[k1] < LIM for g in inf), len(inf)), n_inf=len(inf),
        ni_c1=pct(sum(g[k1] >= LIM for g in san), len(san)), n_san=len(san),
        cura_c2=pct(sum(g[k2] < LIM for g in inf2), len(inf2)), n_inf2=len(inf2),
        ni_c2=pct(sum(g[k2] >= LIM for g in san2), len(san2)), n_san2=len(san2),
        el_c1=pct(sum(g[k1] >= LIM for g in g1), len(g1)),
        el_c2=pct(sum(g[k2] >= LIM for g in g2), len(g2)),
        el_c1_ou_c2=pct(sum(g[k1] >= LIM or g[k2] >= LIM for g in g2), len(g2)),
        mediana_seca=st.median(g["ccs_seca"] for g in g1) if g1 else None,
        mediana_c1=st.median(g[k1] for g in g1) if g1 else None,
        mediana_c2=st.median(g[k2] for g in g2) if g2 else None,
    )


def tabelas(P, k1, k2, ks="ccs_seca"):
    grupos = {}
    for b in (True, False):
        nb = "Benzafort" if b else "Sem Benzafort"
        G = [p for p in P if p["benz"] == b]
        grupos[nb] = resumo(G, k1, k2, ks)
        grupos[nb + " | 1ª lactação"] = resumo([p for p in G if p["lac"] == 1], k1, k2, ks)
        grupos[nb + " | 2ª+ lactação"] = resumo([p for p in G if p["lac"] >= 2], k1, k2, ks)
    bis = {}
    for nome in sorted({p["bisnaga"] for p in P}):
        for b in (True, False):
            bis[f"{nome} + {'Benzafort' if b else 'sem Benzafort'}"] = resumo(
                [p for p in P if p["bisnaga"] == nome and p["benz"] == b], k1, k2, ks)
    return dict(grupos=grupos, bisnaga=bis)


def periodo(P):
    m = Counter((p["seca"].strftime("%Y-%m"), "Benzafort" if p["benz"] else "Sem") for p in P)
    return sorted([k[0], k[1], n] for k, n in m.items())


if __name__ == "__main__":
    P = le_planilha()
    reg = le_base()
    inc = inconsistencias(P, reg)
    conf = liga_base(P, reg)
    out = dict(arquivo=PLAN, inconsistencias=inc, conferencia_base=conf, periodo=periodo(P),
               fonte_planilha=tabelas(P, "p1", "p2"), fonte_apcbrh=tabelas(P, "b1", "b2"),
               fonte_apcbrh_total=tabelas(P, "b1", "b2", "bseca"), controles=[str(x) for x in le_base.datas])
    # mesmas vacas da análise APCBRH completa, classificadas pela CCS SECAGEM da planilha
    Q = [p for p in P if p["bseca"] is not None and p["b1"] is not None]
    out["mesmas_vacas"] = {nb: dict(apcbrh=resumo([p for p in Q if p["benz"] == b], "b1", "b2", "bseca"),
                                    planilha=resumo([p for p in Q if p["benz"] == b], "b1", "b2"),
                                    sadia_plan_inf_apcbrh=sum(p["ccs_seca"] < LIM <= p["bseca"] for p in Q if p["benz"] == b),
                                    inf_plan_sadia_apcbrh=sum(p["bseca"] < LIM <= p["ccs_seca"] for p in Q if p["benz"] == b))
                           for nb, b in (("Benzafort", True), ("Sem Benzafort", False))}
    with open("saida/secagem_benzafort.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(inc, ensure_ascii=False, default=str))
    print("conferência com a base:", conf)
    for fonte in ("fonte_planilha", "fonte_apcbrh", "fonte_apcbrh_total"):
        print("\n==", fonte)
        for bloco in ("grupos", "bisnaga"):
            for k, v in out[fonte][bloco].items():
                print(f"{k:42s} n={v['n']:3d} inf={v['infectadas_seca']} cura1={v['cura_c1']}({v['n_inf']}) "
                      f"NI1={v['ni_c1']}({v['n_san']}) cura2={v['cura_c2']}({v['n_inf2']}) NI2={v['ni_c2']}({v['n_san2']}) "
                      f"≥200 c1={v['el_c1']} c2={v['el_c2']} n2={v['n2']} med={v['mediana_seca']}/{v['mediana_c1']}/{v['mediana_c2']}")
