"""Aba fixa "Indicadores ordenha": as folhas Ind1–Ind6 (relatorios/equipes/*.html) dentro do painel.
Uso: src dst [pasta]  (padrão: relatorios/equipes). Cada folha entra como iframe (srcdoc), escalada à largura da tela,
com botão para imprimir. A aba fica logo depois de "Painel do mês".
"""
import glob
import html
import os
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
pasta = sys.argv[3] if len(sys.argv) > 3 else "relatorios/equipes"
s = open(src, encoding="utf-8").read()

folhas = {}
for f in sorted(glob.glob(os.path.join(pasta, "ARCAFLA_Ind*_*.html")), key=os.path.getmtime):
    n = int(re.search(r"_Ind(\d+)_", f).group(1))
    folhas[n] = f  # a mais recente de cada indicador
assert folhas, "nenhuma folha em " + pasta


def titulo(h):
    return re.search(r"<title>(.*?)</title>", h).group(1)


itens, nav = "", ""
for n in sorted(folhas):
    h = open(folhas[n], encoding="utf-8").read()
    t = titulo(h)
    nav += f'<a href="#ord-{n}" class="ordnav">{n}. {html.escape(t)}</a>'
    itens += (f'<div class="panel ordf" id="ord-{n}"><div class="ordh"><h2>Indicador {n} · {html.escape(t)}</h2>'
              f'<button class="ordp" data-n="{n}">Imprimir</button></div>'
              f'<div class="ordw"><iframe title="{html.escape(t)}" id="ordi-{n}" srcdoc="{html.escape(h, quote=True)}"></iframe></div></div>')


def rep(a, b, n=1):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, n)


rep('<button role="tab" data-tab="painel" aria-selected="true">Painel do mês</button>',
    '<button role="tab" data-tab="painel" aria-selected="true">Painel do mês</button>\n'
    '    <button role="tab" data-tab="ordenha" aria-selected="false">Indicadores ordenha</button>')
sec = f'''<section id="tab-ordenha" class="grid" hidden>
    <div class="panel"><h2>Indicadores para as equipes de ordenha</h2>
      <p class="note" style="margin:0 0 8px">Folhas para afixar na sala de ordenha: resultado atual, meta e evolução. Use "Imprimir" em cada folha (A4 deitado).</p>
      <div class="ordnavs">{nav}</div></div>
    {itens}
  </section>
'''
rep('<section id="tab-tanque"', sec + '<section id="tab-tanque"')
css = '''<style>
.ordnavs{display:flex;flex-wrap:wrap;gap:8px}
.ordnav{font-size:13px;padding:5px 10px;border:1px solid var(--line,#d5dbd5);border-radius:999px;text-decoration:none;color:inherit}
.ordh{display:flex;justify-content:space-between;align-items:center;gap:10px}
.ordp{font:inherit;font-size:13px;padding:5px 12px;border-radius:6px;border:1px solid var(--line,#d5dbd5);background:transparent;color:inherit;cursor:pointer}
.ordw{position:relative;width:100%;aspect-ratio:1123/794;overflow:hidden;background:#fff;border-radius:6px;margin-top:6px}
.ordw iframe{position:absolute;top:0;left:0;width:1123px;height:794px;border:0;transform-origin:0 0;background:#fff}
</style>
'''
rep('</head>', css + '</head>')
js = '''<script>
(function(){
  function fit(){ document.querySelectorAll('.ordw').forEach(w=>{ const f=w.querySelector('iframe'); if(!f) return;
    const k=w.clientWidth/1123; f.style.transform='scale('+k+')'; }); }
  window.addEventListener('resize', fit);
  document.querySelectorAll('[role=tab][data-tab=ordenha]').forEach(b=>b.addEventListener('click',()=>setTimeout(fit,30)));
  document.querySelectorAll('.ordp').forEach(b=>b.addEventListener('click',()=>{ const f=document.getElementById('ordi-'+b.dataset.n); try{ f.contentWindow.focus(); f.contentWindow.print(); }catch(e){} }));
  setTimeout(fit,50);
})();
</script>
'''
rep('</body>', js + '</body>')
open(dst, "w", encoding="utf-8").write(s)
print("ok", len(folhas), "folhas de ordenha")
