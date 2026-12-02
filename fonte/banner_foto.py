from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np
# Banner do topo no estilo foto inteira (aprovado em 28/11/2026).
# Uso: python3 banner_foto.py FOTO SAIDA_SEM_EXTENSAO "LINHA PEQUENA" "TÍTULO" [y0 y1 do recorte do computador, em fração da altura]
# Gera SAIDA.jpg (1920x820, computador) e SAIDA-celular.jpg (1080x1350).
import sys, os
BOTAO=os.environ.get('BOTAO','VER PRODUTO').upper()
SRC=sys.argv[1]; OUT=sys.argv[2]; LINHA=sys.argv[3].upper(); TIT=sys.argv[4].upper()
FY0=float(sys.argv[5]) if len(sys.argv)>5 else 0.245; FY1=float(sys.argv[6]) if len(sys.argv)>6 else 0.90
im=ImageOps.exif_transpose(Image.open(SRC)).convert('RGB')
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+{'b':'Inter-ExtraBold.otf','m':'Inter-Medium.otf','s':'Inter-SemiBold.otf','bo':'Inter-Bold.otf'}[w],s)
BR=(255,255,255)
def estende(base,W):
  # alarga para os lados: cada linha recebe a cor média da borda (paisagem em faixas horizontais) + textura borrada
  w,h=base.size; extra=(W-w)//2
  A=np.asarray(base).astype(np.float32)
  out=np.zeros((h,W,3),np.float32)
  borda=int(w*0.25)
  mL=A[:,:borda].mean(1); mR=A[:,-borda:].mean(1)
  # textura: versão bem borrada na horizontal das bordas
  tex=np.asarray(base.resize((max(1,w//60),h),Image.BOX).resize((W,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
  xs=np.arange(W)
  t=np.clip((xs-0)/(W-1),0,1)
  cor=mL[:,None,:]*(1-t)[None,:,None]+mR[:,None,:]*t[None,:,None]
  # mistura suave de cor por linha com um pouco da textura
  out=0.75*cor+0.25*tex
  out[:,extra:extra+w]=A
  # transição larga
  fe=int(w*0.22)
  for i in range(fe):
    k=(i/fe)**1.5
    out[:,extra+i]=A[:,i]*k+(0.75*cor[:,extra+i]+0.25*tex[:,extra+i])*(1-k)
    out[:,extra+w-1-i]=A[:,w-1-i]*k+(0.75*cor[:,extra+w-1-i]+0.25*tex[:,extra+w-1-i])*(1-k)
  im2=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
  # leve granulação para combinar com a foto
  ruido=np.random.default_rng(1).normal(0,3,(h,W,1))
  o=np.asarray(im2).astype(np.float32); m=np.ones(W); m[extra:extra+w]=0
  o=o+ruido*m[None,:,None]
  return Image.fromarray(np.clip(o,0,255).astype(np.uint8))
def grad(img,frac,alpha):
  W,H=img.size; g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g); h0=int(H*(1-frac))
  for y in range(h0,H): d.line([(0,y),(W,y)],fill=int(alpha*((y-h0)/(H-h0))**1.6))
  return Image.composite(Image.new('RGB',(W,H),(0,0,0)),img,g)
def texto(img,x,yb,sc):
  d=ImageDraw.Draw(img)
  t1=f('m',int(22*sc)); t2=f('b',int(76*sc)); bf=f('s',int(20*sc))
  ch=int(56*sc); bw=d.textlength(BOTAO,font=bf)+int(64*sc); y=yb-ch
  d.rectangle((x,y,x+bw,y+ch),fill=BR); d.text((x+int(32*sc),y+int(17*sc)),BOTAO,font=bf,fill=(0,0,0))
  y-=int(118*sc); d.text((x,y),TIT,font=t2,fill=BR)
  y-=int(34*sc); d.text((x,y),LINHA,font=t1,fill=BR)
  return img
# computador 1920x820 (21:9)
H=820; y0,y1=int(im.height*FY0),int(im.height*FY1)
base=im.crop((0,y0,im.width,y1)); base=base.resize((round(base.width*H/base.height),H),Image.LANCZOS)
d=estende(base,1920) if base.width<1920 else base.crop(((base.width-1920)//2,0,(base.width-1920)//2+1920,H)); d=grad(d,0.45,170); d=texto(d,80,H-72,1.0)
d.save(OUT+'.jpg',quality=88)
# celular 1080x1350
W,H=1080,1350; cw=im.width; ch=int(cw*H/W); y=im.height-ch
c=im.crop((0,y,cw,y+ch)).resize((W,H),Image.LANCZOS); c=grad(c,0.4,180); c=texto(c,64,H-80,1.15)
c.save(OUT+'-celular.jpg',quality=88)
