import json,base64,re,sys,glob,os,shutil
# Gera o site do catálogo (GitHub Pages) na pasta SITE: index.html, pedido.html, fotos/ e img/
SITE=os.environ.get('SITE','site')
os.makedirs(os.path.join(SITE,'fotos','grande'),exist_ok=True); os.makedirs(os.path.join(SITE,'img'),exist_ok=True)
from hc import HC,NOMES
CORES=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cores.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cores.json")) else {}
A=os.path.dirname(glob.glob('/root/.claude/skills/**/dyup-posts/assets/logo-volt.png',recursive=True)[0])
raw=json.load(open('raw.json'))
DATA_SALDO=sys.argv[1]
MOD=[ # (marca, prefixo na descrição, nome, categoria)
("ASICS","GEL NIMBUS 27 TR","Gel-Nimbus 27 TR","Corrida"),
("ASICS","GEL NIMBUS 27 LUXE","Gel-Nimbus 27 Luxe","Corrida"),
("ASICS","NIMBUS 28","Gel-Nimbus 28","Corrida"),
("ASICS","SOLUTION SPEED FF 4 CLAY","Solution Speed FF 4 Clay","Quadra"),
("ASICS","SOLUTION SPEED FF 4","Solution Speed FF 4","Quadra"),
("ASICS","SOLUTION SPEED FF 3 CLAY","Solution Speed FF 3 Clay","Quadra"),
("ASICS","NETBURNER BALLISTIC FF 4","Netburner Ballistic FF 4","Quadra"),
("ASICS","SONICBLAST","Sonicblast","Corrida"),
("ASICS","GEL-CUMULUS 28","Gel-Cumulus 28","Corrida"),
("ASICS","NOVABLAST 6","Novablast 6","Corrida"),
("ASICS","S4+ YOGIRI","S4+ Yogiri","Corrida"),
("ASICS","SUPERBLAST 3","Superblast 3","Corrida"),
("ASICS","GEL-RESOLUTION X CLAY","Gel-Resolution X Clay","Quadra"),
("ASICS","RESOLUTION X","Gel-Resolution X","Quadra"),
("ASICS","GEL-CHALLENGER 15 CLAY","Gel-Challenger 15 Clay","Quadra"),
("ASICS","COURT FF 3 CLAY","Court FF 3 Clay","Quadra"),
("ASICS","GAME FF CLAY/OC","Game FF Clay/OC","Quadra"),
("ASICS","GEL GAME 9 GS","Gel-Game 9 GS","Infantil"),
("ASICS","GEL-GAME GS","Gel-Game GS","Infantil"),
("ASICS","UPCOURT 6 GS","Upcourt 6 GS","Infantil"),
("HOKA","SKYFLOW","Skyflow","Corrida"),
("HOKA","CLIFTON 10","Clifton 10","Corrida"),
("HOKA","CLIFTON PRO","Clifton Pro","Corrida"),
("HOKA","MACH7","Mach 7","Corrida"),
("HOKA","CIELO X1 3.0","Cielo X1 3.0","Corrida"),
("HOKA","SPEEDGOAT 7","Speedgoat 7","Trail"),
("NIKE","INITIATOR","Initiator","Casual"),
("NIKE","FREE METCON 6","Free Metcon 6","Treino"),
("NIKE","COURT LITE 4 CLY","Court Lite 4 Clay","Quadra"),
("NIKE","VOMERO 18","Vomero 18","Corrida"),
("NIKE","VOMERO PLUS","Vomero Plus","Corrida"),
("NIKE","AIR WINFLO 12","Air Winflo 12","Corrida"),
("NEW BALANCE","INFINION 1080 V15","1080 v15","Corrida"),
("NEW BALANCE","1080 V15 INFINION","1080 v15","Corrida"),
("NEW BALANCE","INFINION SUPERCOMP REBEL","SuperComp Rebel","Corrida"),
("NEW BALANCE","FUELCELL REBEL V5","FuelCell Rebel v5","Corrida"),
("NEW BALANCE","REBEL V5","FuelCell Rebel v5","Corrida"),
("NEW BALANCE","FRESH FOAM X KAIHA ROAD V2","Fresh Foam X Kaiha Road v2","Corrida"),
("NEW BALANCE","KAIHA ROAD V2","Fresh Foam X Kaiha Road v2","Corrida"),
("NEW BALANCE","530","530","Casual"),
("NEW BALANCE","FRESH FOAM X 1080 V14","Fresh Foam X 1080 v14","Corrida"),
("NEW BALANCE","FRESH FOAM X MORE V6","Fresh Foam X More v6","Corrida"),
("NEW BALANCE","FRESH FOAM ELLIPSE","Fresh Foam Ellipse","Corrida"),
]
AQUI=os.path.dirname(os.path.abspath(__file__))
EXC=set(l.split('#')[0].strip() for f in (os.environ.get('EXCLUIR',os.path.join(AQUI,'excluir.txt')),os.path.join(AQUI,'excluir-revisao.txt'),os.path.join(AQUI,'ocultar.txt')) if os.path.exists(f)
        for l in open(f) if l.split('#')[0].strip())  # excluir.txt fixo + o que a planilha de revisão marcou
import unicodedata
def slugify(s): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()).strip('-')
def emb(f,ref):  # foto leve para o site: 640 px, JPEG 82, em fotos/REF.jpg
  from PIL import Image
  dst=os.path.join(SITE,'fotos',ref+'.jpg')
  if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(f):
    im=Image.open(f).convert('RGB'); im.thumbnail((640,640)); im.save(dst,'JPEG',quality=82,optimize=True)
  g=os.path.join(SITE,'fotos','grande',ref+'.jpg')  # foto grande para a janela de ampliar: 1000 px
  if not os.path.exists(g) or os.path.getmtime(g)<os.path.getmtime(f):
    im=Image.open(f).convert('RGB'); im.thumbnail((1000,1000)); im.save(g,'JPEG',quality=85,optimize=True)
  return 'fotos/'+ref+'.jpg'
itens={};falhas=[]
MARCAS=['NEW BALANCE','ASICS','HOKA','NIKE','ADIDAS','MIZUNO','OLYMPIKUS','WILSON','HEAD','BABOLAT','YONEX','UNDER ARMOUR','PUMA','FILA','DYUP',
  'LACOSTE','COMPRESSPORT','LURK','LIVE','SODERLING']
APELIDO={'NB':'NEW BALANCE','NIKÉ':'NIKE','COMPRESS':'COMPRESSPORT'}
def titulo(s):  # Title Case, mas códigos com número (3PR, 5IN, V4) ficam como estão
  return ' '.join(w if any(c.isdigit() for c in w) else w.capitalize() for w in s.split())
for g in raw:
  if g['ref'] in EXC: continue
  gr=g.get('grupo','Tênis')
  if gr!='Tênis':
    # roupas e acessórios: a marca aparece na descrição (às vezes depois de POLO ou DE ...), o resto vira o nome
    pal=[APELIDO.get(w,w) for w in g['desc'].split()]
    d=' '.join(pal); marca=''
    for m in MARCAS:
      i=(' '+d+' ').find(' '+m+' ')
      if i>=0: marca=m; d=(d[:i]+d[i+len(m):]).strip(); break
    d=d.replace(' NEW BALANCE ',' ').strip(' -.')
    if d.startswith('DE '): d=d[3:]
    if d.startswith('FEM. '): d='FEM '+d[5:]
    nome=titulo(d) or gr
    it=itens.setdefault((gr,marca,nome,g['preco']),{"grupo":gr,"marca":marca,"modelo":nome,"cat":gr,"cor":"","refs":[],"preco":g['preco'],"tam":{}})
    if g['ref'] and g['ref'] not in it['refs']: it['refs'].append(g['ref'])
    for t,q in g['tam'].items(): it['tam'][t]=it['tam'].get(t,0)+q
    continue
  d=g['desc']
  if d.startswith('NB '): d='NEW BALANCE '+d[3:]
  marca=next(m for m in ['NEW BALANCE','ASICS','HOKA','NIKE'] if d.startswith(m))
  resto=d[len(marca):].strip()
  hit=None
  for m,p,n,c in MOD:
    if m==marca and (resto==p or resto.startswith(p+' ') or resto.startswith(p+'/')): hit=(p,n,c);break
  if not hit: falhas.append(d);continue
  cor=resto[len(hit[0]):].strip(' -/')
  cor=re.sub(r'\s*/\s*',' / ',cor).replace('ESCU RO','ESCURO')
  # cor informada pela loja quando o Linx não traz (fonte/cores.json {ref: cor})
  if not cor: cor=CORES.get(g['ref'],'')
  # HOKA Cielo vem com uma referência por tamanho: junta no mesmo item
  ref=g['ref']; key=(marca,hit[1],cor,g['preco'])
  it=itens.setdefault(key,{"grupo":"Tênis","marca":marca,"modelo":hit[1],"cat":hit[2],"cor":cor or "",
     "refs":[], "preco":g['preco'],"tam":{}})
  it['refs'].append(ref)
  for t,q in g['tam'].items(): it['tam'][t]=it['tam'].get(t,0)+q
if falhas: print("SEM MODELO:",falhas,file=sys.stderr); sys.exit(1)
L=[]
for it in itens.values():
  ORD_L=['PP','P','P/M','M','M/G','G','G/GG','GG','XG','XGG','EG','EGG','EXG','T2','T3','T4','Único']
  def ordt(t):
    m=re.match(r'\d+(?:[.,]\d+)?',t)
    return (0,float(m.group().replace(',','.')),t) if m else (1,ORD_L.index(t) if t in ORD_L else 99,t)
  it['tam']=dict(sorted(it['tam'].items(),key=lambda kv:ordt(kv[0])))
  it['pares']=sum(it['tam'].values())
  it['hc']=HC.get(it['modelo'],([],''))[0]
  # fotos padronizadas do projeto, se existirem; senão usa as que já estão publicadas no site
  FOT=os.environ.get('FOTOS','/mnt/project-files/catalogo/fotos-padrao')
  it['foto']=next((emb(os.path.join(FOT,r+'.jpg'),r) for r in it['refs'] if os.path.exists(os.path.join(FOT,r+'.jpg'))),'') \
    or next(('fotos/'+r+'.jpg' for r in it['refs'] if os.path.exists(os.path.join(SITE,'fotos',r+'.jpg'))),'')
  it['zoom']=(lambda g: g if os.path.exists(os.path.join(SITE,g)) else it['foto'])(it['foto'].replace('fotos/','fotos/grande/')) if it['foto'] else ''
  # fotos extras do mesmo produto (REF_2.jpg, REF_3.jpg ...) para a galeria da página do produto
  it['fotos']=[[it['foto'],it['zoom']]] if it['foto'] else []
  base=next((r for r in it['refs'] if os.path.exists(os.path.join(FOT,r+'.jpg'))),None)
  for n in range(2,7):
    if base and os.path.exists(os.path.join(FOT,f'{base}_{n}.jpg')):
      p=emb(os.path.join(FOT,f'{base}_{n}.jpg'),f'{base}_{n}'); it['fotos'].append([p,p.replace('fotos/','fotos/grande/')])
  if len(it['fotos'])<2: it.pop('fotos')
  it['mk']=slugify(it['marca']+' '+it['modelo'])
  if not it['foto']: print('SEM FOTO:',it['marca'],it['modelo'],it['cor'],it['refs'],file=sys.stderr)
  if it['cat']=='Corrida' and not it['hc'] and it['modelo'] not in ('Speedgoat 7',): print('SEM HC:',it['modelo'],file=sys.stderr)
  it['tam']=list(it['tam'])  # sem quantidade: o catálogo vai para clientes
  it.pop('pares')
  L.append(it)
# data em que cada referência apareceu pela primeira vez no estoque (para ordenar por "Mais novos")
ENT_F=os.path.join(AQUI,'entrada.json'); ENT=json.load(open(ENT_F)) if os.path.exists(ENT_F) else {}
d,m,a=DATA_SALDO.split('/'); HOJE=f'{a}-{m}-{d}'
for it in L:
  for r in it['refs']: ENT.setdefault(r,HOJE)
  it['ent']=min((ENT[r] for r in it['refs']),default=HOJE)
json.dump(dict(sorted(ENT.items())),open(ENT_F,'w'),indent=0,ensure_ascii=False)
L.sort(key=lambda i:(i['grupo']!='Tênis',i['grupo'],i['marca'],i['modelo'],i['cor']))
# link próprio de cada produto (#p/marca-modelo-cor); se repetir, acrescenta a referência
usados=set()
for it in L:
  p=slugify(' '.join(x for x in (it['marca'],it['modelo'],it['cor']) if x))
  if p in usados: p=p+'-'+slugify(it['refs'][0])
  usados.add(p); it['pid']=p
# ajustes do painel de produtos (fonte/produtos.json): {pid: {"destaque": true, "novidade": "sempre"|"nunca"}}
PR_F=os.path.join(AQUI,'produtos.json'); PR=json.load(open(PR_F)) if os.path.exists(PR_F) else {}
for it in L:
  a=PR.get(it['pid'],{})
  if a.get('destaque'): it['dest']=1
  if a.get('novidade') in ('sempre','nunca'): it['nov']=1 if a['novidade']=='sempre' else 0
# descontos do painel (fonte/promocoes.json): {pid: {"pct": 20, "preco_final": 799.9 ou ausente, "ate": "AAAA-MM-DD" ou ""}}; "de" guarda o preço cheio
PM_F=os.path.join(AQUI,'promocoes.json'); PM=json.load(open(PM_F)) if os.path.exists(PM_F) else {}
for it in L:
  a=PM.get(it['pid'])
  if not a or (a.get('ate') and a['ate']<HOJE): continue
  pf=float(a.get('preco_final') or 0)
  if 0<pf<it['preco']:  # preço final promocional digitado no painel (08/12/2026); o selo mostra o % arredondado
    it['de']=it['preco']; it['preco']=round(pf,2); it['pct']=round((1-pf/it['de'])*100)
  elif not pf and 0<float(a.get('pct',0))<100:
    it['de']=it['preco']; it['pct']=int(a['pct']) if float(a['pct']).is_integer() else float(a['pct'])
    it['preco']=round(it['de']*(1-float(a['pct'])/100),2)
  else: continue
  if a.get('ate'): it['ate']=a['ate']
# descrições aprovadas (fonte/descricoes.json), por marca e modelo; só entram as dos modelos que estão no site
DES_F=os.environ.get('DESCRICOES',os.path.join(AQUI,'descricoes.json'))
DES=json.load(open(DES_F)) if os.path.exists(DES_F) else {}
CAMPOS=('descricao','indicado','amortecimento','pisada','drop','peso','entressola','cabedal','solado')
DESCR={k:{c:v.get(c,'') for c in CAMPOS} for k,v in DES.items() if any(it['mk']==k for it in L)}
for f in ('logo-volt.png','logo-carbono.png','circuito.png'): shutil.copy(os.path.join(A,f),os.path.join(SITE,'img',f))
from PIL import Image
ic=Image.new('RGB',(192,192),(16,24,32)); lg=Image.open(os.path.join(A,'logo-volt.png')).convert('RGBA'); lg.thumbnail((160,160)); ic.paste(lg,((192-lg.width)//2,(192-lg.height)//2),lg); ic.save(os.path.join(SITE,'img','icone.png'))
# banners do topo (fonte/banners.json + fonte/banners/): link "ref:REF", "categoria:Nome", "marca:Nome" ou "novidades"
def _sem_acento(x): return unicodedata.normalize('NFD',x).encode('ascii','ignore').decode().lower()
BAN=[]
BAN_F=os.path.join(AQUI,'banners.json')
if os.path.exists(BAN_F):
  os.makedirs(os.path.join(SITE,'banners'),exist_ok=True)
  for b in json.load(open(BAN_F)):
    tipo,_,val=b.get('link','').partition(':'); tipo=tipo.strip().lower(); val=val.strip()
    if tipo=='ref':
      it=next((i for i in L if val.upper() in [r.upper() for r in i['refs']]),None)
      if not it: print('BANNER SEM PRODUTO NO SITE:',val,file=sys.stderr); continue
      link='#p/'+it['pid']
    elif tipo=='categoria': link='#'+_sem_acento(val)
    elif tipo=='marca': link='#marca/'+re.sub(r'\s+','-',_sem_acento(val))
    elif tipo=='novidades': link='#novidades'
    else: print('BANNER COM LINK INVÁLIDO:',b.get('link'),file=sys.stderr); continue
    o={'link':link,'alt':b.get('alt',''),'arq':b.get('img','')}
    for k in ('img','img_cel'):
      f=os.path.join(AQUI,'banners',b.get(k) or '')
      if b.get(k) and os.path.isfile(f):
        shutil.copy(f,os.path.join(SITE,'banners',b[k])); o[k]='banners/'+b[k]+'?v='+str(int(os.path.getmtime(f)))
    if 'img' in o: BAN.append(o)
    else: print('BANNER SEM IMAGEM:',b.get('img'),file=sys.stderr)
# layout do site (fonte/layout.json, editado pela página Layout do painel); o que faltar usa o padrão abaixo
LAY={"avisos":[{"texto":"Monte seu pedido aqui e envie direto pelo WhatsApp","link":""},{"texto":"Rua Cambira, 447 · Maringá · PR","link":"https://share.google/nZosb49XEzr8tWvHR"},{"texto":"Encordoamento de raquetes na loja","link":""}],
  "whatsapp":"5544991218494","whatsapp_encordoamento":"5544991771402","instagram":"dyup_official",
  "rodape":"Só tamanhos disponíveis · preços sujeitos a alteração",
  "menu":[{"id":k,"mostrar":True} for k in ("novidades","marcas","tenis","vestuario","acessorios","promocao")],
  "categorias":["Tênis","Camisetas","Bermudas","Calças","Moletons","Jaquetas","Regatas","Bonés","Bolsas","Bolas","Tops","Garrafas","Meias","Cuecas"],
  "cat_produtos":{}}
LAY_F=os.path.join(AQUI,'layout.json')
if os.path.exists(LAY_F): LAY.update({k:v for k,v in json.load(open(LAY_F)).items() if k in LAY})
import html as _h
AVISOS_H='\n'.join('  <span>'+(f'<a href="{_h.escape(a["link"])}" target="_blank" rel="noopener">{_h.escape(a["texto"])}</a>' if a.get('link','').startswith('https://') else _h.escape(a.get('texto','')))+'</span>' for a in LAY['avisos'] if a.get('texto','').strip())
html=open(os.path.join(AQUI,'template.html')).read()
html=html.replace('__DADOS__',json.dumps(L,ensure_ascii=False)).replace('__SALDO__',DATA_SALDO).replace('__HCNOMES__',json.dumps(NOMES,ensure_ascii=False)).replace('__DESCR__',json.dumps(DESCR,ensure_ascii=False)).replace('__BANNERS__',json.dumps(BAN,ensure_ascii=False)).replace('__LAYOUT__',json.dumps(LAY,ensure_ascii=False).replace('<','\\u003c')).replace('__AVISOS__',AVISOS_H).replace('__ZAP__',re.sub(r'\D','',LAY['whatsapp'])).replace('__INSTA__',_h.escape(LAY['instagram'].lstrip('@'))).replace('__RODAPE__',_h.escape(LAY['rodape']))
html='<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'+html+'\n</html>\n'
open(os.path.join(SITE,'index.html'),'w').write(html)
shutil.copy(os.path.join(AQUI,'pedido.html'),os.path.join(SITE,'pedido.html'))
shutil.copy(os.path.join(AQUI,'trocas.html'),os.path.join(SITE,'trocas.html'))
open(os.path.join(SITE,'.nojekyll'),'w').close()
print(len(L),"itens")
# arquivo de produtos para Google/Instagram e páginas p/<produto>.html (09/12/2026)
import subprocess; subprocess.run([sys.executable,os.path.join(AQUI,'feed.py'),SITE],check=False)
# SEO local: páginas de busca (corrida, tênis, roupas, marcas), sitemap.xml e robots.txt (12/12/2026)
subprocess.run([sys.executable,os.path.join(AQUI,'seo.py'),SITE],check=False)
