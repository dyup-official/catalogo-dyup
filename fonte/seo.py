# SEO local do site DYUP (12/12/2026).
# Lê o index.html já montado e grava:
#   paginas de busca local (loja-de-corrida-maringa.html, tenis-de-corrida-maringa.html, ...)
#   marcas/<marca>.html  (uma por marca com produtos com foto)
#   sitemap.xml e robots.txt
# Uso: python3 seo.py <pasta do site>   (o build.py chama sozinho, depois do feed.py)
# Regras: só produtos com foto (os que têm página em p/); nada de quantidade de pares nem códigos HC; nada inventado.
import json, os, re, sys, html, datetime, unicodedata

SITE = sys.argv[1] if len(sys.argv) > 1 else '..'
URL = 'https://dyup.com.br'
HOJE = datetime.date.today().isoformat()
e = html.escape

h = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
def var(nome):
    m = re.search(r'const ' + nome + r'\s*=\s*', h)
    return json.JSONDecoder().raw_decode(h, m.end())[0]
ITENS, LAY = var('ITENS'), var('LAYOUT')
ZAP = re.sub(r'\D', '', LAY.get('whatsapp', ''))
INSTA = LAY.get('instagram', '').lstrip('@')
FOTO = [i for i in ITENS if i.get('foto') and os.path.exists(os.path.join(SITE, 'p', i['pid'] + '.html'))]

def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()).strip('-')
def reais(v): return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def marca_bonita(m): return {'NEW BALANCE': 'New Balance', 'ASICS': 'ASICS', 'HOKA': 'HOKA'}.get(m, m.title())

LOJA = {
    "@context": "https://schema.org", "@type": "SportingGoodsStore", "@id": URL + "/#loja",
    "name": "DYUP", "url": URL + "/", "logo": URL + "/img/icone.png", "image": URL + "/img/icone.png",
    "description": "Loja de corrida e artigos esportivos em Maringá (PR): tênis de corrida, roupas de performance e artigos de tênis.",
    "telephone": "+55 44 99121-8494",
    "address": {"@type": "PostalAddress", "streetAddress": "Rua Cambira, 447 (complexo Flow Tennis Performance)",
                "addressLocality": "Maringá", "addressRegion": "PR", "postalCode": "87050-660", "addressCountry": "BR"},
    "areaServed": ["Maringá", "Sarandi", "Paiçandu", "Marialva"],
    "paymentAccepted": "Cartão de crédito, cartão de débito, Pix",
    "sameAs": [f"https://www.instagram.com/{INSTA}/"],
}

PAGINAS = [  # arquivo, título, h1, texto, filtro
    ('loja-de-corrida-maringa.html', 'Loja de Corrida em Maringá', 'Loja de corrida em Maringá',
     'A DYUP é uma loja especializada em corrida em Maringá (PR). Aqui você encontra tênis de corrida, roupas de performance, meias de compressão e acessórios das marcas que os corredores procuram, com atendimento especializado para escolher o tênis certo para o seu treino.',
     lambda i: (i['grupo'] == 'Tênis' and i.get('cat') in ('Corrida', 'Trail')) or i['grupo'] in ('Camisetas', 'Bermudas', 'Tops', 'Regatas', 'Meias', 'Calças', 'Saias', 'Bonés')),
    ('tenis-de-corrida-maringa.html', 'Tênis de Corrida em Maringá', 'Tênis de corrida em Maringá',
     'Tênis de corrida e trail das marcas HOKA, ASICS, Nike, New Balance e Adidas, à pronta-entrega na loja da DYUP em Maringá. Nossa equipe ajuda a escolher o modelo pelo tipo de treino, pisada e distância.',
     lambda i: i['grupo'] == 'Tênis' and i.get('cat') in ('Corrida', 'Trail', 'Treino')),
    ('artigos-de-tenis-maringa.html', 'Artigos de Tênis em Maringá: Tênis de Quadra', 'Artigos de tênis em Maringá',
     'Tênis de quadra para tênis e beach tennis na DYUP, loja que fica dentro do complexo Flow Tennis Performance, em Maringá (PR).',
     lambda i: i['grupo'] == 'Tênis' and i.get('cat') == 'Quadra'),
    ('roupas-esportivas-maringa.html', 'Roupas Esportivas e de Corrida em Maringá', 'Roupas esportivas em Maringá',
     'Camisetas, regatas, bermudas, tops, saias e calças de corrida e treino, além de meias e bonés, na loja da DYUP em Maringá (PR).',
     lambda i: i['grupo'] in ('Camisetas', 'Bermudas', 'Tops', 'Regatas', 'Calças', 'Saias', 'Moletons', 'Jaquetas', 'Meias', 'Bonés')),
]
MARCAS = sorted({i['marca'] for i in FOTO if i['marca']})
for m in MARCAS:
    PAGINAS.append((f'marcas/{slug(m)}.html', f'{marca_bonita(m)} em Maringá', f'{marca_bonita(m)} em Maringá',
                    f'Produtos {marca_bonita(m)} originais à venda na DYUP, loja de corrida e artigos esportivos em Maringá (PR).',
                    (lambda mm: lambda i: i['marca'] == mm)(m)))

def menu(raiz):
    fixos = ''.join(f'<a href="{raiz}{a}">{e(h1)}</a>' for a, _, h1, _, _ in PAGINAS[:4])
    marcas = ''.join(f'<a href="{raiz}marcas/{slug(m)}.html">{e(marca_bonita(m))}</a>' for m in MARCAS)
    return f'<nav class="ln"><div>{fixos}</div><div>{marcas}</div></nav>'

def pagina(arq, tit, h1, txt, filtro):
    raiz = '../' if '/' in arq else ''
    lista = sorted([i for i in FOTO if filtro(i)], key=lambda i: (i.get('ent', '') == '', i['marca'], i['modelo']))
    if not lista: return False
    cards = ''.join(
        f'<a class="c" href="{raiz}p/{i["pid"]}.html"><img src="{raiz}{i["foto"]}" alt="{e(i["marca"] + " " + i["modelo"] + " " + i.get("cor", "").title())}" loading="lazy">'
        f'<span class="m">{e(i["marca"])}</span><b>{e(i["modelo"])}</b><span class="cor">{e(i.get("cor", "").title())}</span>'
        f'<span class="p">{reais(i["preco"])}</span></a>' for i in lista)
    ld = [LOJA, {"@context": "https://schema.org", "@type": "CollectionPage", "name": tit, "url": f"{URL}/{arq}",
                 "about": {"@id": URL + "/#loja"},
                 "mainEntity": {"@type": "ItemList", "itemListElement": [
                     {"@type": "ListItem", "position": n + 1, "url": f"{URL}/p/{i['pid']}.html", "name": f"{i['marca']} {i['modelo']}"} for n, i in enumerate(lista)]}}]
    desc = f'{txt[:150].rsplit(" ", 1)[0]}…' if len(txt) > 155 else txt
    pg = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(tit)} | DYUP</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{URL}/{arq}"><link rel="icon" href="{raiz}img/icone.png">
<meta property="og:type" content="website"><meta property="og:title" content="{e(tit)} | DYUP"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{URL}/{arq}"><meta property="og:image" content="{URL}/{lista[0].get('zoom') or lista[0]['foto']}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c')}</script>
<style>
body{{margin:0;background:#F8F7F2;color:#101820;font:15px/1.5 Inter,system-ui,-apple-system,sans-serif}}
header{{background:#101820;padding:14px;text-align:center}}header img{{height:40px}}
main{{max-width:1180px;margin:0 auto;padding:18px}}h1{{font-size:28px;margin:8px 0}}.intro{{max-width:760px;color:#3a4048}}
.bts{{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 22px}}.bts a{{padding:11px 14px;border-radius:8px;font-weight:700;text-decoration:none;color:#101820;border:1px solid #101820}}.bts a.zap{{background:#D0DF00;border-color:#D0DF00}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px}}
.c{{background:#fff;border-radius:10px;padding:10px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:2px}}
.c img{{width:100%;aspect-ratio:1;object-fit:contain;background:#F8F7F2;border-radius:8px;margin-bottom:6px}}
.c .m{{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#5b6167}}.c .cor{{font-size:13px;color:#5b6167}}.c .p{{font-weight:700;margin-top:4px}}
.ln{{margin:30px 0 0;border-top:1px solid #dedcd4;padding-top:16px}}.ln div{{display:flex;flex-wrap:wrap;gap:8px 16px;margin-bottom:10px}}.ln a{{color:#101820}}
footer{{text-align:center;color:#5b6167;font-size:13px;padding:24px}}footer a{{color:inherit}}
</style></head><body>
<header><a href="{raiz}./"><img src="{raiz}img/logo-volt.png" alt="DYUP"></a></header>
<main><h1>{e(h1)}</h1><p class="intro">{e(txt)}</p>
<p class="intro">Loja física na Rua Cambira, 447, Zona 08, Maringá (PR), dentro do complexo Flow Tennis Performance. Até 10x no cartão, desconto no Pix e entrega grátis em Maringá. Atendemos também Sarandi, Paiçandu, Marialva e região.</p>
<div class="bts"><a class="zap" href="https://wa.me/{ZAP}">Falar no WhatsApp</a><a href="{raiz}./">Ver o catálogo completo</a><a href="https://share.google/nZosb49XEzr8tWvHR">Como chegar</a></div>
<div class="g">{cards}</div>
{menu(raiz)}</main>
<footer>DYUP · Rua Cambira, 447 · Zona 08 · Maringá · PR · (44) 99121-8494 · <a href="{raiz}trocas.html">Trocas e devoluções</a></footer>
</body></html>
'''
    caminho = os.path.join(SITE, arq); os.makedirs(os.path.dirname(caminho), exist_ok=True)
    open(caminho, 'w', encoding='utf-8').write(pg)
    return True

feitas = [p[0] for p in PAGINAS if pagina(*p)]
MD = os.path.join(SITE, 'marcas')
for f in os.listdir(MD):
    if f.endswith('.html') and f'marcas/{f}' not in feitas: os.remove(os.path.join(MD, f))

urls = [URL + '/'] + [f'{URL}/{a}' for a in feitas] + [f"{URL}/p/{i['pid']}.html" for i in FOTO] + [URL + '/trocas.html']
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f'<url><loc>{u}</loc><lastmod>{HOJE}</lastmod></url>' for u in urls]
sm.append('</urlset>')
open(os.path.join(SITE, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
open(os.path.join(SITE, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nDisallow: /pedido.html\n\nSitemap: {URL}/sitemap.xml\n')

# rodapé das páginas de produto: links para as páginas de busca local
for i in FOTO:
    f = os.path.join(SITE, 'p', i['pid'] + '.html'); t = open(f, encoding='utf-8').read()
    if 'class="ln"' not in t:
        t = t.replace('<footer>', menu('../').replace('<nav class="ln">', '<nav class="ln" style="max-width:960px;margin:0 auto;padding:0 18px;line-height:2">') + '\n<footer>', 1)
        open(f, 'w', encoding='utf-8').write(t)
print(f'seo: {len(feitas)} páginas de busca local, {len(urls)} endereços no sitemap')
