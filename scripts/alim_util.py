"""Ajustes comuns do consumo por lote (dados/alimentacao.json).

Lote 7 + lote 10 (hospital): a sobra dos dois é pesada junto e lançada no lote 7 do OneFeed (informação da usuária
em 09/12/2026). Por isso o consumo do lote 7 é calculado com os dois lotes juntos:
  consumo (MN e MS) = soma do consumo dos dois lotes ÷ vacas dos dois;
  sobra (%)         = sobra lançada ÷ (fornecido do 7 + fornecido do 10).
O lote 10 fica com o mesmo valor conjunto (não dá para separar a sobra de cada um).
"""
JUNTOS = {"7": ("7", "10"), "10": ("7", "10")}


def lote(dia, lt):
    """Valores do lote lt num dia de alimentacao.json ({lote: {...}}), já com o ajuste 7 + 10.
    Devolve {ms, mn, sobra, vacas, sobra_pct, rum, ofeg} (rum/ofeg sempre do próprio lote)."""
    lt = str(lt)
    proprio = dia.get(lt, {})
    out = dict(proprio)
    grupo = [g for g in JUNTOS.get(lt, (lt,)) if dia.get(g, {}).get("vacas")]
    if len(grupo) > 1 and all("mn" in dia[g] and "ms" in dia[g] for g in grupo):
        vacas = sum(dia[g]["vacas"] for g in grupo)
        out["ms"] = sum(dia[g]["ms"] * dia[g]["vacas"] for g in grupo) / vacas
        out["mn"] = sum(dia[g]["mn"] * dia[g]["vacas"] for g in grupo) / vacas
        out["sobra"] = sum(dia[g].get("sobra") or 0 for g in grupo)
        out["vacas_conjunto"] = vacas
    v = out
    vac = v.get("vacas_conjunto") or v.get("vacas")
    if v.get("sobra") is not None and v.get("mn") is not None and vac:
        forn = v["mn"] * vac + v["sobra"]
        out["sobra_pct"] = v["sobra"] / forn if forn > 0 else None
        out["fornecido"] = forn
    return out
