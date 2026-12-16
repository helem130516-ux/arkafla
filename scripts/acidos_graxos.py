"""Perfil de ácidos graxos do leite do tanque (relatórios "Resultado Análise Leite" da Castrolanda).

Lê todos os PDFs de dados/analise_tanque/, junta as análises de ácidos graxos (de novo, misto, pré-formado,
saturados, insaturados, mono e poli-insaturados, esteárico, oleico, palmítico) sem repetir (tipo, data, tanque)
e grava em dados/acidos_graxos.json.

Pedido da usuária em 16/12/2026: "sempre que tiver mudança no perfil de ácidos graxos, avisar".
Para cada data de análise nova (que ainda não estava no json), compara a média dos tanques daquela data com a
média das análises dos 30 dias anteriores e avisa quando:
  - de novo, misto, pré-formado, saturados ou insaturados mudam 15% ou mais;
  - a participação de de novo, misto ou pré-formado na soma dos três muda 3 pontos percentuais ou mais.

Uso: python3 scripts/acidos_graxos.py [--todas]   (--todas: reavalia todas as datas, não só as novas)
"""
import json
import os
import re
import subprocess
import sys
from datetime import date, timedelta

PASTA = "dados/analise_tanque"
JSON = "dados/acidos_graxos.json"
TIPOS = {"DE NOVO": "de_novo", "MISTO": "misto", "PRÉ FORMADO": "pre_formado", "SATURADOS": "saturados",
         "INSATURADOS": "insaturados", "MONOINSATURADOS": "mono", "POLINSATURADOS": "poli",
         "ÁCIDO ESTEÁRICO": "esteárico", "ÁCIDO OLEICO": "oleico", "ÁCIDO PALMITICO": "palmítico"}
NOME = {"de_novo": "de novo", "misto": "misto", "pre_formado": "pré-formado", "saturados": "saturados",
        "insaturados": "insaturados"}
LINHA = re.compile(r"^\s*(" + "|".join(sorted(map(re.escape, TIPOS), key=len, reverse=True)) +
                   r")\s+(\d{2})/(\d{2})/(\d{4})\s+(\d+)\s+([\d.,]+)\s*$")
PRINC = ["de_novo", "misto", "pre_formado", "saturados", "insaturados"]
LIM_REL, LIM_PP, JANELA = 0.15, 3.0, 30


def le_pdfs():
    reg = {}
    for f in sorted(os.listdir(PASTA)):
        if not f.lower().endswith(".pdf"):
            continue
        txt = subprocess.run(["pdftotext", "-layout", os.path.join(PASTA, f), "-"], capture_output=True,
                             text=True, check=True).stdout
        for ln in txt.splitlines():
            m = LINHA.match(ln)
            if m:
                tipo, d, mth, a, tq, v = m.groups()
                dia = f"{a}-{mth}-{d}"
                reg[(TIPOS[tipo], dia, int(tq))] = {"tipo": TIPOS[tipo], "data": dia, "tanque": int(tq),
                                                    "valor": float(v.replace(",", ".")), "fonte": f}
    return sorted(reg.values(), key=lambda r: (r["data"], r["tanque"], r["tipo"]))


def medias(regs):
    """{data: {tipo: média dos tanques}}"""
    acc = {}
    for r in regs:
        acc.setdefault(r["data"], {}).setdefault(r["tipo"], []).append(r["valor"])
    return {d: {t: sum(v) / len(v) for t, v in tt.items()} for d, tt in acc.items()}


def partic(m):
    s = sum(m.get(t, 0) for t in ("de_novo", "misto", "pre_formado"))
    return {t: 100 * m[t] / s for t in ("de_novo", "misto", "pre_formado") if t in m} if s else {}


def main():
    antigos = json.load(open(JSON)) if os.path.exists(JSON) else []
    vistos = {r["data"] for r in antigos}
    regs = le_pdfs()
    json.dump(regs, open(JSON, "w"), ensure_ascii=False, indent=1)
    med = medias(regs)
    datas = sorted(med)
    novas = datas if "--todas" in sys.argv else [d for d in datas if d not in vistos]
    print(f"{JSON}: {len(regs)} resultados, {len(datas)} datas ({datas[0]} a {datas[-1]}); novas: {len(novas)}")
    for d in novas:
        ini = (date.fromisoformat(d) - timedelta(days=JANELA)).isoformat()
        base = [med[x] for x in datas if ini <= x < d]
        if not base:
            print(f"  {d}: sem análises anteriores para comparar")
            continue
        ref = {t: sum(b[t] for b in base if t in b) / max(1, sum(1 for b in base if t in b)) for t in PRINC}
        atual = med[d]
        avisos = []
        for t in PRINC:
            if t in atual and ref.get(t):
                var = atual[t] / ref[t] - 1
                if abs(var) >= LIM_REL:
                    avisos.append(f"{NOME[t]} {atual[t]:.2f} ({var:+.0%} vs {ref[t]:.2f})")
        pa, pr = partic(atual), partic({t: ref[t] for t in ("de_novo", "misto", "pre_formado")})
        for t in pa:
            if t in pr and abs(pa[t] - pr[t]) >= LIM_PP:
                avisos.append(f"participação {NOME[t]} {pa[t]:.0f}% ({pa[t] - pr[t]:+.1f} p.p.)")
        tq = sorted({r["tanque"] for r in regs if r["data"] == d})
        print(f"  {d} (tanque {', '.join(map(str, tq))}; base {len(base)} datas): "
              + ("MUDANÇA – " + "; ".join(avisos) if avisos else "sem mudança relevante"))


if __name__ == "__main__":
    main()
