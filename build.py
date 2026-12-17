#!/usr/bin/env python3
"""Gera a vitrine estática a partir de produtos.json.
Páginas: /index.html (todos), /marca/index.html (só Makis Fishing), /p/<slug>/index.html (produto)."""
import json, html, os, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://makisfishing.github.io"
ORDEM = ["mercadolivre", "shopee", "magalu", "tiktok", "site"]
NOMES = {"mercadolivre": "Mercado Livre", "shopee": "Shopee", "magalu": "Magalu", "tiktok": "TikTok Shop", "site": "Site Makis Fishing"}
MARCA = "Makis Fishing"

def brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def e(s):
    return html.escape(str(s), quote=True)

def head(titulo, desc, img, url, prefixo):
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(img)}"><meta property="og:url" content="{e(url)}"><meta property="og:type" content="website">
<meta name="theme-color" content="#0d1117">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefixo}assets/style.css"></head><body>
<header><div class="wrap"><a class="logo" href="{prefixo}">Makis <span>Fishing</span></a><span class="tag">Compre onde preferir</span></div></header>
<main class="wrap">"""

FOOT = """</main><footer>Você será levado ao anúncio oficial no marketplace escolhido.</footer></body></html>"""

def canais(p):
    return [(c, p["canais"][c]) for c in ORDEM if c in p.get("canais", {})]

def botoes(p):
    out = []
    for c, d in canais(p):
        de = f"<s>{brl(d['de'])}</s>" if d.get("de") else ""
        url = d["url"]
        if c == "site" and "utm_source=" not in url:
            url += ("&" if "?" in url else "?") + f"utm_source=vitrine&utm_medium=instagram&utm_campaign={p['slug']}"
        out.append(f'<a class="btn b-{c}" href="{e(url)}" target="_blank" rel="noopener" '
                   f'data-canal="{c}" data-sku="{e(p["sku"])}">{NOMES[c]}<span class="pr">{de}{brl(d["preco"])}</span></a>')
    return '<div class="btns">' + "".join(out) + "</div>"

def menor(p):
    return min(d["preco"] for _, d in canais(p))

def card(p, prefixo):
    selo = '<span class="selo">Marca própria</span><br>' if p["marca"] == MARCA else ""
    busca = e(f'{p["nome"]} {p["categoria"]} {p["destaque"]} {p["sku"]}'.lower())
    return f"""<article class="card" data-cat="{e(p['categoria'])}" data-busca="{busca}">
<a class="foto" href="{prefixo}p/{p['slug']}/"><img loading="lazy" src="{e(p['imagens'][0])}" alt="{e(p['nome'])}"></a>
<div class="info">{selo}<h2>{e(p['nome'])}</h2><p class="spec">{e(p['destaque'])}</p>
<p class="apartir">a partir de <b>{brl(menor(p))}</b></p>{botoes(p)}</div></article>"""

FILTRO_JS = """<script>
(()=>{const q=document.getElementById('q'),cs=[...document.querySelectorAll('.cats button')],cards=[...document.querySelectorAll('.card')],vz=document.getElementById('vazio');let cat='';
function f(){const t=q.value.trim().toLowerCase();let n=0;cards.forEach(c=>{const ok=(!cat||c.dataset.cat===cat)&&(!t||c.dataset.busca.includes(t));c.style.display=ok?'':'none';if(ok)n++});vz.style.display=n?'none':'block'}
q.addEventListener('input',f);cs.forEach(b=>b.onclick=()=>{cs.forEach(x=>x.classList.remove('on'));b.classList.add('on');cat=b.dataset.cat;f()});})();
</script>"""

def lista(prods, titulo, desc, url, prefixo, rodape=""):
    cats = sorted({p["categoria"] for p in prods})
    bts = '<button class="on" data-cat="">Todos</button>' + "".join(f'<button data-cat="{e(c)}">{e(c)}</button>' for c in cats)
    img = prods[0]["imagens"][0] if prods else ""
    corpo = (f'<div class="busca"><input id="q" type="search" placeholder="Buscar produto (ex.: Zaire, camisa, kit)" autocomplete="off"></div>'
             f'<nav class="cats">{bts}</nav><section class="grid">{"".join(card(p, prefixo) for p in prods)}</section>'
             f'<p id="vazio" class="vazio" style="display:none">Nenhum produto encontrado.</p>{rodape}{FILTRO_JS}')
    return head(titulo, desc, img, url, prefixo) + corpo + FOOT

def pagina_produto(p):
    pre = "../../"
    gal = "".join(f'<img src="{e(i)}" alt="{e(p["nome"])}">' for i in p["imagens"])
    corpo = (f'<a class="voltar" href="{pre}">← Ver todos os produtos</a>'
             f'<div class="galeria">{gal}</div><div class="card"><div class="info">'
             f'{"<span class=selo>Marca própria</span><br>" if p["marca"]==MARCA else ""}'
             f'<h2>{e(p["nome"])}</h2><p class="spec">{e(p["destaque"])}</p>'
             f'<p class="apartir">a partir de <b>{brl(menor(p))}</b></p>{botoes(p)}</div></div>')
    desc = f'{p["destaque"]} — a partir de {brl(menor(p))}. Compre no marketplace que preferir.'
    return head(f'{p["nome"]} | Makis Fishing', desc, p["imagens"][0], f'{SITE}/p/{p["slug"]}/', pre) + corpo + FOOT

def main():
    dados = json.load(open(os.path.join(BASE, "produtos.json"), encoding="utf-8"))
    prods = [p for p in dados["produtos"] if canais(p)]
    w = lambda rel, s: (os.makedirs(os.path.dirname(os.path.join(BASE, rel)) or BASE, exist_ok=True),
                        open(os.path.join(BASE, rel), "w", encoding="utf-8").write(s))
    w("index.html", lista(prods, "Makis Fishing | Vitrine de pesca", "Camisas, carretilhas, varas, molinetes e kits. Compre no Mercado Livre, Shopee, Magalu ou TikTok Shop.", SITE + "/", ""))
    marca = [p for p in prods if p["marca"] == MARCA]
    w("marca/index.html", lista(marca, "Makis Fishing | Linha oficial", "Produtos da marca Makis Fishing.", SITE + "/marca/", "../",
                                '<a class="mais" href="../">Ver mais produtos de pesca →</a>'))
    if os.path.isdir(os.path.join(BASE, "p")):
        shutil.rmtree(os.path.join(BASE, "p"))
    for p in prods:
        w(f"p/{p['slug']}/index.html", pagina_produto(p))
    print(f"{len(prods)} produtos, {len(marca)} da marca")

if __name__ == "__main__":
    main()
