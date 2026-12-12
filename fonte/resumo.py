# Resumo para a página do botão: python3 resumo.py <linx.xls> ../index.html DD/MM/AAAA [publicado_em_ms] > resumo.json
# Linx com custo (desde 12/12/2026): Total Geral = peças, custo, (unit), venda, margem% -> grava também custo_loja, dif_loja e margem_loja (só no painel, nunca no site)
import pandas as pd,re,json,sys,time
t=pd.read_html(sys.argv[1],header=None)
tot=None
for x in t[1:]:
  for r in x.values.tolist():
    if str(r[0]).strip()=='Total Geral': tot=[str(v) for v in r if str(v)!='nan']
it=json.loads(re.search(r'const ITENS\s*=\s*(\[.*?\]);',open(sys.argv[2]).read(),re.S).group(1))
pub=int(sys.argv[4]) if len(sys.argv)>4 else int(time.time()*1000)
num=lambda s:float(s.replace('.','').replace(',','.'))
brl=lambda v:'R$ '+f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
out={"data_saldo":sys.argv[3],"publicado_em":pub,"produtos_site":len(it),"com_foto":sum(1 for i in it if i.get('foto')),"pecas_loja":None,"valor_loja":None}
if tot and len(tot)>2:
  out["pecas_loja"]=int(float(tot[1].replace('.','').replace(',','.')) if ',' in tot[1] else float(tot[1]))
  sem=[v for v in tot if '%' not in v]; out["valor_loja"]="R$ "+sem[-1]
  marg=[v for v in tot if '%' in v]
  if marg and len(sem)>=4:
    out["custo_loja"]="R$ "+sem[2]; out["dif_loja"]=brl(num(sem[-1])-num(sem[2])); out["margem_loja"]=marg[0]
out["em"]=int(time.time()*1000)
print(json.dumps(out,ensure_ascii=False))
