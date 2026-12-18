import pandas as pd,re,json,sys,unicodedata
f=sys.argv[1]
t=pd.read_html(f,header=None)
# Grupos que entram no site (o Linx exporta a loja inteira; o resto fica de fora)
GRUPOS=[("Tênis","TENIS"),("Camisetas","CAMISETAS?"),("Bermudas","BERMUDAS?"),("Calças","CALCAS?"),("Moletons","MOLETOM|MOLETONS"),
  ("Jaquetas","JAQUETAS?"),("Regatas","REGATAS?"),("Bonés","BONES?"),("Bolsas","BOLSAS?"),("Tops","TOPS?"),
  ("Garrafas","GARRAFAS?"),("Bolas","BOLAS?"),("Meias","MEIAS?"),("Saias","SAIAS?"),("Cuecas","CUECAS?"),
  # sinônimos do Linx
  ("Bermudas","SHORTS?"),("Camisetas","CAMISAS?"),("Bolsas","MOCHILAS?|RAQUETEIRAS?|THERMOBAGS?"),("Bonés","VISEIRAS?"),("Calças","LEGGINGS?")]
sem_acento=lambda s:unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().upper()
def grupo(d):
  for nome,rx in GRUPOS:
    m=re.match(r'^('+rx+r')\b\s*',sem_acento(d))
    if m: return nome,m.end()
  return None,0
# colunas pelo cabeçalho (desde 02/12/2026 o Linx exporta também Cód.Barras, CST e NCM); sem cabeçalho, usa o formato antigo
C={'ref':2,'saldo':5,'preco':6,'ean':None,'ncm':None}
for x in t:
  for r in [list(x.columns)]+x.values.tolist():
    h=[(v[0] if isinstance(v,tuple) else str(v)).strip() for v in r]
    if 'Saldo' in h and any(v.startswith('Refer') for v in h):
      C={'ref':next(i for i,v in enumerate(h) if v.startswith('Refer')),'saldo':h.index('Saldo'),'preco':next(i for i,v in enumerate(h) if re.match(r'Preço (de )?Venda',v)),
         'ean':next((i for i,v in enumerate(h) if 'Barras' in v),None),'ncm':h.index('NCM') if 'NCM' in h else None,
         'custo':next((i for i,v in enumerate(h) if v.startswith('Custo') and 'Unit' in v),None)}
      break
  else: continue
  break
rows=[]
for x in t[1:]:
  for r in x.values.tolist():
    r=[str(v) for v in r]
    if re.match(r'^\d+(\.0)?$',r[0].strip()) and grupo(r[1])[0]:
      rows.append(r)
TAM=r'(\d+(?:[.,]5)?(?:/\d+)?|\d+-\d+|\d+\|\d+|T\d+|PP|P|M|G|GG|XG|XGG|EG|EGG|EXG|P/M|M/G|G/GG|U|UN|UNICO|ÚNICO)'
def preco(s):
  s=s.strip()
  if ',' in s: return float(s.replace('.','').replace(',','.'))
  return float(s)/100
out={};EAN=[];CUS=[]
for r in rows:
  d=re.sub(r'\s+',' ',r[1]).strip()
  gr,n=grupo(d)
  d=re.sub(r'(\s+(U|UN|UNIS|UNISSEX))+$',' UN',d) if gr!='Tênis' else d
  m=re.match(r'^(.*?)\s+'+TAM+r'$',d)
  base,tam=(m.group(1),m.group(2)) if m else (d,'Único')
  if tam.upper() in ('U','UN','UNICO','ÚNICO'): tam='Único'
  ref=r[C['ref']].strip()
  if ref.endswith('.0'): ref=ref[:-2]
  if ref.lower()=='nan': ref=''
  # roupas: a mesma ref do Linx pode ter várias cores, então a chave é ref + descrição
  if gr=='Bolas': base=re.sub(r'\s+',' ',re.sub(r'\s*[|]\s*|\s+-\s+',' ',base)).strip()  # 'BOLA HEAD PRO - 3B |TUBO' vira 'BOLA HEAD PRO 3B TUBO'
  g=out.setdefault(ref if gr=='Tênis' else (ref,base),{"ref":ref,"grupo":gr,"desc":base[n:].strip(),"tam":{},"preco":preco(r[C['preco']])})
  g["tam"][tam]=g["tam"].get(tam,0)+int(float(r[C['saldo']]))
  if C.get('custo') is not None:  # custo por tamanho (só para o painel privado; nunca vai para o site)
    CUS.append({'ref':ref,'base':base,'tam':tam,'ean':(r[C['ean']].strip().removesuffix('.0') if C['ean'] is not None else ''),'qtd':int(float(r[C['saldo']])),'custo':preco(r[C['custo']])})
  if C['ean'] is not None and r[C['ean']].strip() not in ('','nan'):
    EAN.append({'ref':ref,'tam':tam,'ean':r[C['ean']].strip().removesuffix('.0'),'ncm':(r[C['ncm']].strip().removesuffix('.0') if C['ncm'] is not None else ''),'desc':d})
print(json.dumps(list(out.values()),ensure_ascii=False))
import os
if os.environ.get('CUSTO_OUT') and CUS: json.dump(CUS,open(os.environ['CUSTO_OUT'],'w'),ensure_ascii=False,indent=0)
if os.environ.get('EAN_OUT') and EAN: json.dump(EAN,open(os.environ['EAN_OUT'],'w'),ensure_ascii=False,indent=0)
