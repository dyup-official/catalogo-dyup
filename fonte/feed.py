# Arquivo de produtos para Google (aba Shopping, listagens grátis) e catálogo do Instagram/Facebook (09/12/2026).
# Lê o index.html já montado e grava:
#   feed-google.xml  (RSS 2.0 com g:, aceito pelo Google Merchant Center e pelo Gerenciador de Comércio da Meta)
#   p/<pid>.html     (página própria de cada produto, com preço e dados estruturados, para o link do anúncio)
# Uso: python3 feed.py <pasta do site>   (o build.py chama sozinho no fim)
# Regras: só produtos com foto; um item por tamanho (item_group_id = produto); sem quantidade de pares e sem códigos HC.
import json, os, re, sys, html, hashlib
from urllib.parse import quote
from xml.sax.saxutils import escape as x

SITE = sys.argv[1] if len(sys.argv) > 1 else '..'
URL = 'https://dyup.com.br'
EAN_F = os.environ.get('EANS', '/mnt/project-files/catalogo/mercado-livre/eans.json')

h = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
def var(nome):
    m = re.search(r'const ' + nome + r'\s*=\s*', h)
    return json.JSONDecoder().raw_decode(h, m.end())[0]
ITENS, DESCR, LAY = var('ITENS'), var('DESCR'), var('LAYOUT')
ZAP = re.sub(r'\D', '', LAY.get('whatsapp', ''))

# EAN por referência + tamanho (planilha do Linx); sem EAN o item vai sem gtin (identifier_exists = no)
EAN = {}
if os.path.exists(EAN_F):
    for e in json.load(open(EAN_F)):
        if e.get('ean') and re.fullmatch(r'\d{8,14}', e['ean']): EAN[(e['ref'], str(e['tam']))] = e['ean']

CATG = {'Tênis': 'Apparel & Accessories > Shoes', 'Meias': 'Apparel & Accessories > Clothing > Underwear & Socks > Socks',
        'Bonés': 'Apparel & Accessories > Clothing Accessories > Hats', 'Bolsas': 'Apparel & Accessories > Handbags, Wallets & Cases',
        'Bolas': 'Sporting Goods > Athletics > Tennis > Tennis Balls',
        'Cuecas': 'Apparel & Accessories > Clothing > Underwear & Socks > Underwear'}
ROUPA = {'Camisetas', 'Bermudas', 'Tops', 'Regatas', 'Calças', 'Saias', 'Moletons', 'Jaquetas'}
def categoria(i):
    if i['grupo'] in CATG: return CATG[i['grupo']]
    if i['grupo'] in ROUPA: return 'Apparel & Accessories > Clothing'
    return ''
def genero(i):  # só quando o próprio nome diz; nada de chute
    t = ' ' + (i['modelo'] + ' ' + i.get('cor', '')).upper() + ' '
    if re.search(r'\b(FEM|FEMININ[OA]|WOMEN|WMNS)\b', t): return 'female'
    if re.search(r'\b(MASC|MASCULIN[OA]|MEN)\b', t): return 'male'
    return ''
def brl(v): return f'{v:.2f} BRL'
def reais(v): return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def parc(v):
    n = min(10, int((v + 0.001) // 69.9))
    return f'ou {n}x de {reais(round(v / n, 2))} sem juros' if n >= 2 else ''
def nome(i): return f"{i['marca']} {i['modelo']}".strip()
def titulo(i): return f"{nome(i)} {i['cor'].title()}".strip() if i.get('cor') else nome(i)
def texto(i):
    d = DESCR.get(i.get('mk'), {})
    if d.get('descricao'):
        t = d['descricao'] + (f" Indicado para: {d['indicado']}." if d.get('indicado') else '')
    else:
        t = f"{titulo(i)}, {i['grupo'].lower()} {i['marca']}."
    return t + ' Produto novo, original, da loja DYUP em Maringá (PR).'
def fotos(i):
    # caminhos com espaço (ref do Linx com espaço, ex.: "753107 010100") viram %20 para URL válida
    if i.get('fotos'): return [g.replace(' ', '%20') for _, g in i['fotos']]
    return [(i.get('zoom') or i['foto']).replace(' ', '%20')]
def periodo(i):
    return f"{i.get('ent', '2026-12-09')}T00:00-03:00/{i['ate']}T23:59-03:00" if i.get('ate') else ''

def curto(pid, n):  # o Google aceita id de até 50 caracteres
    return pid if len(pid) <= n else pid[:n - 7] + '-' + hashlib.md5(pid.encode()).hexdigest()[:6]

com_foto = [i for i in ITENS if i.get('foto')]
itens = []
for i in com_foto:
    cheio = i.get('de') or i['preco']
    for t in i['tam']:
        gt = next((EAN[(r, t)] for r in i['refs'] if (r, t) in EAN), '')
        c = [('g:id', (lambda tt: f"{curto(i['pid'], 49 - len(tt))}-{tt}")(re.sub(r'[^0-9A-Za-z]+', '', t) or 'u')), ('g:item_group_id', curto(i['pid'], 50)),
             ('g:title', titulo(i)), ('g:description', texto(i)), ('g:link', f"{URL}/p/{i['pid']}.html"),
             ('g:image_link', f"{URL}/{fotos(i)[0]}")]
        c += [('g:additional_image_link', f"{URL}/{f}") for f in fotos(i)[1:10]]
        c += [('g:availability', 'in_stock'), ('g:price', brl(cheio))]
        if i.get('de'):
            c.append(('g:sale_price', brl(i['preco'])))
            if periodo(i): c.append(('g:sale_price_effective_date', periodo(i)))
        c += [('g:brand', i['marca']), ('g:condition', 'new'), ('g:size', t), ('g:color', i.get('cor', '').title())]
        c.append(('g:gtin', gt) if gt else ('g:identifier_exists', 'no'))
        c.append(('g:mpn', i['refs'][0]))
        if categoria(i): c.append(('g:google_product_category', categoria(i)))
        c.append(('g:product_type', ' > '.join(v for v in (i['grupo'], i.get('cat') if i.get('cat') != i['grupo'] else '') if v)))
        c.append(('g:age_group', 'kids' if i.get('cat') == 'Infantil' else 'adult'))
        if genero(i): c.append(('g:gender', genero(i)))
        if i['grupo'] == 'Tênis': c.append(('g:size_system', 'BR'))
        itens.append(c)

xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">', '<channel>',
       '<title>DYUP</title>', f'<link>{URL}</link>', '<description>Tênis, roupas e acessórios esportivos da DYUP, Maringá (PR)</description>']
for c in itens:
    xml.append('<item>' + ''.join(f'<{k}>{x(str(v))}</{k}>' for k, v in c if v != '') + '</item>')
xml += ['</channel>', '</rss>']
open(os.path.join(SITE, 'feed-google.xml'), 'w', encoding='utf-8').write('\n'.join(xml) + '\n')

# páginas dos produtos (todas as que têm foto; as antigas de produto que saiu são apagadas)
P = os.path.join(SITE, 'p'); os.makedirs(P, exist_ok=True)
vivos = set()
for i in com_foto:
    e = html.escape
    preco = f'<s>{reais(i["de"])}</s> <b>{reais(i["preco"])}</b> <span class="pct">-{i["pct"]}%</span>' if i.get('de') else f'<b>{reais(i["preco"])}</b>'
    ld = {"@context": "https://schema.org", "@type": "ProductGroup", "name": titulo(i), "brand": {"@type": "Brand", "name": i['marca']},
          "description": texto(i), "image": [f"{URL}/{f}" for f in fotos(i)], "productGroupID": i['pid'], "variesBy": ["https://schema.org/size"],
          "hasVariant": [{"@type": "Product", "name": f"{titulo(i)} {t}", "size": t, "sku": f"{i['pid']}-{t}",
                          **({"gtin": g} if (g := next((EAN[(r, t)] for r in i['refs'] if (r, t) in EAN), '')) else {}),
                          "offers": {"@type": "Offer", "url": f"{URL}/p/{i['pid']}.html", "priceCurrency": "BRL", "price": f"{i['preco']:.2f}",
                                     "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                                     **({"priceValidUntil": i['ate']} if i.get('ate') else {})}} for t in i['tam']]}
    msg = f"Olá! Tenho interesse no {titulo(i)} ({reais(i['preco'])}). Tamanho: "
    pg = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo(i))} | DYUP</title>
<meta name="description" content="{e(texto(i))}">
<link rel="canonical" href="{URL}/p/{i['pid']}.html"><link rel="icon" href="../img/icone.png">
<meta property="og:type" content="product"><meta property="og:title" content="{e(titulo(i))}">
<meta property="og:description" content="{e(reais(i['preco']) + ' · ' + parc(i['preco']))}"><meta property="og:image" content="{URL}/{fotos(i)[0]}">
<meta property="og:url" content="{URL}/p/{i['pid']}.html"><meta property="product:price:amount" content="{i['preco']:.2f}"><meta property="product:price:currency" content="BRL">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c')}</script>
<style>
body{{margin:0;background:#F8F7F2;color:#101820;font:15px/1.45 Inter,system-ui,-apple-system,sans-serif}}
header{{background:#101820;padding:14px;text-align:center}}header img{{height:40px}}
main{{max-width:960px;margin:0 auto;padding:18px;display:grid;grid-template-columns:1fr 1fr;gap:28px}}
.fotos img{{width:100%;background:#fff;border-radius:10px;display:block;margin-bottom:10px}}
.marca{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#5b6167}}h1{{font-size:26px;margin:4px 0 2px}}
.cor{{color:#5b6167;margin:0 0 14px}}.preco{{font-size:24px}}.preco s{{font-size:16px;color:#8a8f94}}.pct{{background:#D0DF00;font-size:13px;font-weight:700;padding:3px 7px;border-radius:5px;vertical-align:middle}}
.parc{{color:#5b6167;margin:2px 0 16px}}.tams{{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 18px}}.tams span{{border:1px solid #c9ccce;border-radius:6px;padding:8px 12px;min-width:20px;text-align:center}}
a.bt{{display:block;text-align:center;padding:14px;border-radius:8px;font-weight:700;text-decoration:none;margin-bottom:10px}}
a.zap{{background:#D0DF00;color:#101820}}a.cat{{border:1px solid #101820;color:#101820}}p.txt{{margin-top:18px}}
footer{{text-align:center;color:#5b6167;font-size:13px;padding:24px}}
@media(max-width:720px){{main{{grid-template-columns:1fr;gap:14px}}.fotos{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:8px}}.fotos img{{flex:0 0 88%;scroll-snap-align:center;margin:0}}}}
</style></head><body>
<header><a href="../"><img src="../img/logo-volt.png" alt="DYUP"></a></header>
<main><div class="fotos">{''.join(f'<img src="../{f}" alt="{e(titulo(i))}" loading="lazy">' for f in fotos(i))}</div>
<div><div class="marca">{e(i['marca'])}</div><h1>{e(i['modelo'])}</h1><p class="cor">{e(i.get('cor', '').title())}</p>
<div class="preco">{preco}</div><div class="parc">{e(parc(i['preco']))}</div>
<div class="marca">Tamanhos disponíveis</div><div class="tams">{''.join(f'<span>{e(t)}</span>' for t in i['tam'])}</div>
<a class="bt zap" href="https://wa.me/{ZAP}?text={quote(msg)}">Comprar pelo WhatsApp</a>
<a class="bt cat" href="../#p/{i['pid']}">Ver no catálogo e montar pedido</a>
<p class="txt">{e(texto(i))}</p></div></main>
<footer>DYUP · Rua Cambira, 447 · Maringá · PR · <a href="../trocas.html" style="color:inherit">Trocas e devoluções</a></footer>
</body></html>
'''
    open(os.path.join(P, i['pid'] + '.html'), 'w', encoding='utf-8').write(pg)
    vivos.add(i['pid'] + '.html')
for f in os.listdir(P):
    if f.endswith('.html') and f not in vivos: os.remove(os.path.join(P, f))
print(f'feed: {len(itens)} itens ({len(com_foto)} produtos com foto), {sum(1 for c in itens if any(k == "g:gtin" for k, _ in c))} com EAN')
